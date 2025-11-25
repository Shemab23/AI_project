from pathlib import Path

# file structure
ROOT_DIR = Path("Assistant_pipeline")
TRACKING_FOLDER = ROOT_DIR / "upload"
METADATA_SUBDIR = "processed_metadata"
METADATA_DIR = TRACKING_FOLDER / METADATA_SUBDIR
CHROMA_DB_PATH = ROOT_DIR / "chroma_db"
PROCESSED_DIR = ROOT_DIR / "processed_files"
STORAGE_DIR = ROOT_DIR / "local_storage"

# LLM credentials
EMBEDDING_MODEL = "tinyllama:1.1b"
GENERATION_MODEL = "llama3.2:latest"
COLLECTION_NAME = "learning_assistant_docs"
OLLAMA_BASE_URL = "http://localhost:11434"

TEMP_PROCESSING_SUFFIX = ".tmp_processing"
