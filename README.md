# 🎯 Excel Technical Interviewer

An AI-powered technical interviewer that conducts comprehensive Excel skill assessments, providing intelligent evaluation and professional feedback.

![Python](https://img.shields.io/badge/python-v3.8+-blue.svg)
![Streamlit](https://img.shields.io/badge/streamlit-v1.28+-red.svg)
![Transformers](https://img.shields.io/badge/transformers-v4.35+-orange.svg)
![License](https://img.shields.io/badge/license-MIT-green.svg)
![Status](https://img.shields.io/badge/status-production%20ready-brightgreen.svg)

## 🌟 **Features**

### **🤖 Intelligent AI Interviewer**
- **Dual Model System**: Fine-tuned DialoGPT model + Gemini API fallback
- **Adaptive Conversation**: Context-aware interviewer persona ("Alex")
- **Smart Fallback**: Automatic model switching for optimal performance (15-second timeout)
- **Random Questions**: 5 questions randomly selected from 10 comprehensive scenarios

### **📊 Comprehensive Assessment**
- **Technical Accuracy**: Evaluates Excel knowledge and best practices
- **Solution Approach**: Assesses problem-solving methodology
- **Industry Standards**: Modern Excel features (Power Query, Tables, Power Pivot)
- **Professional Scoring**: 0-100 scale with detailed feedback and recommendations

### **🎪 Professional Interview Experience**
- **Structured Flow**: Introduction → Questions → Evaluation → Summary
- **Real-time Feedback**: Immediate response evaluation with expert insights
- **Progress Tracking**: Visual indicators and completion status
- **Export Ready**: Professional interview reports with hiring recommendations

## � **Quick Start**

### **Prerequisites**
- Python 3.8+
- Google Gemini API key ([Get one here](https://makersuite.google.com/))
- Hugging Face account (optional, for fine-tuned model access)

### **Installation**

1. **Clone the repository**
```bash
git clone https://github.com/yourusername/excel-technical-interviewer.git
cd excel-technical-interviewer
```

2. **Install dependencies**
```bash
pip install -r requirements.txt
```

3. **Set up API keys**
```bash
# Option 1: Environment variables (recommended for production)
export GEMINI_API_KEY="your_gemini_api_key_here"
export HUGGINGFACE_TOKEN="your_huggingface_token_here"

# Option 2: Create .env file (for local development)
echo "GEMINI_API_KEY=your_gemini_api_key_here" > .env
echo "HUGGINGFACE_TOKEN=your_huggingface_token_here" >> .env
```

4. **Run the application**
```bash
streamlit run app.py
```

5. **Open your browser**
```
Navigate to: http://localhost:8501
```

## 📖 **Usage Guide**

### **For Interviewers**
1. **Launch the app** and enter candidate information
2. **Select model preference** (Fine-tuned or Gemini API)
3. **Begin interview** with AI-guided professional introduction
4. **Monitor progress** as candidate answers 5 random questions
5. **Review comprehensive report** with scores and recommendations

### **For Candidates** 
1. **Professional Introduction**: Meet "Alex", your AI interviewer
2. **Answer Questions**: Respond to realistic Excel scenarios
3. **Get Feedback**: Receive immediate expert evaluation
4. **Final Assessment**: View detailed performance analysis

## 🛠️ **Technology Stack**

### **Frontend**
- **Streamlit**: Interactive web interface with real-time updates
- **Python**: Clean, maintainable backend logic

### **AI Models**
- **Primary**: Google Gemini 1.5 Flash API (reliable, fast responses)
- **Secondary**: Fine-tuned DialoGPT-medium (specialized Excel knowledge)
- **Fine-tuning**: LoRA (Low-Rank Adaptation) for efficient training

### **ML Framework**
- **Transformers**: State-of-the-art model handling
- **PEFT**: Parameter-efficient fine-tuning
- **BitsAndBytes**: Model quantization for efficiency

## 📊 Question Categories

- **Performance Optimization**: Large file handling, formula optimization, calculation efficiency
- **Process Automation**: VBA, Power Query, workflow improvements, data transformation
- **Problem Solving**: Complex scenarios, troubleshooting, error resolution
- **Advanced Features**: Power Pivot, advanced formulas, data analysis tools
- **Best Practices**: Modern Excel techniques, structured references, professional development

## 🔧 Configuration

### **Model Settings** (`config.py`)
```python
# Customize these settings
MAX_QUESTIONS = 5                    # Number of questions per interview
TIME_LIMIT_MINUTES = 30             # Total interview time limit
PASSING_SCORE = 70                  # Minimum score for passing
GEMINI_MODEL = "gemini-1.5-flash"   # Gemini model version
```

### **Fine-tuning Parameters**
```python
LOAD_IN_4BIT = True                 # Enable 4-bit quantization
QUANTIZATION_TYPE = "nf4"           # Quantization method
USE_DOUBLE_QUANT = True             # Double quantization for memory
```

## 📁 Project Structure

```
excel-interviewer/
├── 📄 app.py                          # Main Streamlit application
├── 🤖 model.py                        # Dual model management system
├── 📊 evaluation.py                   # Question loading and evaluation logic
├── 🧠 adaptive_interviewer.py         # Intelligent interviewer personality
├── ⚙️  config.py                      # Configuration settings
├── 📋 requirements.txt                # Python dependencies
├── 📖 README.md                       # This file
├── 🚫 .gitignore                      # Git ignore rules
├── 📂 data/
│   └── 📄 question_bank.json          # Excel interview questions (10 scenarios)
├── 🧬 fine_tuned_excel_interviewer/   # Fine-tuned model files
└── 📝 SAMPLE_INTERVIEW_TRANSCRIPTS.md # Example interview sessions
```

## 🧠 **AI Architecture**

### **Adaptive Interviewer System**
```python
class AdaptiveInterviewer:
    - get_interviewer_context()     # Context-aware responses
    - generate_performance_insight() # Real-time performance analysis
    - skip_question_handling()      # Graceful skip management
```

### **Smart Model Fallback**
```python
def generate_response(prompt):
    try:
        # Attempt fine-tuned model (15-second timeout)
        return fine_tuned_model.generate(prompt)
    except TimeoutError:
        # Automatic fallback to Gemini API
        return gemini_api.generate(prompt)
```

### **Expert Evaluation Criteria**
- **Technical Accuracy**: Correctness of Excel knowledge
- **Solution Approach**: Problem-solving methodology assessment  
- **Missing Elements**: Gap analysis in candidate responses
- **Industry Perspective**: Real-world applicability evaluation
- **Improvement Recommendations**: Actionable development suggestions

## 📈 **Performance Metrics**

### **Scoring System**
- **0-49**: Needs significant improvement
- **50-69**: Developing skills, requires practice
- **70-84**: Good proficiency, minor gaps
- **85-94**: Strong skills, excellent knowledge
- **95-100**: Expert level, exceptional performance

### **Evaluation Categories**
- **Overall Performance**: Weighted average across all responses
- **Category Analysis**: Performance by Excel skill domain
- **Technical Depth**: Complexity and accuracy of solutions
- **Best Practices**: Modern Excel methodology adoption

## 🔒 **Security & Privacy**

### **API Key Management**
- ✅ Environment variables for production
- ✅ `.env` file support for development  
- ✅ No hardcoded secrets in codebase
- ✅ Comprehensive `.gitignore` protection

### **Data Handling**
- ✅ No persistent storage of responses
- ✅ Local processing of interview data
- ✅ Secure API communications
- ✅ Interview session isolation

## 🚀 **Deployment Options**

### **Local Development**
```bash
streamlit run app.py
```

### **Streamlit Cloud**
1. Fork this repository
2. Connect to Streamlit Cloud
3. Add environment variables in dashboard
4. Deploy automatically

### **Docker Deployment**
```dockerfile
FROM python:3.8-slim
COPY . /app
WORKDIR /app
RUN pip install -r requirements.txt
CMD streamlit run app.py --server.port 8501
```

## 🤝 **Contributing**

We welcome contributions! Please see our contribution guidelines:

1. **Fork** the repository
2. **Create** a feature branch (`git checkout -b feature/amazing-feature`)
3. **Commit** your changes (`git commit -m 'Add amazing feature'`)
4. **Push** to the branch (`git push origin feature/amazing-feature`)
5. **Open** a Pull Request

### **Development Setup**
```bash
# Clone your fork
git clone https://github.com/yourusername/excel-technical-interviewer.git

# Install development dependencies
pip install -r requirements.txt

# Run tests (if available)
python -m pytest

# Start development server
streamlit run app.py
```

## 📄 **License**

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🆘 **Support & Troubleshooting**

### **Common Issues**

**Problem**: "No models available" error
**Solution**: Check API keys are set correctly in environment variables

**Problem**: Fine-tuned model loading slowly
**Solution**: The system automatically falls back to Gemini after 15 seconds

**Problem**: Import errors
**Solution**: Ensure all dependencies are installed: `pip install -r requirements.txt`

### **Getting Help**
- 📖 Check the [documentation](README.md)
- 💬 Review [sample interview transcripts](SAMPLE_INTERVIEW_TRANSCRIPTS.md)
- 🐛 [Open an issue](https://github.com/yourusername/excel-technical-interviewer/issues) with detailed error information
- 💡 [Start a discussion](https://github.com/yourusername/excel-technical-interviewer/discussions) for questions

## 🏆 **Acknowledgments**

- **Google Gemini API** for reliable AI responses
- **Hugging Face Transformers** for the ML framework
- **Streamlit** for the amazing web app framework
- **PEFT Library** for efficient fine-tuning capabilities

## 📊 **Project Stats**

- **Lines of Code**: ~1,500
- **Response Time**: <15 seconds (with fallback)
- **Model Size**: Fine-tuned model ~355M parameters
- **Training Time**: ~30 minutes on CPU
- **Question Pool**: 10 comprehensive scenarios
- **Interview Length**: ~30 minutes

---

**Built with ❤️ for Excel professionals and technical interviewers**

*Want to contribute or have questions? We'd love to hear from you!*
