import chromadb
import ollama
import os

print("1. Initializing ChromaDB...")
# Creates a folder called 'chroma_db' on your D drive to store the vectors
chroma_client = chromadb.PersistentClient(path="./chroma_db")
collection = chroma_client.get_or_create_collection(name="logs")

print("2. Reading log file...")
with open("ticketing.log", "r", encoding="utf-8") as f:
    lines = f.readlines()

print("3. Splitting logs into chunks...")
chunks = []
chunk_size = 10
overlap = 3

# Loop through the logs and create chunks
for i in range(0, len(lines), chunk_size - overlap):
    chunk = "".join(lines[i:i + chunk_size])
    if chunk.strip(): 
        chunks.append(chunk)

print(f"   -> Successfully split into {len(chunks)} chunks")

print("4. Embedding chunks and storing in ChromaDB (this may take a few seconds)...")
for i, chunk in enumerate(chunks):
    # Send the chunk to Ollama to get the vector (embedding)
    response = ollama.embed(model='nomic-embed-text', input=chunk)
    embedding = response['embeddings'][0]
    
    # Store the text, the vector, and a unique ID
    collection.add(
        documents=[chunk],
        embeddings=[embedding],
        ids=[f"chunk_{i}"]
    )

print("Done! The logs are now embedded and stored in the database.")