
from pinecone import Pinecone, ServerlessSpec
from sentence_transformers import SentenceTransformer
from app.core.config import settings
from app.core.logger import log_pinecone


def init_pinecone_client():
    # Initialize Pinecone client
    pinecone_client = Pinecone(api_key=settings.pinecone_api_key)
    return pinecone_client

def init_embeddings():
    model = SentenceTransformer('all-MiniLM-L6-v2')
    return model

def create_or_get_index(pc_client, index_name):
    try:
       if index_name not in pc_client.list_indexes().names():
         pc_client.create_index(
             name=index_name, 
             dimension=384,  # Dimension of 'all-MiniLM-L6-v2' model
             metric='cosine',
             spec=ServerlessSpec(
                 cloud='aws',
                 region='us-east-1'
             )
         )
       return pc_client.Index(index_name)
    except Exception as e:
        print(f"Error creating/getting Pinecone index: {e}")
        raise

pc_client = init_pinecone_client()
embeddings_model = init_embeddings()
pinecone_index = create_or_get_index(pc_client, settings.pinecone_index_name)

def embed_text(text: str) -> list[float]:
    try:
        embedded_data = embeddings_model.encode(text).tolist()
        return embedded_data
    except Exception as e:
        print(f"Error embedding text: {e}")
        raise

def store_documents(doc_id: str, content: str, metadata: dict) -> None:
    try:
       log_pinecone(f"Storing document: {doc_id} | Content length: {len(content)} chars")
       embed_content = embed_text(content)
       # Add content to metadata so we can retrieve it later
       metadata_with_content = {**metadata, "content": content}
       pinecone_index.upsert(
           vectors=[
               {
                    "id": doc_id,
                    "values": embed_content,
                    "metadata": metadata_with_content
               }
           ]
       )
       log_pinecone(f"Document stored successfully: {doc_id}")
    except Exception as e:
        log_pinecone(f"Error storing document {doc_id}: {e}")
        print(f"Error storing document: {e}")
        raise


def search_documents(query: str, top_k: int = 5) -> list[dict]:
    try:
        log_pinecone(f"Searching for: '{query[:60]}...' | Top K: {top_k}")
        embed_query = embed_text(query)
        search_results = pinecone_index.query(
            vector=embed_query,
            top_k=top_k,
            include_metadata=True
        )

        formatted_results = [
            {
                "id": match["id"],
                "score": match["score"],
                "metadata": match.get("metadata", {}),
            }
            for match in search_results.matches
        ]

        log_pinecone(f"Found {len(formatted_results)} results | Best score: {formatted_results[0]['score']:.4f}" if formatted_results else "No results found")
        return formatted_results
    except Exception as e:
        log_pinecone(f"Error searching documents: {e}")
        print(f"Error searching documents: {e}")
        raise