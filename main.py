import os
import sys
from pathlib import Path
from dotenv import load_dotenv
from fastapi import FastAPI
from cadence.api.routes import router
from cadence.rag.ingest import ingest_docs

# Load environment variables
load_dotenv()

# Create FastAPI app
app = FastAPI(
    title="Cadence",
    description="AI-powered video editor that analyses audio beats and video content to suggest precise cut points",
    version="1.0.0"
)

# Include routes
app.include_router(router)


@app.on_event("startup")
async def startup_event():
    """
    On startup, check if ChromaDB is empty and ingest docs if needed.
    """
    try:
        chroma_db_path = os.getenv("CHROMA_DB_PATH", "./cadence_chroma_db")
        docs_path = os.getenv("DOCS_PATH", "./cadence/docs")
        
        # Check if ChromaDB directory exists and has content
        chroma_path = Path(chroma_db_path)
        
        # If ChromaDB doesn't exist or is empty, ingest docs
        if not chroma_path.exists() or not list(chroma_path.glob("*")):
            print("Initializing ChromaDB with documents...")
            doc_count = ingest_docs(docs_dir=docs_path, chroma_db_path=chroma_db_path)
            print(f"Ingested {doc_count} document chunks on startup")
        else:
            print("ChromaDB already initialized")
            
    except Exception as e:
        print(f"Error during startup: {e}")


if __name__ == "__main__":
    import uvicorn
    
    # Get host and port from environment or use defaults
    host = os.getenv("HOST", "127.0.0.1")
    port = int(os.getenv("PORT", "8000"))
    
    # Run the app
    uvicorn.run(
        "main:app",
        host=host,
        port=port,
        reload=True
    )
