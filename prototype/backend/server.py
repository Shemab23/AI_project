# server.py (FINAL VERSION WITH HISTORY)

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
from pathlib import Path

# --- 1. MODULAR RAG PIPELINE & HISTORY IMPORTS ---
from scripts.startup.setup_and_start import setup_and_start
from scripts.pipeline.manual_processor import manual_upload_and_process
from scripts.rag_service.query_runner import run_retrieval_query
from scripts.data_management.metadata_reader import get_all_processed_metadata, get_document_status

# --- NEW: Import History Manager Functions ---
from scripts.data_management.history_manager import (
    save_chat_message,
    get_all_chat_sessions_metadata,
    get_chat_transcript,
    clear_chat_history
)

# Initialize the pipeline globally (runs once on application startup)
rag_pipeline = setup_and_start(default_course_name="launching")
# ---------------------------------------------

# --- 2. FASTAPI APP & SCHEMAS ---
app = FastAPI()

# Pydantic Schemas for API Requests
class ManualUploadRequest(BaseModel):
    source_file_path: str # Path to the file on the backend server's file system
    course_name: str = "General Studies"

class QueryRequest(BaseModel):
    query: str
    course_filter: Optional[str] = None # Optional course filter

class AdminQueryRequest(QueryRequest):
    instructions: List[str] # Admin-defined instructions (e.g., ["Be concise", "Use bullet points"])

# NEW Schema for History Deletion
class HistoryDeleteRequest(BaseModel):
    session_names: List[str] # List of chat session names (e.g., ['chat_history_2025_11'])


# --- 3. CORS MIDDLEWARE ---
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# --- 4. API ENDPOINTS ---

@app.get("/")
def read_root():
    return {"message": "Learning Assistant API is running!", "status": "Ready", "pipeline_course": rag_pipeline.default_course_name}


# API 2: Manual File Upload (Initiates synchronous processing)
@app.post("/api/upload_file")
def upload_file_and_process(request: ManualUploadRequest):
    """API to manually upload and process a file by its local path."""
    try:
        result = manual_upload_and_process(
            rag_pipeline,
            source_file_path=request.source_file_path,
            course_name=request.course_name
        )
        file_name = Path(request.source_file_path).name

        if result.get("status") == "Processing Failed":
             raise HTTPException(status_code=500, detail=f"File processing failed: {result.get('error')}")

        final_metadata = result.get("metadata")

        return {"status": "success", "message": f"File '{file_name}' processing complete and embedded.", "final_metadata": final_metadata}

    except FileNotFoundError as e:
         raise HTTPException(status_code=404, detail=f"File not found: {e}")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"An unexpected error occurred during upload: {e}")

# API 3: Retrieve Processed File Metadata (List view)
@app.get("/api/metadata")
def list_processed_metadata():
    """API to retrieve information about all successfully processed files."""
    return get_all_processed_metadata()


# API 4: Document Status Check (For Front-end polling)
@app.get("/api/status/{file_name}")
def get_status_for_document(file_name: str):
    """API for front-end to poll the processing status of a single document."""
    status_data = get_document_status(file_name)

    if status_data:
        # Document finished and metadata found
        return {"file_id": file_name, "status": status_data.get("status", "Processed"), "details": status_data}
    else:
        # Status indicates the file has not been processed yet
        return {"file_id": file_name, "status": "Not Processed Yet", "details": None}


# API 5: RAG Query (User/Default Instructions) - NOW SAVES HISTORY
@app.post("/api/query")
def handle_user_query(request: QueryRequest):
    """API to handle a user question with default AI instructions and saves chat history."""

    default_instructions = [
        "Your response should be detailed and educational.",
        "Ensure the answer is easy to read for a student.",
        "Do not invent any facts."
    ]

    course_filter_value = request.course_filter if request.course_filter else None

    response_text = run_retrieval_query(
        rag_pipeline,
        query=request.query,
        instructions=default_instructions,
        course_filter=course_filter_value
    )

    # --- HISTORY RECORDING ---
    save_chat_message(request.query, response_text)

    return {"query": request.query, "response": response_text}


# API 6: Admin Query (Custom Instructions) - NOW SAVES HISTORY
@app.post("/api/admin_query")
def handle_admin_query(request: AdminQueryRequest):
    """API to handle a question with custom admin instructions and saves chat history."""
    response_text = run_retrieval_query(
        rag_pipeline,
        query=request.query,
        instructions=request.instructions,
        course_filter=request.course_filter
    )

    # --- HISTORY RECORDING ---
    save_chat_message(request.query, response_text)

    return {"query": request.query, "instructions_used": request.instructions, "response": response_text}


# API 7: List Chat Sessions Metadata
@app.get("/api/history/list")
def list_chat_sessions():
    """API to retrieve metadata for all saved chat sessions."""
    return get_all_chat_sessions_metadata()

# API 8: Get Full Chat Transcript
@app.get("/api/history/{session_name}")
def get_session_transcript(session_name: str):
    """API to retrieve the full list of messages for a specific chat session."""
    transcript = get_chat_transcript(session_name)
    if transcript is None:
        raise HTTPException(status_code=404, detail=f"Chat session '{session_name}' not found.")
    return {"session_name": session_name, "transcript": transcript}

# API 9: Clear History (Delete Sessions)
@app.post("/api/history/clear")
def clear_history_sessions(request: HistoryDeleteRequest):
    """API to delete one or more specified chat sessions."""
    if not request.session_names:
        return {"status": "success", "message": "No sessions specified for deletion."}

    # The clear_chat_history function returns a report dictionary
    report = clear_chat_history(request.session_names)

    return {
        "status": "success",
        "message": f"Successfully deleted {len(report['deleted_files'])} history files.",
        "report": report
    }
