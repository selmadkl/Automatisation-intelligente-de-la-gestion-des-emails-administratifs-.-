import chromadb
import os
from dotenv import load_dotenv

load_dotenv()

CHROMA_PATH = os.path.join(
    os.path.dirname(os.path.abspath(__file__)), '..',
    os.getenv("CHROMA_PATH", "database/chroma_db")
)

client = chromadb.PersistentClient(path=CHROMA_PATH)
client.delete_collection("emails_embeddings")
print("✅ Collection supprimée. Elle sera recrée avec dimension 768.")