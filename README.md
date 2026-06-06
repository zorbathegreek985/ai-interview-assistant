# 🤖 AI Interview Assistant

AI Interview Assistant is a production-ready, full-stack AI application designed to simulate real-world technical and HR interviews. It leverages Generative AI, Speech-to-Text, and Natural Language Processing to provide candidates with a realistic interview experience and actionable feedback.

## 🚀 Key Features

- **Multi-Category Interviews**: Support for HR, Technical, Behavioral, Data Analytics, and Machine Learning interviews.
- **Voice-to-Text Integration**: Record responses using your microphone; transcribed in real-time using OpenAI Whisper.
- **Dynamic Question Generation**: Questions tailored to your role, experience level, skills, and uploaded resume.
- **Comprehensive Evaluation**: Every answer is scored based on relevance, completeness, clarity, technical correctness, and confidence.
- **AI Feedback & Learning Roadmap**: Receive detailed feedback, ideal answers, and a personalized learning plan.
- **Interactive Dashboard**: Visualize performance with radar charts, bar graphs, and historical tracking.
- **Resume Parsing**: Automatically extract context from your PDF resume to generate personalized questions.

## 🛠️ Tech Stack

- **Framework**: [Streamlit](https://streamlit.io/)
- **LLM & API**: OpenAI GPT-4o, LangChain
- **Speech AI**: OpenAI Whisper
- **NLP**: Hugging Face Transformers (Sentiment Analysis)
- **Database**: SQLite
- **Visualization**: Plotly, Pandas
- **File Handling**: PyPDF2

## 📂 Project Structure

```text
ai-interview-assistant/
├── data/               # Database storage
├── models/             # Local model caches
├── recordings/         # Temporary audio recordings
├── reports/            # Generated PDF/Markdown reports
├── src/
│   ├── database.py         # SQLite management
│   ├── question_generator.py # LLM-based question logic
│   ├── answer_evaluator.py  # Grading & scoring logic
│   ├── feedback_generator.py # Report generation
│   ├── speech_to_text.py    # Whisper API integration
│   ├── sentiment_analysis.py # NLP sentiment pipeline
│   └── utils.py             # PDF parsing & helper funcs
├── app.py              # Main Streamlit application
├── requirements.txt    # Project dependencies
└── README.md
```

## ⚙️ Installation & Setup

1. **Clone the repository**:
   ```bash
   git clone https://github.com/yourusername/ai-interview-assistant.git
   cd ai-interview-assistant
   ```

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Set up Environment Variables**:
   Create a `.env` file in the root directory and add your OpenAI API Key:
   ```env
   OPENAI_API_KEY=your_openai_api_key_here
   ```

4. **Run the Application**:
   ```bash
   streamlit run app.py
   ```

## 🚢 Deployment

### Streamlit Community Cloud
1. Push your code to a GitHub repository.
2. Connect your repo to [Streamlit Cloud](https://share.streamlit.io/).
3. Add `OPENAI_API_KEY` to the "Secrets" section in the dashboard.

### Docker
```dockerfile
# Use python:3.9-slim
FROM python:3.9-slim
WORKDIR /app
COPY . .
RUN pip install -r requirements.txt
EXPOSE 8501
CMD ["streamlit", "run", "app.py"]
```

## 📝 API Documentation

The project uses internal classes for core logic:
- `QuestionGenerator`: Generates N questions based on role context.
- `AnswerEvaluator`: Returns a JSON object with scores and feedback.
- `SpeechToText`: Converts `.wav` recordings to text.
- `DatabaseManager`: Handles session persistence.

## 🔮 Future Improvements

- [ ] Real-time facial expression analysis using OpenCV.
- [ ] Support for local LLMs (Llama 3, Mistral) via Ollama.
- [ ] PDF Export for the final interview report.
- [ ] Integration with LinkedIn for automatic profile fetching.

## 📄 License
This project is licensed under the MIT License.
