from typing import List, Optional
from langchain_community.embeddings import HuggingFaceEmbeddings
from cadence.rag.ingest import get_chromadb_client


def retrieve_context(
    query: str,
    k: int = 5,
    chroma_db_path: str = "./cadence_chroma_db"
) -> List[str]:
    """
    Retrieve relevant context from ChromaDB for a query.
    
    Args:
        query: Query string (can be genre + mood combination)
        k: Number of top results to return
        chroma_db_path: Path to ChromaDB storage directory
        
    Returns:
        List of relevant document chunks
    """
    try:
        # Get ChromaDB client
        client = get_chromadb_client(chroma_db_path)
        
        # Get collection
        collection = client.get_collection(name="cadence_docs")
        
        # Initialize embeddings
        embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
        
        # Embed query
        query_embedding = embeddings.embed_query(query)
        
        # Query ChromaDB
        results = collection.query(
            query_embeddings=[query_embedding],
            n_results=k
        )
        
        # Extract documents from results
        documents = []
        if results and 'documents' in results and results['documents']:
            documents = results['documents'][0]  # First query results
        
        return documents
        
    except Exception as e:
        print(f"Error retrieving context: {e}")
        return []


def retrieve_context_with_metadata(
    query: str,
    k: int = 5,
    chroma_db_path: str = "./cadence_chroma_db"
) -> List[dict]:
    """
    Retrieve relevant context with metadata from ChromaDB.
    
    Args:
        query: Query string
        k: Number of top results to return
        chroma_db_path: Path to ChromaDB storage directory
        
    Returns:
        List of dictionaries with 'document' and 'metadata' keys
    """
    try:
        # Get ChromaDB client
        client = get_chromadb_client(chroma_db_path)
        
        # Get collection
        collection = client.get_collection(name="cadence_docs")
        
        # Initialize embeddings
        embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
        
        # Embed query
        query_embedding = embeddings.embed_query(query)
        
        # Query ChromaDB
        results = collection.query(
            query_embeddings=[query_embedding],
            n_results=k,
            include=['documents', 'metadatas', 'distances']
        )
        
        # Format results
        formatted_results = []
        if results and 'documents' in results and results['documents']:
            for i, doc in enumerate(results['documents'][0]):
                result_item = {
                    'document': doc,
                    'metadata': results['metadatas'][0][i] if 'metadatas' in results else {},
                    'distance': results['distances'][0][i] if 'distances' in results else 0.0
                }
                formatted_results.append(result_item)
        
        return formatted_results
        
    except Exception as e:
        print(f"Error retrieving context with metadata: {e}")
        return []
