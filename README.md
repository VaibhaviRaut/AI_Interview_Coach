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