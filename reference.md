# Ai project

conda env list
conda env remove --name __name__

## set up

// create teh environment

- conda create --name _name_ python=_3.10_  -y
- conda activate _name_
  // get all set
- conda install -y pytorch cpuonly -c pytorch
- pip install ollama langchain-community langchain-chroma pypdf python-docx python-pptx watchdog
- pip install ipykernel
- python -m ipykernel install --user --name=Learning-Assistant --display-name "RAG Pipeline ai project"
- pip install notebook

### testing models

> to see all models:
>
> curl -X POST http://localhost:11434/api/tags

> to test a model by its functonality:
>
> curl -X POST http://localhost:11434/api/generate -d '{
>
>>> "model": "tinyllama:1.1b",
>>> "prompt": "write a short poem about coding",
>>> "stream": false
>>> }'
>>>
>>



__backend continue:__

-
