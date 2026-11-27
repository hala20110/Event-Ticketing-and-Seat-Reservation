import chromadb
import ollama
import json

chroma_client = chromadb.PersistentClient(path="./chroma_db")
collection = chroma_client.get_collection(name="logs")

question = "What went wrong with the consumer?"
response = ollama.embed(model='nomic-embed-text', input=question)
results = collection.query(query_embeddings=[response['embeddings'][0]], n_results=2)
context = "\n---\n".join(results['documents'][0])

# Here is our new prompt designed for JSON output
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

# We set format='json' to force Ollama to output valid JSON
chat_response = ollama.chat(
    model='qwen2.5:3b',
    messages=[{'role': 'user', 'content': prompt}],
    format='json' # <--- THIS IS THE MAGIC LINE
)

print("=== RAW OUTPUT ===")
print(chat_response['message']['content'])

# Convert the string into a Python dictionary
data = json.loads(chat_response['message']['content'])
print("\n=== PARSED JSON ===")
print(f"Error Type: {data['error_type']}")
print(f"Suggested Fix: {data['suggested_fix']}")