# UPDATED IMPORTS: All imports now point to their new locations
from ..pipeline.LearningAssistantPipeline import LearningAssistantPipeline
from ..config.constants import TRACKING_FOLDER, TEMP_PROCESSING_SUFFIX
from ..pipeline.PipelineHandler import PipelineHandler
from .create_folders import create_initial_directories # Local package import for folder creation
from watchdog.observers import Observer
from threading import Thread
from pathlib import Path

def setup_and_start(default_course_name: str = "General Studies") -> LearningAssistantPipeline:

    # 0. Ensure folders exist before starting anything
    create_initial_directories()

    pipeline = LearningAssistantPipeline(default_course_name)

    # 1. Initial Check & Initialization
    if not pipeline.initialize_rag_components():
        print("Pipeline setup failed due to RAG component initialization error.")
        return pipeline # Return partially initialized pipeline

    # 2. Process existing files before starting the continuous watch
    # Look for files that are not dot-files (like .DS_Store)
    existing_files = [f for f in TRACKING_FOLDER.iterdir() if f.is_file() and not f.name.startswith(".")]

    # Filter out files that already have the metadata file (i.e., successfully processed)
    files_to_process = []
    for file_path in existing_files:
        if not file_path.name.endswith(TEMP_PROCESSING_SUFFIX) and not (Path(TRACKING_FOLDER) / 'processed_metadata' / (file_path.stem + '.json')).exists():
            files_to_process.append(file_path)

    if files_to_process:
        print(f"\n[STARTUP] Found {len(files_to_process)} unprocessed files to process on startup.")
        for file_path in files_to_process:
            print(f"[STARTUP] Processing existing file: {file_path.name}")
            pipeline.process_file(
                str(file_path),
                course_name=default_course_name,
                document_title=file_path.name
            )
    else:
        print("\n[STARTUP] No existing files found in tracking folder.")

    # 3. Start the Watchdog in a background thread
    event_handler = PipelineHandler(pipeline, default_course=default_course_name)
    pipeline.observer = Observer()
    # Watch the main tracking folder, NOT the metadata subdirectory
    pipeline.observer.schedule(event_handler, str(TRACKING_FOLDER), recursive=False)

    watch_thread = Thread(target=pipeline.observer.start, name="WatchdogThread")
    watch_thread.daemon = True
    watch_thread.start()

    print(f"\n--- Monitoring service started on thread: {watch_thread.name} ---")
    print(f"Pipeline instance ready for queries and manual uploads.")
    return pipeline
