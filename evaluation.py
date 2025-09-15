# evaluation.py
import json
import random
from config import Config
from model import ModelManager

class ExcelEvaluator:
    def __init__(self):
        self.model_manager = ModelManager()
        self.questions = self.load_question_bank()
    
    def load_question_bank(self):
        try:
            with open(Config.QUESTION_BANK_PATH, 'r') as f:
                content = f.read().strip()
                if not content:
                    raise ValueError(f"Question bank file {Config.QUESTION_BANK_PATH} is empty")
                all_questions = json.loads(content)
                
                # Randomly select 5 questions from the list of 10 available
                selected_questions = random.sample(all_questions, min(5, len(all_questions)))
                
                # Return as list for numeric indexing (app.py expects questions[0], questions[1], etc.)
                return selected_questions
        except FileNotFoundError:
            raise FileNotFoundError(f"Question bank file not found: {Config.QUESTION_BANK_PATH}")
        except json.JSONDecodeError as e:
            raise ValueError(f"Invalid JSON in question bank file {Config.QUESTION_BANK_PATH}: {e}")
    
    def evaluate_answer(self, question, answer):
        # Generate feedback using the model with concise senior expert prompt
        prompt = f"""You are a Senior Excel Solutions Architect evaluating this candidate response:

QUESTION: {question}
ANSWER: {answer}

Provide concise expert feedback covering:

**TECHNICAL ACCURACY:** Rate correctness and identify any errors or misconceptions.

**SOLUTION APPROACH:** Assess problem-solving methodology - is it enterprise-ready or ad-hoc?

**MISSING ELEMENTS:** What key concepts, tools, or best practices did they overlook?

**IMPROVEMENT RECOMMENDATIONS:** 2-3 specific, actionable suggestions for better solutions.

**INDUSTRY PERSPECTIVE:** How does this compare to real-world enterprise standards?

**OVERALL RATING:** Excellent/Good/Satisfactory/Needs Improvement/Poor - with brief reasoning.

Keep responses focused and practical - like feedback a senior would give during a code review."""
        
        feedback = self.model_manager.generate_response(prompt)
        
        # Simple scoring logic (this could be more sophisticated)
        score = self._calculate_score(answer, feedback)
        
        return {
            "feedback": feedback,
            "score": score
        }
    
    def _calculate_score(self, answer, feedback):
        # Simple scoring based on length and keywords
        score = 0
        
        # Length-based score (up to 50 points)
        word_count = len(answer.split())
        if word_count >= 100:
            score += 50
        elif word_count >= 50:
            score += 35
        elif word_count >= 20:
            score += 20
        else:
            score += 10
            
        # Keyword-based score (up to 50 points)
        keywords = ["vlookup", "xlookup", "index", "match", "power query", "power pivot", "pivot table", "formula", "function", "error"]
        found_keywords = 0
        for keyword in keywords:
            if keyword in answer.lower():
                found_keywords += 1
                
        score += min(50, found_keywords * 5)
        
        return min(100, score)