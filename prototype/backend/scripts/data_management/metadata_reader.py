from pathlib import Path
import json
from typing import List, Dict, Optional, Any

# Import the metadata directory path
from ..config.constants import METADATA_DIR

def get_all_processed_metadata() -> List[Dict]:
    """Retrieves all processed file metadata from the storage directory."""
    metadata_list = []
    # Iterate over all JSON files in the metadata directory
    for metadata_path in METADATA_DIR.glob("*.json"):
        try:
            with open(metadata_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
                metadata_list.append(data) # normally metadat are 2, but it will iterate over all an provide a list of them// i was confused of where that data was coming from.
        except Exception as e:
            # Log the error, but continue processing other files
            print(f"Error reading metadata file {metadata_path.name}: {e}")

    return metadata_list

def get_document_status(document_file_name: str) -> Optional[Dict[str, Any]]:
    """
    Retrieves status and full metadata for a single document by its original file name.
    Returns None if the file has not been successfully processed.
    """
    # Strip extension and append .json
    stem = Path(document_file_name).stem
    metadata_filename = stem + ".json"
    metadata_path = METADATA_DIR / metadata_filename

    if metadata_path.exists():
        try:
            with open(metadata_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            print(f"Error reading metadata file {metadata_path.name}: {e}")
            return {"status": "Error", "message": "Metadata file corrupted or unreadable."}

    return None # Not processed yet, or file name is incorrect
