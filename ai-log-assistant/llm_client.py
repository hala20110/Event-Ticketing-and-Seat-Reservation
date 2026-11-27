import os
import ollama
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

PROVIDER = os.getenv("PROVIDER", "ollama").lower()

ollama_host = os.getenv("OLLAMA_HOST", "http://127.0.0.1:11434")
ollama_client = ollama.Client(host=ollama_host)

if PROVIDER == "cloud":
    cloud_client = OpenAI(
        api_key=os.getenv("CLOUD_API_KEY"),
        base_url=os.getenv("CLOUD_BASE_URL")
    )

def get_answer(prompt: str, use_json: bool = False) -> str:
    if PROVIDER == "ollama":
        # Use the configured ollama_client
        chat_response = ollama_client.chat(
            model='qwen2.5:3b',
            messages=[{'role': 'user', 'content': prompt}],
            format='json' if use_json else ''
        )
        return chat_response['message']['content']
    
    elif PROVIDER == "cloud":
        response = cloud_client.chat.completions.create(
            model=os.getenv("CLOUD_MODEL"),
            messages=[{'role': 'user', 'content': prompt}],
            response_format={ "type": "json_object" } if use_json else { "type": "text" }
        )
        return response.choices[0].message.content

def get_embedding(text: str) -> list:
    # Use the configured ollama_client
    response = ollama_client.embed(model='nomic-embed-text', input=text)
    return response['embeddings'][0]