# AI_Interview_Coach
AI_Interview_Coach


# CMDS: 

```
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

# GITIGNORE: 
```
echo ".env" >> .gitignore
git status   # .env should not appear
echo ".venv/" >> .gitignore
git rm -r --cached app/__pycache__/
```

# PYTHON VERSION DOWNLOAD
```
deactivate                  # leaves .venv
rm -rf .venv                # deletes only the virtual environment
conda create -n coach python=3.12
conda activate coach
python --version            # should show 3.12
python -m pip install -r requirements.txt
```
# RUN CMDs"

#### Terminal 1: backend
`uvicorn app.main:app --reload`

#### Terminal 2: UI
`streamlit run streamlit_app.py`


# OLLAMA RUN CMDs:
```
ollama --version            # check it's installed
ollama list                 # models you already have
ollama pull llama3.2:3b     # download a small model (about 2 GB)
ollama list                   # models you already have
ollama run mistral:latest     # chat to test it; type /bye to exit
ollama ps                     # what's loaded right now
ollama stop mistral:latest    # free up memory

OLLAMA_CONTEXT_LENGTH=8192 ollama serve
```
OLLAMA_MODEL=mistral:latest

### Test ollama model: 
`ollama run mistral:latest "Ask me one Python interview question." --verbose` 



Do you need a separate terminal? Only if Ollama isn't already running. run.py doesn't start it. Check with:
curl http://localhost:11434

If the connection fails, use two terminals:

# Terminal 1: leave this running
OLLAMA_CONTEXT_LENGTH=8192 ollama serve

# Terminal 2: from your project folder
conda activate coach
python run.py