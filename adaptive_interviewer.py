# adaptive_interviewer.py - Intelligent interviewer agent with adaptive questioning
import random
from datetime import datetime

class AdaptiveInterviewer:
    def __init__(self, questions):
        self.questions = questions
        self.candidate_profile = {
            'performance_trend': [],  # Track scores
            'strengths': [],          # Identified strong areas
            'weaknesses': [],         # Areas needing improvement
            'difficulty_preference': 'medium'  # Adaptive difficulty
        }
    
    def get_interviewer_context(self, current_question, candidate_name, responses):
        """Generate contextual interviewer conversation based on progress and performance"""
        
        # Analyze performance so far (only from responses that have evaluations)
        if responses:
            # Filter out skipped questions and only get responses with evaluations
            evaluated_responses = [r for r in responses if 'evaluation' in r and not r.get('skipped', False)]
            
            if evaluated_responses:
                recent_scores = [r['evaluation']['score'] for r in evaluated_responses[-2:]]  # Last 2 evaluated responses
                avg_score = sum(recent_scores) / len(recent_scores) if recent_scores else 70
                
                # Update candidate profile
                if avg_score >= 80:
                    performance_level = "excellent"
                    self.candidate_profile['difficulty_preference'] = 'hard'
                elif avg_score >= 60:
                    performance_level = "good"
                    self.candidate_profile['difficulty_preference'] = 'medium'
                else:
                    performance_level = "needs_support"
                    self.candidate_profile['difficulty_preference'] = 'easy'
            else:
                # No evaluated responses yet (all skipped)
                performance_level = "starting"
                avg_score = 70
        else:
            performance_level = "starting"
            avg_score = 70
        
        # Generate contextual messages based on progress and performance
        messages = {
            0: {
                "starting": f"Excellent, {candidate_name}! Let's dive into your first question. This will help me understand your foundational Excel knowledge.",
                "default": f"Great to meet you, {candidate_name}! Let's start with a question to gauge your Excel expertise."
            },
            1: {
                "excellent": f"Outstanding first response, {candidate_name}! Your technical knowledge is impressive. Let's explore your problem-solving approach.",
                "good": f"Solid start, {candidate_name}! I can see you have good Excel fundamentals. Now let's dive deeper.",
                "needs_support": f"Thanks for that response, {candidate_name}. Let me ask something that might align better with your experience level.",
                "default": f"Great start! Now I'd like to explore your problem-solving approach with a practical scenario."
            },
            2: {
                "excellent": f"Fantastic reasoning, {candidate_name}! You're thinking like a true Excel expert. Let's see how you handle advanced concepts.",
                "good": f"I'm impressed with your approach, {candidate_name}! Let's explore some more advanced Excel techniques.",
                "needs_support": f"I appreciate your honesty, {candidate_name}. Let me focus on areas where you can showcase your strengths.",
                "default": f"Interesting insights so far! Let's see how you handle some advanced Excel concepts."
            },
            3: {
                "excellent": f"Exceptional work, {candidate_name}! Your expertise is clearly enterprise-level. This next challenge will be right up your alley.",
                "good": f"You're demonstrating strong Excel skills, {candidate_name}! Let's test your enterprise-level thinking.",
                "needs_support": f"You're showing good fundamentals, {candidate_name}. Let's work on something that builds on what you know.",
                "default": f"You're doing well! This next question will test your enterprise-level thinking."
            },
            4: {
                "excellent": f"Brilliant insights throughout, {candidate_name}! For our final question, let's tackle a comprehensive real-world scenario.",
                "good": f"Strong performance so far, {candidate_name}! Let's finish with a challenging but achievable scenario.",
                "needs_support": f"You've shown good effort, {candidate_name}! For our final question, let's focus on practical application.",
                "default": f"Final question, {candidate_name}! Let's finish strong with a comprehensive scenario."
            }
        }
        
        return messages.get(current_question, {}).get(performance_level, 
               messages.get(current_question, {}).get("default", "Let's continue with the next question."))
    
    def select_adaptive_question(self, current_index, responses, available_questions):
        """Select next question based on candidate performance and adaptive logic"""
        
        if not responses:
            # Start with a medium difficulty question
            medium_questions = [q for q in available_questions if q.get('difficulty', 'medium') == 'medium']
            return random.choice(medium_questions) if medium_questions else available_questions[current_index]
        
        # Analyze performance from evaluated responses only
        evaluated_responses = [r for r in responses if 'evaluation' in r and not r.get('skipped', False)]
        
        if evaluated_responses:
            recent_scores = [r['evaluation']['score'] for r in evaluated_responses[-2:]]
            avg_score = sum(recent_scores) / len(recent_scores) if recent_scores else 70
        else:
            # No evaluated responses yet, use medium difficulty
            avg_score = 70
        
        # Filter questions by adaptive difficulty
        target_difficulty = self.candidate_profile['difficulty_preference']
        
        # Get remaining questions (not yet asked)
        asked_questions = {r['question']['question'] for r in responses}
        remaining_questions = [q for q in available_questions if q['question'] not in asked_questions]
        
        if not remaining_questions:
            return available_questions[current_index] if current_index < len(available_questions) else available_questions[0]
        
        # Filter by target difficulty
        difficulty_filtered = [q for q in remaining_questions if q.get('difficulty', 'medium') == target_difficulty]
        
        if difficulty_filtered:
            return random.choice(difficulty_filtered)
        else:
            # Fallback to any remaining question
            return remaining_questions[0] if remaining_questions else available_questions[current_index]
    
    def generate_performance_insight(self, responses):
        """Generate insights about candidate performance for interviewer context"""
        
        if not responses:
            return "Starting fresh - looking forward to understanding their Excel expertise."
        
        # Only analyze responses that have evaluations (not skipped)
        evaluated_responses = [r for r in responses if 'evaluation' in r and not r.get('skipped', False)]
        
        if not evaluated_responses:
            skipped_count = len(responses)
            return f"Candidate has skipped {skipped_count} question(s) so far - need to encourage participation to assess skills."
        
        scores = [r['evaluation']['score'] for r in evaluated_responses]
        avg_score = sum(scores) / len(scores)
        skipped_count = len(responses) - len(evaluated_responses)
        
        # Include skipped questions in assessment
        base_insight = ""
        if avg_score >= 85:
            base_insight = f"Exceptional candidate - consistently high performance (avg: {avg_score:.1f}). Strong technical depth."
        elif avg_score >= 70:
            base_insight = f"Solid candidate - good technical foundation (avg: {avg_score:.1f}). Some areas for growth."
        elif avg_score >= 50:
            base_insight = f"Developing candidate - basic knowledge present (avg: {avg_score:.1f}). Needs skill building."
        else:
            base_insight = f"Entry-level candidate - fundamental gaps identified (avg: {avg_score:.1f}). Requires training."
        
        # Add note about skipped questions if any
        if skipped_count > 0:
            base_insight += f" Note: {skipped_count} question(s) skipped - may indicate knowledge gaps or time pressure."
        
        return base_insight
    
    def get_adaptive_feedback_prompt(self, question, answer, candidate_context):
        """Generate adaptive prompt for AI evaluation based on candidate context"""
        
        base_prompt = f"""As an experienced Excel interviewer, evaluate this candidate response with context awareness:

CANDIDATE CONTEXT: {candidate_context}
QUESTION: {question}
ANSWER: {answer}

Provide personalized feedback that:
1. Acknowledges their current skill level
2. Gives constructive, level-appropriate guidance
3. Encourages growth while being honest about gaps
4. Suggests specific next steps for improvement

Be encouraging but accurate in your assessment."""
        
        return base_prompt