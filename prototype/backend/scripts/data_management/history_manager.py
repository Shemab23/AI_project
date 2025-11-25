import json
from pathlib import Path
from datetime import datetime
from typing import Dict, Any, List, Optional

# Note: STORAGE_DIR is assumed to be imported from config.constants
# **ASSUMED IMPORT: Replace with your actual path if different**
try:
    from ..config.constants import STORAGE_DIR
except ImportError:
    STORAGE_DIR = Path("Assistant_pipeline/local_storage") # Fallback for standalone script
    STORAGE_DIR.mkdir(parents=True, exist_ok=True)


# --- Constants for Metadata ---
METADATA_FILENAME = "history_index.json"
METADATA_PATH = STORAGE_DIR / METADATA_FILENAME

# A. UTILITY FUNCTIONS

def _get_current_session_name() -> str:
    """
    Generates a unique session name based on the current year and month.
    Example output: 'chat_history_2025_11'
    """
    now = datetime.now()
    return f"chat_history_{now.strftime('%Y_%m')}"


# B. INDEX MANAGEMENT (METADATA)

def db_metadata(name: str, time: datetime) -> None:
    """
    Updates the central history index (metadata file) with a new chat record.
    """
    new_entry = {
        "name": name,
        "time": time.strftime("%Y-%m-%d %H:%M:%S"),
        "filename": name + ".json",
    }

    # 1. Load existing metadata or start with an empty list
    history_index: List[Dict[str, Any]]
    if METADATA_PATH.exists():
        try:
            with open(METADATA_PATH, 'r', encoding='utf-8') as f:
                history_index = json.load(f)
        except (json.JSONDecodeError, FileNotFoundError):
            history_index = []
    else:
        history_index = []

    # 2. Check if the name already exists (to prevent duplicates if called multiple times)
    if not any(entry['name'] == name for entry in history_index):
        # 3. Append the new record
        history_index.append(new_entry)

        # 4. Write the complete list back to the file
        try:
            with open(METADATA_PATH, 'w', encoding='utf-8') as f:
                json.dump(history_index, f, indent=4)
            print(f"✅ Metadata index updated with: {name}")
        except Exception as e:
            print(f"❌ Error updating metadata index: {e}")

# --- NEW API Retrieval Functions ---

def get_all_chat_sessions_metadata() -> List[Dict[str, Any]]:
    """
    Retrieves the complete list of session metadata from the history index.
    """
    if METADATA_PATH.exists():
        try:
            with open(METADATA_PATH, 'r', encoding='utf-8') as f:
                return json.load(f)
        except (json.JSONDecodeError, FileNotFoundError):
            print("⚠️ Warning: History index file is corrupt or empty.")
            return []
    return []

def get_chat_transcript(session_name: str) -> Optional[List[Dict[str, Any]]]:
    """
    Retrieves the full chat transcript (messages) for a specific session name.
    """
    db_path = STORAGE_DIR / (session_name + ".json")
    if db_path.exists():
        try:
            with open(db_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except json.JSONDecodeError as e:
            print(f"❌ Error reading chat transcript {db_path}: {e}")
            return None
    return None

# --- END NEW API Retrieval Functions ---

# C. FILE CREATION & DELETION

def create_history_json(session_name: str) -> Path:
    """
    Creates a new JSON file for a specific chat history if one doesn't exist.
    Initializes the file with a SYSTEM message (ID 0).
    """
    db_path = STORAGE_DIR / (session_name + ".json")

    if not db_path.exists():
        # System message for initial entry
        initial_message = {
            "id": 0,
            "user_query": "SYSTEM: Session initialized.",
            "model_response": "SYSTEM: How can I help you today?",
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "chat_name": session_name,
        }

        history_list = [initial_message]

        try:
            with open(db_path, 'w', encoding='utf-8') as f:
                json.dump(history_list, f, indent=4)
            print(f"✅ History file created: {db_path}")

            # Register the new file in the central index
            db_metadata(session_name, datetime.now())

        except Exception as e:
            print(f"❌ Error creating history file {db_path}: {e}")

    return db_path

def clear_chat_history(chat_names_to_delete: List[str]) -> Dict[str, List[str]]:
    """
    Deletes specified individual chat history files and removes their records
    from the central history index (metadata file).
    """
    deleted_files: List[str] = []
    removed_metadata_records: List[str] = []

    # 1. Load existing metadata index
    history_index: List[Dict[str, Any]] = []
    if METADATA_PATH.exists():
        try:
            with open(METADATA_PATH, 'r', encoding='utf-8') as f:
                history_index = json.load(f)
        except (json.JSONDecodeError, FileNotFoundError):
            print("⚠️ Warning: History index file is missing or corrupt. Cannot clear metadata.")
            return {"deleted_files": [], "removed_metadata_records": []}

    # 2. Prepare the new index (only includes records NOT marked for deletion)
    new_history_index: List[Dict[str, Any]] = []

    for entry in history_index:
        chat_name = entry.get("name")

        if chat_name in chat_names_to_delete:
            # --- Deletion Logic for this entry ---
            file_to_delete = STORAGE_DIR / entry.get("filename", chat_name + ".json")

            # A. Delete the physical file
            if file_to_delete.exists():
                try:
                    file_to_delete.unlink()
                    deleted_files.append(file_to_delete.name)
                    removed_metadata_records.append(chat_name)
                    print(f"✅ Deleted history file: {file_to_delete.name}")
                except Exception as e:
                    print(f"❌ Error deleting file {file_to_delete.name}: {e}")
                    # If deletion fails, KEEP the record in the index
                    new_history_index.append(entry)
            else:
                # If file is missing but index entry exists, remove the index entry
                removed_metadata_records.append(chat_name)
                print(f"⚠️ History file {file_to_delete.name} not found, metadata record removed.")

        else:
            # B. Keep records that are NOT scheduled for deletion
            new_history_index.append(entry)

    # 3. Write the updated metadata index back to the file
    if removed_metadata_records or len(history_index) != len(new_history_index):
        try:
            with open(METADATA_PATH, 'w', encoding='utf-8') as f:
                json.dump(new_history_index, f, indent=4)
            print("✅ History index updated successfully.")
        except Exception as e:
            print(f"❌ Error writing updated metadata index: {e}")

    return {
        "deleted_files": deleted_files,
        "removed_metadata_records": removed_metadata_records
    }


# D. CORE MESSAGE APPENDER

def save_chat_message(user_query: str, model_response: str) -> None:
    """
    Records a user-model interaction into the current history file.
    Decides file based on the monthly time policy and appends the new message.
    """
    # 1. Determine the correct session name (monthly policy)
    session_name = _get_current_session_name()

    # 2. Get the Path object for the current session file, creating it if necessary
    # This calls create_history_json, which handles file creation and metadata indexing.
    db_path = create_history_json(session_name)

    # 3. Read the existing history file
    try:
        with open(db_path, 'r', encoding='utf-8') as f:
            history_list: List[Dict[str, Any]] = json.load(f)
    except Exception as e:
        print(f"❌ Error reading history file {db_path}. Resetting history. Error: {e}")
        history_list = []

    # 4. Determine the next ID
    # Get the ID of the last entry or start at 0 if the list is empty/corrupt
    # Note: Initial system message has ID 0, so first user message is 1.
    last_id = history_list[-1]['id'] if history_list else 0
    next_id = last_id + 1

    # 5. Create the new message entry
    new_message = {
        "id": next_id,
        "user_query": user_query,
        "model_response": model_response,
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "chat_name": session_name,
    }

    # 6. Append the new message to the list
    history_list.append(new_message)

    # 7. Write the complete list back to the file
    try:
        with open(db_path, 'w', encoding='utf-8') as f:
            json.dump(history_list, f, indent=4)
        print(f"✅ Message {next_id} saved to {db_path.name}")
    except Exception as e:
        print(f"❌ Error writing message to history file {db_path}: {e}")
