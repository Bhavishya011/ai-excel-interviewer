# config.py
import os

class Config:
    # Model configuration - Simplified: Fine-tuned model + Gemini API fallback
    
    # Fine-tuned Excel interviewer model (primary)
    FINE_TUNED_MODEL = "./fine_tuned_excel_interviewer"
    
    # Gemini API (fallback/alternative)
    GEMINI_MODEL = "gemini-2.5-flash"
    
    # API keys (should be stored in environment variables for security)
    GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "AIzaSyA0_nrrGM-Bkjk4zgB428YYRwOL-XSXd4w")
    HUGGINGFACE_TOKEN = os.getenv("HUGGINGFACE_TOKEN", "hf_iUlFxixZchNdvOadmkQgkcnGtXTHgggls")
    
    # Application settings
    MAX_QUESTIONS = 5
    TIME_LIMIT_MINUTES = 30
    PASSING_SCORE = 70
    
    # Question bank path
    QUESTION_BANK_PATH = "data/question_bank.json"
    
    # Model loading settings (for fine-tuned model quantization)
    LOAD_IN_4BIT = True
    QUANTIZATION_TYPE = "nf4"
    COMPUTE_DTYPE = "bfloat16"
    USE_DOUBLE_QUANT = True