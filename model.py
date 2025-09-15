# model.py - Simplified version with only fine-tuned model and Gemini API
import os
import threading
import time
import torch
from transformers import pipeline, AutoModelForCausalLM, AutoTokenizer, BitsAndBytesConfig
import google.generativeai as genai
from config import Config

class ModelManager:
    def __init__(self):
        self.fine_tuned_model = None
        self.gemini_model = None
        self.current_model = None
        self.current_model_name = "fine_tuned"  # Track which model is active
        self.tokenizer = None
        
        # Load both models but start with fine-tuned
        self._load_models()
    
    def _load_models(self):
        """Load fine-tuned model and Gemini API - prioritize Gemini for reliability"""
        # Load Gemini API first for better user experience
        try:
            self.gemini_model = self._load_gemini_model()
            self.current_model = self.gemini_model
            self.current_model_name = "gemini"
            print("✅ Gemini API configured successfully - Using as primary")
        except Exception as e:
            print(f"❌ Failed to configure Gemini API: {e}")
            self.gemini_model = None
        
        # Try to load fine-tuned model as alternative
        try:
            self.fine_tuned_model = self._load_fine_tuned_model()
            print("✅ Loaded fine-tuned model successfully - Available as alternative")
            # Only use fine-tuned if Gemini failed
            if self.current_model is None:
                self.current_model = self.fine_tuned_model
                self.current_model_name = "fine_tuned"
                print("🔄 Using fine-tuned model as primary")
        except Exception as e:
            print(f"❌ Failed to load fine-tuned model: {e}")
            self.fine_tuned_model = None
            print(f"❌ Failed to configure Gemini API: {e}")
            self.gemini_model = None
        
        if self.current_model is None:
            print("❌ No models available!")
    
    def _load_fine_tuned_model(self):
        """Load the fine-tuned Excel interviewer model"""
        if not Config.FINE_TUNED_MODEL or not os.path.exists(Config.FINE_TUNED_MODEL):
            raise Exception(f"Fine-tuned model path not found: {Config.FINE_TUNED_MODEL}")
        
        print(f"Loading fine-tuned model from: {Config.FINE_TUNED_MODEL}")
        
        # Configure optimized quantization for faster loading and inference
        quantization_config = BitsAndBytesConfig(
            load_in_4bit=True,
            bnb_4bit_compute_dtype=torch.float16,
            bnb_4bit_use_double_quant=False,  # Disable for speed
            bnb_4bit_quant_type="nf4"
        )
        
        # Load model and tokenizer with optimized settings
        model = AutoModelForCausalLM.from_pretrained(
            Config.FINE_TUNED_MODEL,
            quantization_config=quantization_config,
            torch_dtype=torch.float16,
            device_map="auto",  # Let it choose optimal device mapping
            local_files_only=True,
            token=Config.HUGGINGFACE_TOKEN if Config.HUGGINGFACE_TOKEN else None,
            low_cpu_mem_usage=True,  # Optimize memory usage
            use_cache=True  # Enable KV cache for faster generation
        )
        
        tokenizer = AutoTokenizer.from_pretrained(
            Config.FINE_TUNED_MODEL,
            local_files_only=True,
            token=Config.HUGGINGFACE_TOKEN if Config.HUGGINGFACE_TOKEN else None
        )
        tokenizer.pad_token = tokenizer.eos_token
        
        return pipeline(
            "text-generation",
            model=model,
            tokenizer=tokenizer,
            # Remove device parameter to avoid accelerate conflict
            max_new_tokens=256,
            do_sample=True,
            temperature=0.7,
            top_p=0.95,
            repetition_penalty=1.05,
            pad_token_id=tokenizer.eos_token_id,
            eos_token_id=tokenizer.eos_token_id,
            return_full_text=False
        )
    
    def _load_gemini_model(self):
        """Configure Gemini API"""
        if not Config.GEMINI_API_KEY:
            raise Exception("Gemini API key not configured")
        
        genai.configure(api_key=Config.GEMINI_API_KEY)
        return genai.GenerativeModel(Config.GEMINI_MODEL)
    
    def switch_model(self, model_name):
        """Switch between fine-tuned model and Gemini API"""
        if model_name == "fine_tuned" and self.fine_tuned_model:
            self.current_model = self.fine_tuned_model
            self.current_model_name = "fine_tuned"
            return True
        elif model_name == "gemini" and self.gemini_model:
            self.current_model = self.gemini_model
            self.current_model_name = "gemini"
            return True
        else:
            return False
    
    def get_available_models(self):
        """Get list of available models"""
        models = []
        if self.fine_tuned_model:
            models.append("fine_tuned")
        if self.gemini_model:
            models.append("gemini")
        return models
    
    def get_current_model_name(self):
        """Get the name of currently active model"""
        return self.current_model_name
    
    def generate_response(self, prompt):
        """Generate response using the current model with smart fallback"""
        if self.current_model is None:
            return "No model available for generating responses."
        
        # Enhanced prompt engineering for fine-tuned model
        if self.current_model == self.fine_tuned_model:
            # Add structured prompt for better fine-tuned model responses
            enhanced_prompt = f"""As an Excel expert, evaluate this interview response:

{prompt}

Provide feedback on: technical accuracy, solution approach, missing elements, and improvement suggestions. Be concise and professional."""
        else:
            enhanced_prompt = prompt
        
        if self.current_model == self.gemini_model:
            # For Gemini API
            try:
                response = self.current_model.generate_content(enhanced_prompt)
                return response.text
            except Exception as e:
                return f"Error generating response with Gemini: {str(e)}"
        else:
            # For fine-tuned model with timeout and smart fallback
            result = {"response": None, "error": None}
            
            def generate_with_timeout():
                try:
                    response = self.current_model(
                        enhanced_prompt,
                        max_new_tokens=60,       # Very short for speed
                        min_new_tokens=10,       # Minimum viable response
                        do_sample=False,         # Use greedy decoding for speed
                        temperature=0.1,         # Low temperature for consistency
                        top_p=0.7,              # More focused sampling
                        top_k=25,               # Smaller for speed
                        repetition_penalty=1.8,  # High to prevent loops
                        no_repeat_ngram_size=3,  # Prevent repetitions
                        pad_token_id=self.current_model.tokenizer.eos_token_id,
                        eos_token_id=self.current_model.tokenizer.eos_token_id,
                        return_full_text=False,
                        num_return_sequences=1
                    )
                    result["response"] = response
                except Exception as e:
                    result["error"] = str(e)
            
            # Start generation in a separate thread
            thread = threading.Thread(target=generate_with_timeout)
            thread.start()
            thread.join(timeout=15)  # 15 second timeout
            
            if thread.is_alive():
                # If still running, fall back to Gemini
                print("⚠️ Fine-tuned model is taking too long, falling back to Gemini...")
                if self.gemini_model:
                    try:
                        response = self.gemini_model.generate_content(enhanced_prompt)
                        return f"[Using Gemini - Fine-tuned model was slow] {response.text}"
                    except Exception as e:
                        return f"Fine-tuned model timeout and Gemini fallback failed: {str(e)}"
                else:
                    return "Fine-tuned model is taking too long and no fallback available."
            
            if result["error"]:
                # If fine-tuned model failed, try Gemini
                if self.gemini_model:
                    try:
                        response = self.gemini_model.generate_content(enhanced_prompt)
                        return f"[Using Gemini - Fine-tuned model error] {response.text}"
                    except Exception as e:
                        return f"Fine-tuned model error and Gemini fallback failed: {result['error']}"
                else:
                    return f"Fine-tuned model error: {result['error']}"
            
            try:
                response = result["response"]
                
                if response and len(response) > 0:
                    generated_text = response[0]['generated_text']
                    # Clean up the response to remove the original prompt if it's included
                    if prompt in generated_text:
                        generated_text = generated_text.replace(prompt, "").strip()
                    
                    # Additional cleanup for repetitive patterns
                    lines = generated_text.split('.')
                    cleaned_lines = []
                    seen_patterns = set()
                    
                    for line in lines:
                        line = line.strip()
                        if line and len(line) > 3:
                            # Check if this line is too similar to previous ones
                            words = line.lower().split()
                            if len(words) > 1:
                                pattern = ' '.join(words[:3])  # First 3 words as pattern
                                if pattern not in seen_patterns:
                                    seen_patterns.add(pattern)
                                    cleaned_lines.append(line)
                                elif len(cleaned_lines) < 3:  # Allow some repetition in short responses
                                    cleaned_lines.append(line)
                    
                    if cleaned_lines:
                        return '. '.join(cleaned_lines) + '.'
                    else:
                        return "I understand your question about Excel. Let me provide a clear explanation of the concept and best practices."
                else:
                    return "No response generated."
                    
            except RuntimeError as e:
                if "probability tensor" in str(e):
                    # Fall back to deterministic generation if sampling fails
                    try:
                        response = self.current_model(
                            prompt,
                            max_new_tokens=150,
                            do_sample=False,  # Use greedy decoding
                            repetition_penalty=1.2,
                            pad_token_id=self.current_model.tokenizer.eos_token_id,
                            eos_token_id=self.current_model.tokenizer.eos_token_id,
                            return_full_text=False
                        )
                        result = response[0]['generated_text'].replace(prompt, "").strip()
                        return result if result else "Unable to generate response. Please try rephrasing your question."
                    except Exception as fallback_error:
                        # If local model completely fails, try Gemini if available
                        if self.gemini_model and Config.GEMINI_API_KEY:
                            try:
                                response = self.gemini_model.generate_content(prompt)
                                return f"[Fallback to Gemini] {response.text}"
                            except:
                                return f"Error with local model and Gemini fallback failed: {str(e)}"
                        return f"Model generation failed: {str(e)}"
                else:
                    return f"Model error: {str(e)}"
            except Exception as e:
                return f"Unexpected error: {str(e)}"