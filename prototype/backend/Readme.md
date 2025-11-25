After entering the terminal:

shift+ctrl+p  ;   then  "Python:select interpreter" ;  then chose the conda environment

- scripts/config/constants.py
- scripts/startup/create_folders.py
- scripts/pipeline/LearningAssistantPipeline.py
- scripts/pipeline/manual_processor.py
- scripts/pipeline/PipelineHandler.py
- scripts/rag_service/query_runner.py
- scripts/startup/setup_and_start.py
- scripts/data_management/metadata_reader.py

out side of scripts package // we import using script.`<something>`

__API :__ http://127.0.0.1:8001/   runed on uvicorn
 server:app --reload --port 8001

| service | Api                   | call example                                                                                                                                                                                                    | responce                                                                                                                                                                                                                                                                                                                                                                                   |
| ------- | --------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| get     | /                     | none                                                                                                                                                                                                            | {"message": "Learning Assistant API is running!", "status": "Ready", "pipeline_course": rag_pipeline.default_course_name}                                                                                                                                                                                                                                                                  |
| post    | /api/upload_file      | "source_file_path": "C:/Users/Shema/Desktop/devops.pdf",<br />"course_name": "Advanced developer"                                                                                                               | {"status":"success","message":"File 'devops.pdf' processing complete and embedded.","final_metadata":{"file_id":"devops.pdf","processing_time":"2025-11-22T20:00:06.767469","status":"Processed and Embedded","chunk_count":10,"total_pages":9,"course":"Advanced developer","title":"devops.pdf"}}                                                                                        |
| get     | /api/metadata         |                                                                                                                                                                                                                 |                                                                                                                                                                                                                                                                                                                                                                                            |
| get     | api/status/devops.pdf | none                                                                                                                                                                                                            | {"file_id":"devops.pdf","status":"Processed and Embedded","details":{"file_id":"devops.pdf","processing_time":"2025-11-22T20:00:06.767469","status":"Processed and Embedded","chunk_count":10,"total_pages":9,"course":"Advanced developer","title":"devops.pdf"}}                                                                                                                         |
| post    | /api/query            | "query": "what is CI/CD Pipelines?",<br />"course_filter": "Advanced developer"                                                                                                                                 | {"query":"what is CI/CD Pipelines?","response":"**Understanding Continuous Integration & Continuous Delivery (CI/CD) Pipelines**\n\nAs explained in the context provided, Continuous Integration & Continuous Delivery (CI/CD) pipelines are a crucial aspect of DevOps practices. According to [Source: Course: \"Introduction to DevOps\"                                          |
| post    | /api/admin_query      | "query": "what are Core Principles of DevOps ?",<br />"instructions": ["list answers in bullet points","show sense of humour","be brief","admit if you don't know"],<br />"course_filter": "Advanced developer" | {"query":"what are Core Principles of DevOps ?","instructions_used":["list answers in bullet points","show sense of humour","be brief","admit if you don't know"],"response":"You want to know the Core Principles of DevOps? Well, I've got them right here!\n\n•**Automate everything**: As quoted by Mark Schwartz in \"Keeping Up with DevOps\" (Source: Keeping Up with DevOps |

post : http://127.0.0.1:8001/api/upload_file

{

    "source_file_path":"C:/Users/Shema/Desktop/devops.pdf",

    "course_name":"Advanced development"

}

get : http://127.0.0.1:8001/api/metadata


get: http://127.0.0.1:8001/api/status/devops.pdf

post : http://127.0.0.1:8001/api/query

=>

{

    "query": "what is devops?",

    "course_filter": "Advanced development"

}

post : http://127.0.0.1:8001/api/admin_query

{

    "query": "what is devops?",

    "instructions": ["straight to point","advise based on market demand if i may consider this","brief","you can be informal a bit"],

    "course_filter": "Advanced development"

}

get : http://127.0.0.1:8001/api/history/list

get : http://127.0.0.1:8001/api/history/chat_history_2025_11
