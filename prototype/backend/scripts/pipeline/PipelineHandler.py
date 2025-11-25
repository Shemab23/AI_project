from watchdog.events import FileSystemEventHandler
from .LearningAssistantPipeline import LearningAssistantPipeline # Local package import
from pathlib import Path
import time

from ..config.constants import METADATA_DIR,TEMP_PROCESSING_SUFFIX # Relative import to config

class PipelineHandler(FileSystemEventHandler):
    def __init__(self, pipeline_instance: LearningAssistantPipeline, default_course: str):
        self.pipeline = pipeline_instance
        self.default_course = default_course

    def on_created(self, event):
        if not event.is_directory:
            file_path = Path(event.src_path)
            # Skip metadata files, temp files, and files marked as processing
            if file_path.parent == METADATA_DIR or file_path.name.startswith("~") or file_path.name.endswith(TEMP_PROCESSING_SUFFIX):
                return

            document_title = file_path.name
            print(f"\n[WATCHDOG] Detected new file: {document_title}")
            # Give a bit of time for the file copy to complete (preventing read errors)
            time.sleep(1)

            # NOTE: This call is SYNCHRONOUS and will block the Watchdog thread until processing is done.
            self.pipeline.process_file(
                str(file_path),
                course_name=self.default_course,
                document_title=document_title
            )

    def on_moved(self, event):
        # Handles atomic drops
        self.on_created(event)
