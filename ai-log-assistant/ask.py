import chromadb
import ollama

chroma_client = chromadb.PersistentClient(path="./chroma_db")
collection = chroma_client.get_collection(name="logs")

question = "Why did the consumer crash?"

print(f"Question: {question}\n")
print("Searching logs...")

response = ollama.embed(model='nomic-embed-text', input=question)
question_vector = response['embeddings'][0]


results = collection.query(
    query_embeddings=[question_vector],
    n_results=2
)

retrieved_docs = results['documents'][0]
context = "\n---\n".join(retrieved_docs)

print(f"Found {len(retrieved_docs)} relevant log chunks:\n")
print(context)
print("\nGenerating answer...\n")

prompt = f"""
You are an expert DevOps engineer. 
I will provide you with some log lines. 
Answer the question based ONLY on the logs provided. 
If the answer is not in the logs, say "I don't know based on the logs."

Logs:
{context}

Question: {question}
"""

chat_response = ollama.chat(
    model='qwen2.5:3b',
    messages=[{'role': 'user', 'content': prompt}]
)

print("=== FINAL ANSWER ===")
print(chat_response['message']['content'])