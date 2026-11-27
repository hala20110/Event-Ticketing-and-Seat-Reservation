from fastapi import FastAPI
from pydantic import BaseModel
import chromadb
import json
from llm_client import get_answer, get_embedding

app = FastAPI(title="Ask Your Logs API")

chroma_client = chromadb.PersistentClient(path="./chroma_db")
collection = chroma_client.get_collection(name="logs")

class AskRequest(BaseModel):
    question: str

class SummarizeRequest(BaseModel):
    question: str

@app.post("/ask")
def ask_question(request: AskRequest):
    question_vector = get_embedding(request.question)
    
    results = collection.query(query_embeddings=[question_vector], n_results=2)
    context = "\n---\n".join(results['documents'][0])
    
    prompt = f"""
    You are an expert DevOps engineer. 
    Answer the question based ONLY on the logs provided. 
    If the answer is not in the logs, say "I don't know based on the logs."

    Logs:
    {context}

    Question: {request.question}
    """
    
    answer = get_answer(prompt, use_json=False)
    
    return {
        "question": request.question,
        "answer": answer,
        "sources": results['documents'][0]
    }

@app.post("/summarize")
def summarize_incident(request: SummarizeRequest):
    question_vector = get_embedding(request.question)
    
    results = collection.query(query_embeddings=[question_vector], n_results=2)
    context = "\n---\n".join(results['documents'][0])
    
    prompt = f"""
    You are an incident response bot. 
    Read the logs and output a JSON object.
    The JSON must have exactly these keys:
    - "error_type": (string)
    - "likely_cause": (string)
    - "affected_component": (string)
    - "suggested_fix": (string)

    Do not output any markdown, do not output any text outside the JSON.

    Logs:
    {context}
    """
    
    json_string = get_answer(prompt, use_json=True)
    
    data = json.loads(json_string)
    return data