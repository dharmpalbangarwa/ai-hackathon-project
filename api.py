
from fastapi import FastAPI
from pydantic import BaseModel

from src.retriever import retrieve_chunks
from src.llm_service import generate_answer


# Create the FastAPI application
app = FastAPI(title="ResearchIQ API")


# Define the format of an incoming question 
class AskRequest(BaseModel):
    question: str
    paper_id: str | None = None
#This defines what the frontend must send. It expects a question and optionally a paper ID.

# Define the /ask endpoint
@app.post("/ask")#This creates an endpoint that accepts questions. The frontend will send a POST request to it.
#The endpoint then calls our retriever and LLM service, and returns a JSON response containing:
#- The original question.
#- The generated answer.
#- The sources used, including paper title and page.
def ask_question(request: AskRequest):

    # Step 1: Retrieve relevant chunks
    retrieved_chunks = retrieve_chunks(
        query=request.question,
        top_k=5,
        paper_id=request.paper_id
    )

    # Step 2: Generate answer using DeepSeek
    answer = generate_answer(
        query=request.question,
        retrieved_chunks=retrieved_chunks
    )

    # Step 3: Return answer and source information
    sources = []

    for chunk in retrieved_chunks:
        sources.append({
            "paper_id": chunk["metadata"].get("paper_id"),
            "title": chunk["metadata"].get("title"),
            "page": chunk["metadata"].get("page"),
            "text": chunk["text"]
        })

    return {
        "question": request.question,
        "answer": answer,
        "sources": sources
    }


# Basic health-check endpoint
@app.get("/")
def home():
    return {"message": "ResearchIQ API is running"}
