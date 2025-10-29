# src/backend/embedding.py
import logging
from langchain_huggingface import HuggingFaceEmbeddings

logger = logging.getLogger(__name__)

def get_embeddings():
    """
    Returns a shared HuggingFaceEmbeddings instance.
    Uses 'all-MiniLM-L6-v2' — lightweight, fast, and accurate for RAG.
    """
    try:
        embeddings = HuggingFaceEmbeddings(
            model_name="sentence-transformers/all-MiniLM-L6-v2",
            model_kwargs={"device": "cpu"},  # Use "cuda" if GPU available
            encode_kwargs={"normalize_embeddings": True}
        )
        logger.info("✅ HuggingFace embeddings loaded.")
        return embeddings
    except Exception as e:
        logger.error(f"Failed to load embeddings: {e}")
        raise