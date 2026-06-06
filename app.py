import streamlit as st
import os
import time
import json
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime
from streamlit_mic_recorder import mic_recorder
from dotenv import load_dotenv

# Import internal modules
from src.database import DatabaseManager
from src.question_generator import QuestionGenerator
from src.answer_evaluator import AnswerEvaluator
from src.feedback_generator import FeedbackGenerator
from src.speech_to_text import SpeechToText
from src.sentiment_analysis import SentimentAnalyzer
from src.utils import extract_text_from_pdf, calculate_average_scores

# Load environment variables
load_dotenv()

# Page configuration
st.set_page_config(
    page_title="AI Interview Assistant",
    page_icon="🤖",
    layout="wide"
)

# Initialize Session State
if 'current_page' not in st.session_state:
    st.session_state.current_page = "Home"
if 'user_id' not in st.session_state:
    st.session_state.user_id = None
if 'interview_id' not in st.session_state:
    st.session_state.interview_id = None
if 'questions' not in st.session_state:
    st.session_state.questions = []
if 'current_q_idx' not in st.session_state:
    st.session_state.current_q_idx = 0
if 'answers' not in st.session_state:
    st.session_state.answers = []
if 'evaluations' not in st.session_state:
    st.session_state.evaluations = []
if 'interview_complete' not in st.session_state:
    st.session_state.interview_complete = False

# Initialize components
db = DatabaseManager()
# Note: In a real app, you'd get the API key from a safe place or user input
api_key = os.getenv("OPENAI_API_KEY")
if not api_key:
    st.sidebar.warning("OpenAI API Key not found. Please provide it in the sidebar.")
    api_key = st.sidebar.text_input("Enter OpenAI API Key", type="password")

if api_key:
    q_gen = QuestionGenerator(api_key)
    evaluator = AnswerEvaluator(api_key)
    feedback_gen = FeedbackGenerator(api_key)
    stt = SpeechToText(api_key)
    sentiment_analyzer = SentimentAnalyzer()

# UI Styles
st.markdown("""
    <style>
    .main {
        background-color: #f5f7f9;
    }
    .stButton>button {
        width: 100%;
        border-radius: 5px;
        height: 3em;
        background-color: #007bff;
        color: white;
    }
    .stMetric {
        background-color: #ffffff;
        padding: 15px;
        border-radius: 10px;
        box-shadow: 0 2px 4px rgba(0,0,0,0.05);
    }
    </style>
    """, unsafe_allow_html=True)

def reset_interview():
    st.session_state.questions = []
    st.session_state.current_q_idx = 0
    st.session_state.answers = []
    st.session_state.evaluations = []
    st.session_state.interview_complete = False
    st.session_state.interview_id = None

# --- NAVIGATION ---
with st.sidebar:
    st.title("🤖 Interview Coach")
    st.info("Your AI-powered career partner.")
    
    page = st.radio("Navigation", ["Home", "Interview", "History", "About"])
    st.session_state.current_page = page
    
    if st.button("New Interview"):
        reset_interview()
        st.session_state.current_page = "Home"
        st.rerun()

# --- HOME PAGE ---
if st.session_state.current_page == "Home":
    st.title("🚀 AI Interview Assistant")
    st.subheader("Prepare for your dream job with AI-powered mock interviews.")
    
    col1, col2 = st.columns(2)
    
    with col1:
        username = st.text_input("Enter your name", value="Candidate")
        role = st.text_input("Target Role", placeholder="e.g. Senior Software Engineer")
        exp_level = st.selectbox("Experience Level", ["Entry Level", "Junior", "Mid-Level", "Senior", "Lead/Manager"])
        interview_type = st.selectbox("Interview Type", [
            "HR Interview", "Technical Interview", "Behavioral Interview", 
            "Data Analytics Interview", "Machine Learning Interview"
        ])
        
    with col2:
        skills = st.text_area("Key Skills (comma separated)", placeholder="Python, React, System Design...")
        resume_file = st.file_uploader("Upload Resume (Optional)", type=["pdf"])
        num_questions = st.slider("Number of Questions", 3, 10, 5)

    if st.button("Start Interview"):
        if not api_key:
            st.error("Please provide an OpenAI API key.")
        else:
            with st.spinner("Preparing your interview questions..."):
                st.session_state.user_id = db.add_user(username)
                
                resume_text = ""
                if resume_file:
                    resume_text = extract_text_from_pdf(resume_file)
                
                # Generate Questions
                questions = q_gen.generate_questions(
                    role, exp_level, interview_type, skills, resume_text, num_questions
                )
                
                st.session_state.questions = questions
                st.session_state.role = role
                st.session_state.exp_level = exp_level
                st.session_state.interview_type = interview_type
                st.session_state.skills = skills
                
                # Create interview record
                st.session_state.interview_id = db.save_interview(
                    st.session_state.user_id, interview_type, role, exp_level, 0, {}
                )
                
                st.session_state.current_page = "Interview"
                st.rerun()

# --- INTERVIEW PAGE ---
elif st.session_state.current_page == "Interview":
    if not st.session_state.questions:
        st.warning("No active interview. Please start one from the Home page.")
    elif st.session_state.interview_complete:
        st.success("Interview Complete! Click 'View Results' to see your feedback.")
        if st.button("View Results"):
            st.session_state.current_page = "Results"
            st.rerun()
    else:
        q_idx = st.session_state.current_q_idx
        total_q = len(st.session_state.questions)
        
        st.progress((q_idx) / total_q)
        st.header(f"Question {q_idx + 1} of {total_q}")
        
        current_q = st.session_state.questions[q_idx]
        st.info(current_q)
        
        tab1, tab2 = st.tabs(["🎙️ Voice Response", "⌨️ Text Response"])
        
        answer_text = ""
        
        with tab1:
            st.write("Record your answer:")
            audio_data = mic_recorder(
                start_prompt="Start Recording",
                stop_prompt="Stop Recording",
                key=f"recorder_{q_idx}"
            )
            
            if audio_data:
                # Save audio to temporary file
                audio_path = f"recordings/ans_{st.session_state.interview_id}_{q_idx}.wav"
                os.makedirs("recordings", exist_ok=True)
                with open(audio_path, "wb") as f:
                    f.write(audio_data['bytes'])
                
                with st.spinner("Transcribing..."):
                    transcription = stt.transcribe(audio_path)
                    st.session_state.last_transcription = transcription
                
                st.write("**Transcribed Text:**")
                st.write(st.session_state.get('last_transcription', ''))

        with tab2:
            answer_text = st.text_area("Type your answer here:", 
                                     value=st.session_state.get('last_transcription', ''),
                                     key=f"text_ans_{q_idx}", 
                                     height=200)

        if st.button("Submit Answer"):
            final_answer = answer_text if answer_text else st.session_state.get('last_transcription', '')
            
            if not final_answer:
                st.error("Please provide an answer either via voice or text.")
            else:
                with st.spinner("Evaluating your response..."):
                    # Evaluation
                    evaluation = evaluator.evaluate_answer(
                        current_q, final_answer, st.session_state.role, st.session_state.exp_level
                    )
                    
                    # Sentiment Analysis
                    sentiment = sentiment_analyzer.analyze(final_answer)
                    evaluation['sentiment'] = sentiment
                    
                    # Store
                    st.session_state.answers.append(final_answer)
                    st.session_state.evaluations.append(evaluation)
                    
                    db.save_transcript(
                        st.session_state.interview_id,
                        current_q,
                        final_answer,
                        evaluation['feedback'],
                        evaluation
                    )
                    
                    # Clear transcription for next question
                    if 'last_transcription' in st.session_state:
                        del st.session_state['last_transcription']
                    
                    # Move to next question or finish
                    if q_idx + 1 < total_q:
                        st.session_state.current_q_idx += 1
                        st.rerun()
                    else:
                        st.session_state.interview_complete = True
                        # Generate final report
                        avg_scores = calculate_average_scores(st.session_state.evaluations)
                        overall_score = sum(avg_scores.values()) / len(avg_scores) if avg_scores else 0
                        
                        interview_data = []
                        for i in range(len(st.session_state.questions)):
                            interview_data.append({
                                "question": st.session_state.questions[i],
                                "answer": st.session_state.answers[i],
                                "evaluation": st.session_state.evaluations[i]
                            })
                        
                        report = feedback_gen.generate_final_report(interview_data)
                        
                        # Update DB with final score and report
                        with db._get_connection() as conn:
                            cursor = conn.cursor()
                            cursor.execute(
                                "UPDATE interviews SET overall_score = ?, report_json = ? WHERE id = ?",
                                (overall_score, json.dumps({"markdown_report": report, "averages": avg_scores}), st.session_state.interview_id)
                            )
                        
                        st.session_state.final_report = report
                        st.session_state.avg_scores = avg_scores
                        st.rerun()

# --- RESULTS PAGE ---
elif st.session_state.current_page == "Results" or (st.session_state.current_page == "Interview" and st.session_state.interview_complete):
    st.title("📊 Interview Performance Report")
    
    if 'avg_scores' in st.session_state:
        avg_scores = st.session_state.avg_scores
        
        # Dashboard Overview
        m1, m2, m3, m4, m5 = st.columns(5)
        m1.metric("Correctness", f"{avg_scores['correctness']}/10")
        m2.metric("Completeness", f"{avg_scores['completeness']}/10")
        m3.metric("Clarity", f"{avg_scores['clarity']}/10")
        m4.metric("Relevance", f"{avg_scores['relevance']}/10")
        m5.metric("Confidence", f"{avg_scores['confidence']}/10")
        
        col1, col2 = st.columns(2)
        
        with col1:
            # Radar Chart
            categories = list(avg_scores.keys())
            values = list(avg_scores.values())
            
            fig = go.Figure()
            fig.add_trace(go.Scatterpolar(
                r=values,
                theta=categories,
                fill='toself',
                name='Performance'
            ))
            fig.update_layout(
                polar=dict(radialaxis=dict(visible=True, range=[0, 10])),
                showlegend=False,
                title="Skill Breakdown"
            )
            st.plotly_chart(fig)
            
        with col2:
            # Bar Chart
            df_scores = pd.DataFrame({
                'Metric': categories,
                'Score': values
            })
            fig2 = px.bar(df_scores, x='Metric', y='Score', color='Score', 
                         color_continuous_scale='RdYlGn', range_y=[0, 10])
            st.plotly_chart(fig2)

        # Final Report
        st.divider()
        st.markdown(st.session_state.final_report)
        
        # Detailed Question Analysis
        with st.expander("View Question-by-Question Analysis"):
            for i in range(len(st.session_state.questions)):
                st.subheader(f"Q{i+1}: {st.session_state.questions[i]}")
                st.write(f"**Your Answer:** {st.session_state.answers[i]}")
                eval_data = st.session_state.evaluations[i]
                st.write(f"**Feedback:** {eval_data['feedback']}")
                st.write(f"**Ideal Answer:** {eval_data['ideal_answer']}")
                st.write(f"**Sentiment:** {eval_data['sentiment']['label']} (Score: {eval_data['sentiment']['score']:.2f})")
                st.divider()

# --- HISTORY PAGE ---
elif st.session_state.current_page == "History":
    st.title("📜 Interview History")
    if st.session_state.user_id:
        history = db.get_interview_history(st.session_state.user_id)
        if history:
            df_history = pd.DataFrame(history, columns=["ID", "Type", "Role", "Date", "Score"])
            st.table(df_history)
        else:
            st.info("No interview history found.")
    else:
        st.info("Please start an interview first to see history.")

# --- ABOUT PAGE ---
elif st.session_state.current_page == "About":
    st.title("ℹ️ About AI Interview Assistant")
    st.markdown("""
    This project is a complete production-ready AI solution designed to help candidates prepare for interviews.
    
    ### Key Features:
    - **Multi-modal:** Support for both Voice and Text responses.
    - **Smart Evaluation:** Uses LLMs to grade answers based on multiple professional criteria.
    - **Personalized Feedback:** Get detailed reports, skill gap analysis, and learning roadmaps.
    - **Speech AI:** Integrated Whisper transcription.
    - **Data Visualizations:** Radar and bar charts for performance tracking.
    
    ### Tech Stack:
    - **Frontend:** Streamlit
    - **LLM:** OpenAI GPT-4o
    - **Speech-to-Text:** OpenAI Whisper
    - **Database:** SQLite
    - **NLP:** Hugging Face Transformers
    """)
