import os
from dotenv import load_dotenv
from google import genai
from src.rag import search
from src.agent_system import HealthcareAgent

load_dotenv()

# Initialize Gemini client
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))


def ask_question(question):
    """
    Enhanced question answering with agentic reasoning
    """
    # Use the agentic system for complex queries
    agent = HealthcareAgent()
    state = agent.run(question)
    
    return state['final_answer'], state['retrieved_docs'], state

def ask_question_simple(question):
    """
    Simple RAG-based question answering (legacy)
    """
    docs = search(question, k=5)

    context = "\n\n".join([d.page_content for d in docs])

    prompt = f"""
You are a healthcare coordination assistant AI.
Answer ONLY using the context below.
If answer is not found, say "Not available in dataset".

Context:
{context}

Question: {question}

Give answer in bullet points.
Also mention which Week + Service records were used.
"""

    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=prompt
    )

    return response.text, docs