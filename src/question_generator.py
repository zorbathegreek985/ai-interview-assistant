from langchain_openai import ChatOpenAI
from langchain.prompts import PromptTemplate
from langchain.chains import LLMChain
import os

class QuestionGenerator:
    def __init__(self, api_key=None):
        self.api_key = api_key or os.getenv("OPENAI_API_KEY")
        self.llm = ChatOpenAI(
            model="gpt-4o",
            temperature=0.7,
            openai_api_key=self.api_key
        )

    def generate_questions(self, role, experience_level, interview_type, skills, resume_text=None, num_questions=5):
        prompt_template = """
        You are an expert {interview_type} interviewer. 
        Generate {num_questions} high-quality interview questions for a {role} position.
        Candidate Experience Level: {experience_level}
        Key Skills: {skills}
        {resume_context}
        
        The questions should range from basic to advanced and cover technical knowledge, problem-solving, and practical scenarios.
        Format the output as a numbered list.
        """
        
        resume_context = f"Candidate Resume Content: {resume_text}" if resume_text else ""
        
        prompt = PromptTemplate(
            input_variables=["interview_type", "num_questions", "role", "experience_level", "skills", "resume_context"],
            template=prompt_template
        )
        
        chain = LLMChain(llm=self.llm, prompt=prompt)
        response = chain.run({
            "interview_type": interview_type,
            "num_questions": num_questions,
            "role": role,
            "experience_level": experience_level,
            "skills": skills,
            "resume_context": resume_context
        })
        
        # Parse response into a list
        questions = [q.strip() for q in response.strip().split('\n') if q.strip()]
        # Remove leading numbers if present (e.g., "1. Question" -> "Question")
        cleaned_questions = []
        for q in questions:
            if q and q[0].isdigit() and ('. ' in q or ') ' in q):
                cleaned_questions.append(q.split('. ', 1)[-1].split(') ', 1)[-1])
            else:
                cleaned_questions.append(q)
                
        return cleaned_questions[:num_questions]
