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

## Processing pipeline

`python -m main` runs `setup()` (from `setup.py`) first, which builds whatever is missing, in this order:

```
python -m src.ingestion.ingest        # data/corpus/*.jsonl
python -m src.retrieval.build_index   # data/index/bm25
python -m src.processing.embed        # data/output/embeddings.npy
python -m src.postprocessing.cluster  # data/output/topics.json
```

Each can also be run by hand, or run `python setup.py` to build everything without opening the UI. Delete an output to rebuild it.

Plotting: fill in `plot_topics(records, dims)` at the bottom of `src/postprocessing/cluster.py` (`dims` is 2 or 3). Get the data with `load_records()`; the fields of each record (topic, year, company, 2D/3D coordinates, hover text, ...) are listed in the comment above `run()`.

To test the UI run 
```
python -m main
```