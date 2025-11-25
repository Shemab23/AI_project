# UPDATED IMPORT: Use relative import to pipeline package
from ..pipeline.LearningAssistantPipeline import LearningAssistantPipeline

from langchain_classic.chains.retrieval_qa.base import RetrievalQA
from langchain_core.prompts import PromptTemplate

def run_retrieval_query(pipeline_instance: LearningAssistantPipeline, query: str, instructions: list, course_filter: str = None):

    if not pipeline_instance.initialize_rag_components():
        return "Initialization failed."
    if not pipeline_instance.llm or not pipeline_instance.vector_store:
        return "Error: LLM or Vector Store not ready."

    # 1. Define the Custom Prompt Template
    INSTRUCTIONS_STRING = "\n- ".join(instructions)
    CUSTOM_PROMPT = f"""
    You are a helpful and knowledgeable Learning Assistant. Your task is to answer the user's question
    based ONLY on the provided context below. Do not use outside knowledge.

    --- INSTRUCTIONS ---
    Follow all these instructions strictly:
    - {INSTRUCTIONS_STRING}
    - You MUST cite every piece of information used in your answer.
    - Citations MUST be formatted as: [Source: <source_file> | Page: <page> | Course: <course>].

    --- CONTEXT ---
    {{context}}

    --- QUESTION ---
    {{question}}

    FINAL ANSWER:
    """
    RAG_PROMPT = PromptTemplate(template=CUSTOM_PROMPT, input_variables=["context", "question"])


    # 2. Setup the Retrieval Chain with Filter
    metadata_filter = {}
    if course_filter:
        # ChromaDB expects the filter key/value pairs in the search_kwargs filter
        metadata_filter["course"] = course_filter
        print(f"[RETRIEVER] Applying course filter: {course_filter}")

    retriever = pipeline_instance.vector_store.as_retriever(
        search_kwargs={
            "k": 3,
            "filter": metadata_filter
        }
    )

    qa_chain = RetrievalQA.from_chain_type(
        llm=pipeline_instance.llm,
        chain_type="stuff",
        retriever=retriever,
        chain_type_kwargs={"prompt": RAG_PROMPT},
        return_source_documents=True
    )
    # 3. Run the Query
    print(f"\n--- Running RAG Query ---")
    try:
        result = qa_chain.invoke({"query": query})

        print("\n[--- LLM RESPONSE ---]")
        print(result['result'].strip())
        print("[--- END LLM RESPONSE ---]\n")
        return result['result'].strip()

    except Exception as e:
        print(f"Error during RAG query execution: {e}")
        return "Error executing RAG query."
