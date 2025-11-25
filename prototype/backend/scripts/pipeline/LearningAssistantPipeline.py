from langchain_chroma import Chroma
from langchain_ollama import OllamaEmbeddings
from langchain_ollama.llms import OllamaLLM
from langchain_text_splitters import RecursiveCharacterTextSplitter
import re
import shutil
import json
from pathlib import Path
from datetime import datetime

# UPDATED IMPORT: Use relative import to config
from ..config.constants import CHROMA_DB_PATH, COLLECTION_NAME, EMBEDDING_MODEL, OLLAMA_BASE_URL,GENERATION_MODEL,TEMP_PROCESSING_SUFFIX,METADATA_DIR,PROCESSED_DIR

# --- *** CHANGED IMPORT HERE *** ---
# Replacing multiple specific loaders with the robust, unified UnstructuredFileLoader
from langchain_community.document_loaders import UnstructuredFileLoader
# from langchain_community.document_loaders import PyPDFLoader, Docx2txtLoader, UnstructuredPowerPointLoader # REMOVED

class LearningAssistantPipeline:
    def __init__(self,default_course_name="General studies"):
        self.ollama_embeddings = None
        self.vector_store = None
        self.llm = None
        self.observer = None
        self.default_course_name = default_course_name

    def initialize_rag_components(self):
        if all([self.ollama_embeddings,self.vector_store,self.llm]):
            print("RAG components already initialized.")
            return True

        try:
            # 1. Ollama Embeddings
            # NOTE: Highly recommend setting EMBEDDING_MODEL to "nomic-embed-text" or similar if not done already.
            self.ollama_embeddings = OllamaEmbeddings(
                model=EMBEDDING_MODEL, base_url=OLLAMA_BASE_URL
            )

            # 2. Chroma Vector Store (Persistence is handled by persist_directory)
            self.vector_store = Chroma(
                collection_name=COLLECTION_NAME,
                embedding_function=self.ollama_embeddings,
                persist_directory=str(CHROMA_DB_PATH)
            )

            # 3. Ollama LLM
            self.llm = OllamaLLM(model=GENERATION_MODEL, base_url=OLLAMA_BASE_URL)
            print(f"Chroma DB and LLM initialized. Collection: {COLLECTION_NAME}")
            return True

        except Exception as e:
            print(f"Error initializing Ollama/Chroma DB. Details: {e}")
            print("ACTION REQUIRED: Ensure Ollama is running and models are pulled.")
            return False

    # --- *** CHANGED METHOD HERE *** ---
    def _get_loader(self, file_path):
        """
        Uses the robust UnstructuredFileLoader for all supported file types,
        relying on it to determine the correct parser based on extension.
        """

        # 1. Get the path string, which is the path *with* the .tmp_processing suffix
        physical_file_path_str = str(file_path)

        # 2. Get the logical name/extension by stripping the suffix for the *check*
        logical_name = physical_file_path_str.replace(TEMP_PROCESSING_SUFFIX, "")

        # 3. Use the logical name for the extension check
        # UnstructuredFileLoader relies on the extension to pick the right parser.
        # Check against common extensions we support
        supported_extensions = [".pdf", ".doc", ".docx", ".ppt", ".pptx", ".xlsx", ".csv", ".txt", ".html"]
        if any(logical_name.lower().endswith(ext) for ext in supported_extensions):
            # The UnstructuredFileLoader handles PDF, DOCX, PPTX, etc., internally.
            # We pass the physical file path (with the suffix) for the loader to open.
            return UnstructuredFileLoader(physical_file_path_str)

        return None
    # ------------------------------------

    def _clean_and_tokenize(self, text, page_number, file_name, course_name):
        """Simulates tokenization and lemmatization for traceability."""
        tokens = re.findall(r'\b\w+\b', text.lower())
        # Placeholder for more complex NLP steps
        lemmas = [token[:-1] if token.endswith('s') and len(token) > 2 else token for token in tokens]

        processing_data = {
            "page": page_number,
            "raw_length": len(text),
            "token_count": len(tokens),
            "source": file_name,
            "course": course_name
        }
        return processing_data, text

    def process_file(self, file_path, course_name, document_title):
        """Core function to execute Phases 1 & 2: Load, Deep Clean, Chunk, Embed, and Store."""
        # ... (Remaining code is identical) ...
        if not self.initialize_rag_components(): return
        if not self.vector_store: return print("Error: RAG components not ready.")

        file_path_obj = Path(file_path)
        # Handle the temporary suffix if present (from manual upload)
        original_file_name = file_path_obj.name.replace(TEMP_PROCESSING_SUFFIX, "")
        file_id = original_file_name

        print(f"\n--- Starting processing for: {original_file_name} (Course: {course_name}) ---")

        loader = self._get_loader(file_path)
        if not loader:
            print(f"Error: Unsupported file type for {file_id}. Skipping.")
            return

        try:
            # Phase 1: Load and Prepare Documents
            raw_documents = loader.load()

            for i, doc in enumerate(raw_documents):
                # NOTE: When using UnstructuredFileLoader, 'page' for PDF is in metadata,
                # but might be absent or generic for DOCX/PPTX, which is fine.
                page_number = doc.metadata.get('page', i)
                history, cleaned_text = self._clean_and_tokenize(
                    doc.page_content, page_number, original_file_name, course_name
                )
                doc.page_content = cleaned_text
                doc.metadata.update({
                    "source_file": original_file_name,
                    "course": course_name,
                    "title": document_title,
                    "page": page_number
                })

            text_splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=150)
            chunks = text_splitter.split_documents(raw_documents)
            print(f"Document split into {len(chunks)} chunks.")

            # Phase 2: Embedding & Storage
            self.vector_store.add_documents(chunks)
            print(f"Successfully embedded {len(chunks)} chunks and persisted to ChromaDB.")

            # Move file to PROCESSED_DIR
            processed_file_path = PROCESSED_DIR / original_file_name
            shutil.move(str(file_path_obj), str(processed_file_path))
            print(f"File '{file_id}' moved to processed folder after completion.")

            # 5. Save Structured Metadata
            metadata_filename = Path(original_file_name).stem + ".json"
            metadata_path = METADATA_DIR / metadata_filename

            # Count the total number of pages in the document
            total_pages = 0
            if raw_documents:
                page_numbers = [doc.metadata.get('page', 0) for doc in raw_documents]
                if page_numbers:
                    # Logic is kept consistent with your original intent
                    total_pages = max(page_numbers) + 1

            final_metadata = {
                "file_id": original_file_name,
                "processing_time": datetime.now().isoformat(),
                "status": "Processed and Embedded",
                "chunk_count": len(chunks),
                "total_pages": total_pages,
                "course": course_name,
                "title": document_title,
            }

            with open(metadata_path, 'w', encoding='utf-8') as f:
                json.dump(final_metadata, f, indent=4)
            print(f"Traceability Metadata saved to: {metadata_path}")
            print("--- Processing pipeline complete. ---")
            return final_metadata

        except Exception as e:
            print(f"Error during processing of {file_id}: {e}")
            if file_path_obj.exists():
                print(f"Error: File '{file_id}' remains in tracking folder due to error.'{e}'")
            return {"status": f"Processing Failed", "error": str(e)}
