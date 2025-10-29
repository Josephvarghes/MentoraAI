# src/backend/ingest.py
import os
import logging
from pathlib import Path
from langchain_community.document_loaders import DirectoryLoader, PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import Chroma 
from embeddings import get_embeddings 

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def ingest(data_dir: str = r"C:\Users\user\OneDrive\Desktop\AI_tutor\data", persist_dir: str = "chroma_db"):
    data_path = Path(data_dir).resolve()
    persist_path = Path(persist_dir).resolve()

    if not data_path.exists():
        raise ValueError(f"Data directory not found: {data_path}")

    logger.info(f"Loading documents from {data_path}...")
    try:
        loader = DirectoryLoader(
            str(data_path),
            glob="**/*.pdf",
            loader_cls=PyPDFLoader,
            show_progress=True,
            use_multithreading=True
        )
        docs = loader.load()
        logger.info(f"Loaded {len(docs)} documents.")
    except Exception as e:
        logger.error(f"Failed to load documents: {e}")
        raise

    if not docs:
        raise ValueError("No documents found in data directory. Add PDFs to ./data/")

    # Split documents
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=800,
        chunk_overlap=150,
        length_function=len,
        separators=["\n\n", "\n", " ", ""]
    )
    chunks = splitter.split_documents(docs)
    logger.info(f"Split into {len(chunks)} chunks.")

    # Use local embeddings (no API key needed)
    try:
        embeddings = get_embeddings()
        logger.info("Initialized HuggingFace embeddings.")
    except Exception as e:
        logger.error(f"Failed to initialize embeddings: {e}")
        raise

    # Create and persist vector store
    try:
        vectordb = Chroma.from_documents(
            documents=chunks,
            embedding=embeddings,
            persist_directory=str(persist_path)
        )
        vectordb.persist()
        logger.info(f"✅ Ingestion complete. DB saved to {persist_path}")
    except Exception as e:
        logger.error(f"Failed to create vector store: {e}")
        raise

if __name__ == "__main__":
    try:
        ingest()
    except Exception as e:
        logger.critical(f"Ingestion failed: {e}")
        exit(1)