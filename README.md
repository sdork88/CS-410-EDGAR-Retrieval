# CS-410-EDGAR-Retrieval
This is a repository for the CS 410 final project at UIUC

Here is the project structure:
- `src/` - contains the source code for the project
- `data/` - corpus, index and outputs (not in git)
- tickers and years are set at the top of `src/ingestion/ingest.py`

## Setup

Needs Python 3.10 to 3.12 and Java 21 (`brew install openjdk@21` on a Mac).

```
python3.12 -m venv .venv
source .venv/bin/activate
export JAVA_HOME=$(brew --prefix openjdk@21)
pip install -r requirements.txt
sudo apt-get update
sudo apt-get install python3-tk
mkdir -p data/corpus data/index data/output
cp .env.example .env
```

Then put your name and email in `SEC_USER_AGENT` in `.env` (the SEC requires it).

Next time, just run `source .venv/bin/activate`.

To test the UI run 
```
python -m main
```