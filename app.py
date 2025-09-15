# app.py
import streamlit as st
import time
from datetime import datetime
from evaluation import ExcelEvaluator
from config import Config
from adaptive_interviewer import AdaptiveInterviewer
import hashlib

# Set page configuration
st.set_page_config(
    page_title="Excel Technical Interviewer",
    page_icon="🧮",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Cached evaluation function for better performance
@st.cache_data(ttl=3600)  # Cache for 1 hour
def cached_evaluate_answer(question, answer, model_name):
    """Cached evaluation to avoid re-evaluating identical responses"""
    evaluator = ExcelEvaluator()
    # Switch to the specified model
    evaluator.model_manager.switch_model(model_name)
    return evaluator.evaluate_answer(question, answer)

# Custom CSS for better styling
st.markdown("""
<style>
    .main-header {
        text-align: center;
        padding: 2rem 0;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        margin: -1rem -1rem 2rem -1rem;
        border-radius: 10px;
    }
    .question-card {
        background: #ffffff;
        padding: 1.5rem;
        border-radius: 10px;
        border-left: 5px solid #007bff;
        margin: 1rem 0;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    }
    .question-card h4 {
        color: #2c3e50 !important;
        margin-bottom: 1rem;
    }
    .question-card p {
        color: #34495e !important;
        font-size: 1.1em;
        line-height: 1.6;
        font-weight: 500;
    }
    .score-badge {
        display: inline-block;
        padding: 0.5rem 1rem;
        border-radius: 20px;
        color: white;
        font-weight: bold;
        margin: 0.25rem;
    }
    .score-excellent { background-color: #28a745; }
    .score-good { background-color: #17a2b8; }
    .score-average { background-color: #ffc107; color: #212529; }
    .score-poor { background-color: #dc3545; }
    .model-status {
        background-color: #f8f9fa;
        padding: 1rem;
        border-radius: 8px;
        margin: 1rem 0;
        border-left: 4px solid #28a745;
    }
    .model-status h3 {
        color: #2c3e50 !important;
        margin-bottom: 0.5rem;
    }
    .model-status p {
        color: #6c757d !important;
        margin-bottom: 0;
    }
    .feedback-section {
        background-color: #f8f9fa;
        padding: 1.5rem;
        border-radius: 10px;
        margin: 1rem 0;
        border-left: 4px solid #17a2b8;
    }
    .feedback-section h3 {
        color: #2c3e50 !important;
        margin-bottom: 1rem;
    }
    .next-question-section {
        background-color: #e8f5e8;
        padding: 1rem;
        border-radius: 8px;
        margin: 1rem 0;
        text-align: center;
    }
</style>
""", unsafe_allow_html=True)

# Initialize session state
if 'interview_state' not in st.session_state:
    st.session_state.interview_state = {
        'current_question': 0,
        'responses': [],
        'start_time': None,
        'candidate_id': f"candidate_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
        'candidate_name': '',
        'skill_scores': {
            'technical_proficiency': 0,
            'problem_solving': 0,
            'best_practices': 0,
            'communication': 0
        }
    }

# Initialize evaluator and adaptive interviewer
if 'evaluator' not in st.session_state:
    st.session_state.evaluator = ExcelEvaluator()

if 'adaptive_interviewer' not in st.session_state:
    st.session_state.adaptive_interviewer = AdaptiveInterviewer(st.session_state.evaluator.questions)
    st.session_state.evaluator = ExcelEvaluator()

# Header
st.markdown('<div class="main-header"><h1>🧮 Excel Technical Interviewer</h1><p>AI-powered Excel skills assessment</p></div>', unsafe_allow_html=True)

# Model status display
model_status = "No model loaded"
if st.session_state.evaluator.model_manager.current_model:
    if st.session_state.evaluator.model_manager.current_model == st.session_state.evaluator.model_manager.fine_tuned_model:
        model_status = "✅ Using Fine-tuned Excel Model (Primary)"
    elif st.session_state.evaluator.model_manager.current_model == st.session_state.evaluator.model_manager.gemini_model:
        model_status = "✅ Using Google Gemini"
    elif st.session_state.evaluator.model_manager.current_model == st.session_state.evaluator.model_manager.primary_model:
        model_status = "✅ Using Mistral"
    elif st.session_state.evaluator.model_manager.current_model == st.session_state.evaluator.model_manager.secondary_model:
        model_status = "✅ Using Gemma"
    else:
        model_status = "✅ Model loaded (Unknown type)"

st.markdown(f"""
<div class="model-status">
    <h3>Model Status: {model_status}</h3>
    <p>Ready for Excel interview assessment</p>
</div>
""", unsafe_allow_html=True)

# Sidebar navigation
with st.sidebar:
    st.title("Navigation")
    page = st.selectbox(
        "Choose Action:",
        ["Start Interview", "View Results", "Settings"]
    )
    
    # Model switcher section
    st.markdown("---")
    st.markdown("**AI Model Settings:**")
    
    # Get available models
    available_models = st.session_state.evaluator.model_manager.get_available_models()
    current_model = st.session_state.evaluator.model_manager.get_current_model_name()
    
    # Model display names with performance indicators
    model_names = {
        "fine_tuned": "🤖 Fine-tuned Excel Model (⚡ Fast)",
        "gemini": "✨ Gemini API (🎯 Detailed)"
    }
    
    # Show current model
    if current_model in model_names:
        st.success(f"Current: {model_names[current_model]}")
    
    # Model switcher buttons
    if len(available_models) > 1:
        st.markdown("Switch model if responses aren't satisfactory:")
        
        col1, col2 = st.columns(2)
        
        if "fine_tuned" in available_models:
            with col1:
                if st.button("🤖 Fine-tuned", 
                           disabled=(current_model == "fine_tuned"),
                           help="Specialized Excel model - faster responses, good for quick feedback"):
                    if st.session_state.evaluator.model_manager.switch_model("fine_tuned"):
                        st.success("Switched to fine-tuned model!")
                        st.rerun()
        
        if "gemini" in available_models:
            with col2:
                if st.button("✨ Gemini", 
                           disabled=(current_model == "gemini"),
                           help="Google's Gemini API - comprehensive detailed feedback"):
                    if st.session_state.evaluator.model_manager.switch_model("gemini"):
                        st.success("Switched to Gemini API!")
                        st.rerun()
    
    # Interview status
    if st.session_state.interview_state['start_time']:
        st.markdown("---")
        elapsed = datetime.now() - st.session_state.interview_state['start_time']
        st.info(f"⏱️ Interview Time: {elapsed.seconds // 60}m {elapsed.seconds % 60}s")
    
    # Quick stats
    st.markdown("---")
    st.markdown("**Quick Stats:**")
    current_q = st.session_state.interview_state['current_question']
    total_q = len(st.session_state.evaluator.questions)
    progress = (current_q / total_q) * 100 if total_q > 0 else 0
    st.progress(progress / 100)
    st.write(f"Progress: {current_q}/{total_q} questions")

# Main content based on selected page
if page == "Start Interview":
    # Welcome screen with professional interviewer introduction
    if st.session_state.interview_state['current_question'] == 0 and not st.session_state.interview_state['start_time']:
        st.markdown("""
        <div style="text-align: center; padding: 2rem; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; border-radius: 10px; margin-bottom: 2rem;">
            <h2>👋 Welcome to Your Excel Technical Interview</h2>
            <p style="font-size: 1.2em; margin-bottom: 0;">I'm Alex, your AI interviewer specializing in Excel expertise assessment</p>
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown("### 🎯 About This Interview")
        st.markdown("""
        Hello! I'm excited to evaluate your Excel skills today. As your interviewer, I'll be assessing your technical knowledge, 
        problem-solving approach, and readiness for real-world Excel challenges.
        
        **Here's how our interview will work:**
        """)
        
        col1, col2 = st.columns(2)
        with col1:
            st.markdown("""
            ### 📋 **Interview Structure:**
            - **Professional conversation flow** - Just like a real interview
            - **5 carefully selected questions** covering key Excel areas
            - **Adaptive difficulty** - Questions may adjust based on your responses
            - **Time limit:** 30 minutes total
            - **Passing score:** 70/100
            """)
        with col2:
            st.markdown("""
            ### 🎯 **Topics I'll Assess:**
            - **Technical accuracy** and Excel mastery
            - **Problem-solving methodology** and approach
            - **Industry best practices** and modern techniques
            - **Performance optimization** understanding
            - **Enterprise readiness** and scalability thinking
            """)
        
        st.markdown("### 🤖 **AI-Powered Evaluation**")
        st.info("""
        **What makes this special:** I use advanced AI models trained on Excel expertise to provide detailed, 
        constructive feedback on each response. You'll receive specific improvement suggestions and learn 
        industry best practices - just like feedback from a senior Excel consultant.
        """)
        
        st.markdown("### 🚀 **Ready to Begin?**")
        st.markdown("""
        Take your time with each question. I'm looking for your thought process, not just the right answer. 
        Feel free to explain your reasoning - it helps me understand your approach better.
        """)
        
        candidate_name = st.text_input("**First, please tell me your name:**", placeholder="Enter your full name")
        
        if candidate_name.strip():
            st.success(f"Great to meet you, {candidate_name}! 👋")
            
        if st.button("🎯 Start My Excel Interview", type="primary", use_container_width=True, disabled=not candidate_name.strip()):
            st.session_state.interview_state['start_time'] = datetime.now()
            st.session_state.interview_state['candidate_name'] = candidate_name
            st.balloons()  # Celebratory start
            st.rerun()
    
    # Interview questions with adaptive agentic interviewer behavior
    elif st.session_state.interview_state['current_question'] < len(st.session_state.evaluator.questions):
        question = st.session_state.evaluator.questions[st.session_state.interview_state['current_question']]
        current_q = st.session_state.interview_state['current_question']
        candidate_name = st.session_state.interview_state.get('candidate_name', 'there')
        responses = st.session_state.interview_state.get('responses', [])
        
        # Get adaptive interviewer context and conversation
        interviewer_message = st.session_state.adaptive_interviewer.get_interviewer_context(
            current_q, candidate_name, responses
        )
        
        # Generate performance insight for internal context
        performance_insight = st.session_state.adaptive_interviewer.generate_performance_insight(responses)
        
        # Interviewer persona box with adaptive conversation
        st.markdown(f"""
        <div style="background: #f0f8ff; border-left: 4px solid #007bff; padding: 1rem; margin: 1rem 0; border-radius: 5px;">
            <div style="display: flex; align-items: center; margin-bottom: 0.5rem;">
                <div style="background: #007bff; color: white; border-radius: 50%; width: 40px; height: 40px; display: flex; align-items: center; justify-content: center; margin-right: 10px; font-weight: bold;">
                    AI
                </div>
                <strong style="color: #007bff;">Alex (Your AI Interviewer)</strong>
            </div>
            <p style="margin: 0; color: #333;">{interviewer_message}</p>
        </div>
        """, unsafe_allow_html=True)
        
        # Internal interviewer insight (shown in sidebar for debugging/transparency)
        if responses:
            st.sidebar.markdown("### 🧠 Interviewer Insights")
            st.sidebar.info(f"**Performance Analysis:** {performance_insight}")
            
            # Calculate average score only from evaluated responses (skip skipped questions)
            evaluated_responses = [r for r in responses if 'evaluation' in r]
            if evaluated_responses:
                avg_score = sum(r['evaluation']['score'] for r in evaluated_responses) / len(evaluated_responses)
                st.sidebar.metric("Average Score", f"{avg_score:.1f}/100")
            else:
                st.sidebar.metric("Average Score", "No scores yet")
        
        # Question header with progress context
        progress_percentage = (current_q / len(st.session_state.evaluator.questions)) * 100
        st.progress(progress_percentage / 100, text=f"Interview Progress: {current_q}/{len(st.session_state.evaluator.questions)} questions completed")
        
        st.markdown(f"### Question {current_q + 1} of {len(st.session_state.evaluator.questions)}")
        st.markdown(f"**Category:** {question['category'].replace('_', ' ').title()} | **Difficulty:** {question['difficulty'].title()}")
        
        # Question card with improved styling
        st.markdown(f"""
        <div class="question-card">
            <h4>📝 Scenario</h4>
            <p>{question['question']}</p>
        </div>
        """, unsafe_allow_html=True)
        
        # Answer input
        st.markdown("#### Your Answer:")
        answer = st.text_area(
            "Provide your detailed response:",
            height=200,
            placeholder="Explain your approach step by step, including specific Excel functions, best practices, and any alternatives you would consider...",
            key=f"answer_{st.session_state.interview_state['current_question']}"
        )
        
        # Action buttons
        col1, col2 = st.columns(2)
        with col1:
            if st.button("Skip Question", help="Skip this question (0 points)"):
                st.session_state.interview_state['responses'].append({
                    'question': question,
                    'answer': "",
                    'skipped': True,
                    'timestamp': datetime.now()
                })
                st.session_state.interview_state['current_question'] += 1
                st.rerun()
        with col2:
            if st.button("Submit Answer", type="primary", disabled=not answer.strip()):
                if answer.strip():
                    # Show detailed progress with current model
                    current_model = st.session_state.evaluator.model_manager.get_current_model_name()
                    model_display = "🤖 Fine-tuned Model" if current_model == "fine_tuned" else "✨ Gemini API"
                    
                    # Evaluate answer with progress indicator
                    progress_bar = st.progress(0)
                    status_text = st.empty()
                    
                    status_text.text(f"🔄 Loading {model_display}...")
                    progress_bar.progress(25)
                    
                    time.sleep(0.5)  # Brief pause for user feedback
                    status_text.text(f"🧠 {model_display} is analyzing your response...")
                    progress_bar.progress(50)
                    
                    # Use cached evaluation for better performance
                    evaluation = cached_evaluate_answer(
                        question['question'], 
                        answer, 
                        current_model
                    )
                    
                    progress_bar.progress(75)
                    status_text.text("📝 Generating detailed feedback...")
                    time.sleep(0.3)
                    
                    progress_bar.progress(100)
                    status_text.text("✅ Evaluation complete!")
                    time.sleep(0.5)
                    
                    # Clear progress indicators
                    progress_bar.empty()
                    status_text.empty()
                    
                    # Record response
                    st.session_state.interview_state['responses'].append({
                        'question': question,
                        'answer': answer,
                        'evaluation': evaluation,
                        'skipped': False,
                        'timestamp': datetime.now(),
                        'model_used': current_model
                    })
                
                # Mark answer as submitted for this question
                st.session_state[f'answer_submitted_{st.session_state.interview_state["current_question"]}'] = True
                st.rerun()
        
        # Show feedback if answer was submitted
        if st.session_state.get(f'answer_submitted_{st.session_state.interview_state["current_question"]}', False):
            # Get the evaluation from the last response for this question
            current_response = st.session_state.interview_state['responses'][-1]
            
            st.markdown('<div class="feedback-section">', unsafe_allow_html=True)
            st.markdown("### 🤖 AI Feedback")
            st.markdown(f"**Evaluation:** {current_response['evaluation']['feedback']}")
            st.markdown('</div>', unsafe_allow_html=True)
            
            # Next question section
            st.markdown('<div class="next-question-section">', unsafe_allow_html=True)
            st.markdown("### 📚 Take your time to review the feedback above")
            st.markdown("Click 'Next Question' when you're ready to continue")
            
            if st.button("Next Question ➡️", type="primary", key="next_question_btn"):
                # Clear the submitted flag and move to next question
                if f'answer_submitted_{st.session_state.interview_state["current_question"]}' in st.session_state:
                    del st.session_state[f'answer_submitted_{st.session_state.interview_state["current_question"]}']
                st.session_state.interview_state['current_question'] += 1
                st.rerun()
            st.markdown('</div>', unsafe_allow_html=True)
    
    # Interview completed
    else:
        st.markdown("## Interview Completed!")
        st.markdown("### Detailed Report")
        
        # Display responses
        for i, response in enumerate(st.session_state.interview_state['responses']):
            st.markdown(f"#### Question {i+1}: {response['question']['question']}")
            st.markdown(f"**Your Answer:** {response['answer']}")
            if 'evaluation' in response:
                st.markdown("**AI Feedback:**")
                st.info(response['evaluation']['feedback'])
            st.markdown("---")
        
        # Action buttons
        col1, col2 = st.columns(2)
        with col1:
            if st.button("View Results", type="primary"):
                st.session_state.current_page = "View Results"
                st.rerun()
        with col2:
            if st.button("Start New Interview"):
                st.session_state.interview_state = {
                    'current_question': 0,
                    'responses': [],
                    'start_time': None,
                    'candidate_id': f"candidate_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
                    'skill_scores': {
                        'technical_proficiency': 0,
                        'problem_solving': 0,
                        'best_practices': 0,
                        'communication': 0
                    }
                }
                st.rerun()

elif page == "View Results":
    st.markdown("## 📊 Comprehensive Interview Report")
    
    if not st.session_state.interview_state['responses']:
        st.warning("⚠️ No interview data available. Please complete an interview first.")
        st.info("💡 **Tip:** Complete the interview first to see your detailed performance report and feedback.")
    else:
        responses = st.session_state.interview_state['responses']
        candidate_name = st.session_state.interview_state.get('candidate_name', 'Candidate')
        interview_duration = None
        
        if st.session_state.interview_state['start_time']:
            end_time = responses[-1]['timestamp'] if responses else datetime.now()
            interview_duration = end_time - st.session_state.interview_state['start_time']
        
        # Overall Performance Summary
        scores = [r['evaluation']['score'] for r in responses if 'evaluation' in r]
        overall_score = sum(scores) / len(scores) if scores else 0
        
        # Interviewer's Final Assessment
        st.markdown(f"""
        <div style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; padding: 2rem; border-radius: 10px; margin-bottom: 2rem;">
            <h2>🎯 Final Interview Assessment for {candidate_name}</h2>
            <div style="display: flex; justify-content: space-between; align-items: center; margin-top: 1rem;">
                <div>
                    <h3>Overall Score: {overall_score:.1f}/100</h3>
                    <p>{"✅ PASS - Interview Successful!" if overall_score >= 70 else "❌ NEEDS IMPROVEMENT - Additional Training Recommended"}</p>
                </div>
                <div style="text-align: right;">
                    <p><strong>Interview Duration:</strong> {str(interview_duration).split('.')[0] if interview_duration else 'N/A'}</p>
                    <p><strong>Questions Completed:</strong> {len(responses)}/5</p>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)
        
        # Interviewer's Professional Summary
        st.markdown("### 👨‍💼 Interviewer's Professional Assessment")
        
        # Generate adaptive final assessment
        performance_insight = st.session_state.adaptive_interviewer.generate_performance_insight(responses)
        
        if overall_score >= 85:
            interviewer_summary = f"""
            **Exceptional Performance** - {candidate_name} demonstrates expert-level Excel proficiency with strong technical depth, 
            excellent problem-solving methodology, and clear understanding of enterprise best practices. This candidate is 
            ready for senior-level Excel responsibilities and could potentially mentor others.
            
            **Recommendation:** Strong hire for senior Excel analyst/developer positions.
            """
        elif overall_score >= 70:
            interviewer_summary = f"""
            **Solid Performance** - {candidate_name} shows good Excel fundamentals with practical problem-solving skills. 
            Some areas for growth identified, but overall demonstrates competency for Excel-focused roles with appropriate guidance.
            
            **Recommendation:** Hire with mentoring support for continued development.
            """
        elif overall_score >= 50:
            interviewer_summary = f"""
            **Developing Candidate** - {candidate_name} has basic Excel knowledge but requires significant skill building 
            to handle complex business scenarios. Would benefit from structured training program before taking on advanced responsibilities.
            
            **Recommendation:** Consider for junior roles with comprehensive training plan.
            """
        else:
            interviewer_summary = f"""
            **Needs Substantial Development** - {candidate_name} shows fundamental gaps in Excel knowledge that would require 
            extensive training to reach professional competency. Current skill level not sufficient for business-critical Excel work.
            
            **Recommendation:** Extensive Excel training required before consideration for Excel-focused roles.
            """
        
        st.markdown(f"""
        <div style="background: #f8f9fa; padding: 1.5rem; border-radius: 8px; border-left: 4px solid #007bff;">
            <div style="display: flex; align-items: center; margin-bottom: 1rem;">
                <div style="background: #007bff; color: white; border-radius: 50%; width: 40px; height: 40px; display: flex; align-items: center; justify-content: center; margin-right: 10px; font-weight: bold;">
                    AI
                </div>
                <strong style="color: #007bff;">Alex's Final Assessment</strong>
            </div>
            <p style="color: #333; margin: 0; line-height: 1.6;">{interviewer_summary}</p>
        </div>
        """, unsafe_allow_html=True)
        
        # Detailed Performance Breakdown
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("### 📈 Performance Metrics")
            st.metric("Overall Score", f"{overall_score:.1f}/100", 
                     delta=f"{overall_score - 70:.1f} vs Pass Threshold" if overall_score != 70 else None)
            
            # Score distribution
            if len(scores) > 1:
                st.markdown("**Score Progression:**")
                for i, score in enumerate(scores):
                    st.write(f"Question {i+1}: {score}/100")
        
        with col2:
            st.markdown("### 🎯 Skill Assessment")
            
            # Category analysis
            categories = {}
            for response in responses:
                if 'evaluation' in response:
                    cat = response['question']['category']
                    if cat not in categories:
                        categories[cat] = []
                    categories[cat].append(response['evaluation']['score'])
            
            for category, cat_scores in categories.items():
                avg_cat_score = sum(cat_scores) / len(cat_scores)
                st.metric(
                    category.replace('_', ' ').title(),
                    f"{avg_cat_score:.1f}/100",
                    delta=f"{avg_cat_score - overall_score:.1f} vs Average" if avg_cat_score != overall_score else None
                )
        
        # Detailed Question Analysis
        st.markdown("### 📝 Detailed Question Analysis")
        
        for i, response in enumerate(responses):
            with st.expander(f"Question {i+1}: {response['question']['category'].replace('_', ' ').title()}", expanded=False):
                st.markdown(f"**Question:** {response['question']['question']}")
                st.markdown(f"**Your Answer:** {response['answer']}")
                
                if 'evaluation' in response:
                    score = response['evaluation']['score']
                    st.markdown(f"**Score: {score}/100**")
                    st.markdown("**AI Feedback:**")
                    st.info(response['evaluation']['feedback'])
                    
                    # Model used indicator
                    model_used = response.get('model_used', 'Unknown')
                    model_icon = "🤖" if model_used == "fine_tuned" else "✨"
                    st.caption(f"{model_icon} Evaluated using: {model_used.replace('_', ' ').title()}")
        
        # Development Recommendations
        st.markdown("### 🚀 Development Recommendations")
        
        if overall_score >= 85:
            recommendations = [
                "Consider advanced Excel certification or Power BI training",
                "Explore VBA development for automation projects", 
                "Look into mentoring opportunities for junior team members",
                "Stay updated with latest Excel features and Power Platform integration"
            ]
        elif overall_score >= 70:
            recommendations = [
                "Practice with Power Query for data transformation tasks",
                "Study advanced formula techniques (array formulas, dynamic arrays)",
                "Learn more about Excel data modeling and relationships",
                "Focus on performance optimization techniques"
            ]
        elif overall_score >= 50:
            recommendations = [
                "Complete a comprehensive Excel course covering intermediate topics",
                "Practice with real-world business scenarios and case studies",
                "Focus on understanding Excel's core functions and features",
                "Work on projects that involve data analysis and reporting"
            ]
        else:
            recommendations = [
                "Start with Excel fundamentals training",
                "Practice basic formulas and functions daily",
                "Learn about Excel tables and basic data management",
                "Consider instructor-led training for structured learning"
            ]
        
        for i, rec in enumerate(recommendations, 1):
            st.markdown(f"{i}. {rec}")
        
        # Export functionality
        st.markdown("### 📤 Export Results")
        col1, col2 = st.columns(2)
        with col1:
            if st.button("Download PDF Report"):
                st.info("PDF generation feature would be implemented here")
        with col2:
            if st.button("Export to Excel"):
                # Generate Excel export
                data = []
                for i, response in enumerate(st.session_state.interview_state['responses']):
                    row = {
                        'Question': response['question']['question'],
                        'Your Answer': response['answer'],
                        'AI Feedback': response['evaluation']['feedback'] if 'evaluation' in response else 'N/A'
                    }
                    data.append(row)
                
                df = pd.DataFrame(data)
                csv = df.to_csv(index=False)
                st.download_button(
                    label="Download CSV File",
                    data=csv,
                    file_name=f"excel_interview_results_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                    mime="text/csv"
                )

elif page == "Settings":
    st.markdown("## Settings")
    
    # Model configuration
    st.markdown("### Model Configuration")
    model_choice = st.selectbox(
        "Select Model:",
        ["Mistral", "Gemma", "Gemini"],
        index=0
    )
    
    if model_choice == "Mistral":
        st.info("Mistral model selected. This is the preferred model for Excel evaluation.")
    elif model_choice == "Gemma":
        st.info("Gemma model selected. This is a good alternative to Mistral.")
    elif model_choice == "Gemini":
        st.info("Gemini model selected. This will be used as a fallback if other models fail.")
    
    # API key configuration
    if model_choice == "Gemini":
        gemini_api_key = st.text_input(
            "Enter your Google Gemini API Key:",
            type="password",
            value=st.session_state.get("gemini_api_key", "")
        )
        
        if st.button("Save API Key"):
            st.session_state.gemini_api_key = gemini_api_key
            Config.GEMINI_API_KEY = gemini_api_key
            st.success("API key saved successfully!")
            st.rerun()
    
    # Question bank configuration
    st.markdown("### Question Bank Configuration")
    st.info("Question bank is currently loaded from data/question_bank.json")
    
    # Reset interview state
    if st.button("Reset Interview State"):
        st.session_state.interview_state = {
            'current_question': 0,
            'responses': [],
            'start_time': None,
            'candidate_id': f"candidate_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
            'skill_scores': {
                'technical_proficiency': 0,
                'problem_solving': 0,
                'best_practices': 0,
                'communication': 0
            }
        }
        st.success("Interview state reset successfully!")