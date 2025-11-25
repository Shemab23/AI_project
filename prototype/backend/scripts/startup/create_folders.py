from pathlib import Path
from ..config.constants import TRACKING_FOLDER, METADATA_DIR, CHROMA_DB_PATH, PROCESSED_DIR,STORAGE_DIR

def create_initial_directories():
    """Ensure all required directories for the pipeline exist."""
    # Ensure directories exist
    TRACKING_FOLDER.mkdir(parents=True, exist_ok=True)
    METADATA_DIR.mkdir(parents=True, exist_ok=True)
    CHROMA_DB_PATH.mkdir(parents=True, exist_ok=True)
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    STORAGE_DIR.mkdir(parents=True,exist_ok=True)

    print(f"Tracking folder created at: {TRACKING_FOLDER}")
    print(f"Metadata folder created at: {METADATA_DIR}")
    print(f"ChromaDB persistence path set to: {CHROMA_DB_PATH}")
    print(f"Processed files archive path set to: {PROCESSED_DIR}")
    print(f"Local Storage folder path set to: {PROCESSED_DIR}")

if __name__ == '__main__':
    create_initial_directories()
