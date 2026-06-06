from langchain_openai import ChatOpenAI
from langchain.prompts import PromptTemplate
from langchain.chains import LLMChain
import json
import os

class AnswerEvaluator:
    def __init__(self, api_key=None):
        self.api_key = api_key or os.getenv("OPENAI_API_KEY")
        self.llm = ChatOpenAI(
            model="gpt-4o",
            temperature=0.3,
            openai_api_key=self.api_key
        )

    def evaluate_answer(self, question, answer, role, experience_level):
        prompt_template = """
        You are an expert interviewer. Evaluate the candidate's answer to the following question.
        
        Role: {role}
        Experience Level: {experience_level}
        Question: {question}
        Candidate Answer: {answer}
        
        Evaluate the answer based on:
        1. Relevance (1-10)
        2. Completeness (1-10)
        3. Communication Clarity (1-10)
        4. Technical Correctness (1-10)
        5. Confidence Indicators (1-10)
        
        Provide the output in JSON format with keys:
        "relevance", "completeness", "clarity", "correctness", "confidence", "feedback", "ideal_answer"
        """
        
        prompt = PromptTemplate(
            input_variables=["role", "experience_level", "question", "answer"],
            template=prompt_template
        )
        
        chain = LLMChain(llm=self.llm, prompt=prompt)
        response = chain.run({
            "role": role,
            "experience_level": experience_level,
            "question": question,
            "answer": answer
        })
        
        try:
            # Extract JSON from response if there's any markdown
            json_str = response.strip()
            if "```json" in json_str:
                json_str = json_str.split("```json")[1].split("```")[0].strip()
            elif "```" in json_str:
                json_str = json_str.split("```")[1].split("```")[0].strip()
            return json.loads(json_str)
        except Exception as e:
            print(f"Error parsing evaluation: {e}")
            return {
                "relevance": 5, "completeness": 5, "clarity": 5, 
                "correctness": 5, "confidence": 5, 
                "feedback": "Error evaluating answer.", "ideal_answer": "N/A"
            }

class FeedbackGenerator:
    def __init__(self, api_key=None):
        self.api_key = api_key or os.getenv("OPENAI_API_KEY")
        self.llm = ChatOpenAI(
            model="gpt-4o",
            temperature=0.5,
            openai_api_key=self.api_key
        )

    def generate_final_report(self, interview_data):
        """
        interview_data: List of dicts with {question, answer, evaluation}
        """
        prompt_template = """
        Based on the following interview transcript and evaluations, generate a comprehensive final report.
        
        Interview Data:
        {interview_data_str}
        
        The report should include:
        1. Executive Summary
        2. Strengths
        3. Weaknesses/Areas for Improvement
        4. Skill Gap Analysis
        5. Personalized Learning Roadmap
        6. Final Hiring Recommendation (Hire/No Hire/Conditional Hire)
        
        Format the output in professional Markdown.
        """
        
        interview_data_str = json.dumps(interview_data, indent=2)
        
        prompt = PromptTemplate(
            input_variables=["interview_data_str"],
            template=prompt_template
        )
        
        chain = LLMChain(llm=self.llm, prompt=prompt)
        return chain.run({"interview_data_str": interview_data_str})
