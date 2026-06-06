from langchain_openai import ChatOpenAI
from langchain.prompts import PromptTemplate
from langchain.chains import LLMChain
import json
import os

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
        2. Overall Performance Analysis
        3. Key Strengths
        4. Key Weaknesses
        5. Missing Concepts / Knowledge Gaps
        6. Personalized Learning Roadmap
        7. Hiring Recommendation
        
        Format the output in professional Markdown.
        """
        
        interview_data_str = json.dumps(interview_data, indent=2)
        
        prompt = PromptTemplate(
            input_variables=["interview_data_str"],
            template=prompt_template
        )
        
        chain = LLMChain(llm=self.llm, prompt=prompt)
        return chain.run({"interview_data_str": interview_data_str})
