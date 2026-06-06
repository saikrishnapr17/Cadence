import os
from pathlib import Path
from typing import Optional
import chromadb
from chromadb.config import Settings
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_community.embeddings import HuggingFaceEmbeddings


def ingest_docs(docs_dir: str = "./cadence/docs", chroma_db_path: str = "./cadence_chroma_db") -> int:
    """
    Ingest documents from directory into ChromaDB.
    
    Args:
        docs_dir: Directory containing .md and .txt files
        chroma_db_path: Path to ChromaDB storage directory
        
    Returns:
        Number of documents ingested
    """
    try:
        # Create docs directory if it doesn't exist
        docs_path = Path(docs_dir)
        if not docs_path.exists():
            print(f"Documents directory does not exist: {docs_dir}")
            return 0
        
        # Initialize ChromaDB client with persistent storage
        settings = Settings(
            chroma_db_impl="duckdb+parquet",
            persist_directory=chroma_db_path,
            anonymized_telemetry=False
        )
        client = chromadb.Client(settings)
        
        # Get or create collection
        collection_name = "cadence_docs"
        
        # Delete existing collection if it exists
        try:
            client.delete_collection(name=collection_name)
        except:
            pass
        
        collection = client.get_or_create_collection(
            name=collection_name,
            metadata={"hnsw:space": "cosine"}
        )
        
        # Initialize embeddings
        embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
        
        # Initialize text splitter
        splitter = RecursiveCharacterTextSplitter(
            chunk_size=500,
            chunk_overlap=50
        )
        
        # Load and process documents
        doc_count = 0
        files_processed = 0
        
        for file_path in docs_path.glob("**/*"):
            if file_path.is_file() and file_path.suffix in [".md", ".txt"]:
                try:
                    # Read file
                    with open(file_path, 'r', encoding='utf-8') as f:
                        content = f.read()
                    
                    # Skip empty files
                    if not content.strip():
                        continue
                    
                    # Split into chunks
                    chunks = splitter.split_text(content)
                    
                    # Embed and store chunks
                    for i, chunk in enumerate(chunks):
                        chunk_id = f"{file_path.stem}_{i}"
                        chunk_embedding = embeddings.embed_query(chunk)
                        
                        collection.add(
                            ids=[chunk_id],
                            embeddings=[chunk_embedding],
                            documents=[chunk],
                            metadatas=[{
                                "source": file_path.name,
                                "chunk_index": i,
                                "total_chunks": len(chunks)
                            }]
                        )
                        doc_count += 1
                    
                    files_processed += 1
                    print(f"Ingested {file_path.name}: {len(chunks)} chunks")
                    
                except Exception as e:
                    print(f"Error processing {file_path}: {e}")
                    continue
        
        # Persist to disk
        client.persist()
        
        print(f"Ingestion complete: {files_processed} files, {doc_count} chunks")
        return doc_count
        
    except Exception as e:
        print(f"Error during ingestion: {e}")
        return 0


def get_chromadb_client(chroma_db_path: str = "./cadence_chroma_db"):
    """
    Get ChromaDB client for an existing database.
    
    Args:
        chroma_db_path: Path to ChromaDB storage directory
        
    Returns:
        ChromaDB client instance
    """
    settings = Settings(
        chroma_db_impl="duckdb+parquet",
        persist_directory=chroma_db_path,
        anonymized_telemetry=False
    )
    return chromadb.Client(settings)
