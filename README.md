# CS-410-EDGAR-Retrieval
This is a repository for the CS 410 final project at UIUC

The project structure is the following:
- `src/` - contains the source code for the project
- `data/` - corpus, index and outputs (not in git)
- tickers and years are set at the top of `src/ingestion/ingest.py`

## Implementation

### Ingestion
The ingestion pipeline downloads the raw 10-K fillings from the SEC EDGAR database. It uses the `edgartools` library to query EDGAR by ticker symbol. For each company and filing year, it retrieves the matching filings and extracts the plain text. The SEC requires every client to identify itself, so the user agent is read from an environment variable in a `.env` file with `python-dotenv`. 

The corpus is built by a script that loops over four industries (energy, healthcare, wellness and retail), five companies per industry, and the filing years 2023 to 2025. For each ticket and year, the 10-K text is downloaded with the ingestion module, normalized by a cleaning step and split into chunks by a chunking step. Each chunk is stored as one JSON object with an identifier, its text, the company, industry and year.

### Processing 

The processing module turns each downloaded filing into text that is ready for retrieval.

Cleaning uses only the `re` library, which is standard in python. It drops table-like lines which are lines where more than half of the non-space characters are not letters. It also drops lines that fully match boilerplate patters or page numbers.

Fixed-sized chunking is made using python only, by splitting the text into chunks of 1,000 characters with a 10% overlap, so that sentences cut at a chunk boundary still appear whole in the neighboring chunk.

Each chunk is then converted into a 384-dimensional vector with the `sentence-transformers` library and the pre-trained `all-MiniLM-L6-v2 model`. The vectors are normalized to unit length, so the dot product between two vectors measures their semantic similarity. The embeddings of the corpus are saved as a single numpy array, with one row per chunk in the same order as corpus files.

### Retrieval

The retrieval module supports three search modes over the chunked corpus. For keyword search, a BM25 index is build from the corpus with `pyserini` (Lucene), and queries are scored tieh BM25 using a configurable k1 and b parameters. 

For semantic search, the query is embedded with the same `sentence-transformers` model used for the chunks. Because the vectors are normalized, a matrix product with the stored embeddings gives the cosine similarity of the query to every chunk, and the top-k chunks are returned. 

Hybrid search runs both methods and merges their rankings with the reciprocal rank fusion, in which each chunk scores the sum of 1/(60 + rank) over the two lists. This rewards chunks that rank well in both lists without having to put BM25 scores and cosine similarities on the same scale. 
All three methods return the same structure, a list of chunks with their metadata (company, industry, year) and a relevance score.

### User interface

The user interface is a local desktop application built with `tkinter` and styled with `customtkinter`. The main window has two tabs, Search and Analysis.

In the Search tab, the user types a query, picks a retrieval method (BM25, Semantic or Hybrid) from a dropdown, the number of results, and starts the search. Results are drawn as cards. Each card shows the chunk identifier, a score label formatted for the selected method, tags for company, industry and year, and a short text preview, as well as the sentiment identified for that chunk. A "View text" button shows the detail view of the full chunk.

In the Analysis tab, the UI shows the cluster and sentiment analysis graphs, drawn with `matplotlib` and embedded in the window. The user picks a graph from a dropdown and presses "Show plot". Every graph is built from the results of the last search. If the retrieved chunks belong to topics 4 and 5, only those topics are drawn. The cluster graph highlights the retrieved chunks over the rest of their topics in gray, and the sentiment graphs keep only the lines of those topics (or of the industries found in the results). The sentiment graphs plot the mean sentiment per year, with one line per topic or per industry, and each mean is computed over all the chunks of that group, not only the retrieved ones. When no search has been made, or a search returns no results, the cluster and sentiment analysis graphs show all topics and all industries.

### Utils
The shared utilities centralize the project's settings and data access. Configuration values are read with `python-dotenv` from environment variables, with defaults for each one. They include the corpus, index and output directories, the number of results returned per query (10), and the BM25 parameters k1 (0.9) and b (0.4).

## Setup

### Requirements
Needs Python 3.10 to 3.12 and Java 21 (`brew install openjdk@21` on a Mac).

#### Install Java 21

**Windows**
```powershell
winget install EclipseAdoptium.Temurin.21.JDK
```

Open a new terminal and check that `java -version` shows version 21.

**macOS**
```bash
brew install openjdk@21
```

#### Create the environment and install the dependencies

For Windows:
```
python -m venv .venv
.venv\Scripts\Activate.ps1
$env:JAVA_HOME = (Get-ChildItem "C:\Program Files\Eclipse Adoptium" -Directory | Where-Object Name -like "jdk-21*" | Select-Object -First 1).FullName
pip install -r requirements.txt
New-Item -ItemType Directory -Force data/corpus, data/index, data/output
cp .env.example .env
```

For Mac:
```
python3.12 -m venv .venv
source .venv/bin/activate
export JAVA_HOME=$(brew --prefix openjdk@21)
pip install -r requirements.txt
mkdir -p data/corpus data/index data/output
cp .env.example .env
```
If Tkinter is missing, run `brew install python-tk@3.12`.

Then put your name and email in `SEC_USER_AGENT` in `.env` (the SEC requires it).

#### Next time

Activate the environment again and set `JAVA_HOME` again:
`.venv\Scripts\Activate.ps1` (Windows) or `source .venv/bin/activate` (macOS/Linux).

## Processing pipeline

`python -m main` runs `setup()` (from `setup.py`) first, which builds whatever is missing, in this order:

```
python -m src.ingestion.ingest        # data/corpus/*.jsonl
python -m src.retrieval.build_index   # data/index/bm25
python -m src.processing.embed        # data/output/embeddings.npy
python -m src.postprocessing.cluster  # data/output/topics.json
python -m src.postprocessing.sentiment # data/output/sentiment.json
```

Each can also be run by hand, or run `python setup.py` to build everything without opening the UI. Delete an output to rebuild it.

Plotting: fill in `plot_topics(records, dims)` at the bottom of `src/postprocessing/cluster.py` (`dims` is 2 or 3). Get the data with `load_records()`; the fields of each record (topic, year, company, 2D/3D coordinates, hover text, ...) are listed in the comment above `run()`.

To test the UI run 
```
python -m main
```

## Industry Selection, Motivation, and Use Cases
We selected four representative industries with distinct market dynamics: Growing (Healthcare, and Wellness), Decreasing (Traditional Retail) and Fluctuating (Oil Energy). The selection also includes two similar industries (Healthcare and Wellness), allowing us to explore cross industry differences and similarities.
These industries are used for illustrative use cases to demonstrate the application's functionalities, rather than conducting a comprehensive economic analysis.

### Exploratory Questions:
1. How do text patterns differ across growing, decreasing, fluctuating industries?
2. How do two similar industries show more text similarity?
3. How do text in a specific industry change over time?
4. How does the same query perform differently or similarly across all industries?

### Industry Background References:
1. Oil Energy (Fluctuating): https://www.eia.gov/todayinenergy/detail.php?id=67865, EIA — Petroleum Markets Responded to Disruptions in the Middle East in the Second Quarter, U.S. Energy Information Administration, 2026.7
2. Healthcare (Growing): https://www.healthaffairs.org/doi/10.1377/hlthaff.2026.00642, Healthcare: CMS — National Health Expenditure Projections, 2025–2034, Centers for Medicare & Medicaid Services, 2026.6
3. Wellness (Growing): https://globalwellnessinstitute.org/wp-content/uploads/2026/02/2026_GOW-US_022026-final.pdf, Global Wellness Institute — The Global Wellness Economy: United States, Global Wellness Institute, 2026.2
4. Traditional Retail (Decreasing): https://www.bls.gov/opub/mlr/2026/article/a-decade-of-employment-trends-in-retail-trade-2016-25.htm, BLS — A Decade of Employment Trends in Retail Trade, 2016–25, U.S. Bureau of Labor Statistics,  2026.11

## Team contributions

- **Scott** built the embedding step. Every chunk goes through a small sentence-transformer model, all-MiniLM-L6-v2, which turns it into a list of 384 numbers. Chunks that mean similar things end up with similar numbers, so we can find relevant text even when it doesn't use the same words as the query. That's what powers semantic search and half of the hybrid.

- **Spencer** built the project setup which included stubbed out files, instructions and the github repository. Then he built out the clustering algorithm implementation which feeds into the visualization component of the UI. Lastly Spencer implemented the semantic search which utilized the dense embeddings to add another dimension to the search, which he then combined this with the BM25 for a hybrid search.

- **Anthony** built a sentiment extractor using TextBlob. TextBlob determines sentiment using a rule-based, lexicon-driven approach powered by the pattern library. It breaks a passage into individual words to look up pre-assigned polarity scores in a built-in dictionary, while applying heuristic rules to adjust for negations (eg. “not”) and intensifiers (eg. “very”). Finally, TextBlob averages these adjusted word scores across the entire passage to output a single overall polarity (-1.0 to 1.0) rating.

- **Yilin** developed 2D and 3D visualizations of the clustering results using Plotly, allowing users to explore detailed information by hovering individual data points and gain insights into underlying patterns. Yilin also proposed the idea of comparative analysis of the industries with distinct market analysis and collected data to support the industry selections and analysis.

- **Andrea** built the text cleaning step, which removes table-like lines, boilerplate expressions and page headers. She then wrote the fixed-size chunking, with 1,000-character chunks and a 10% overlap so that an idea is not cut in half at a boundary. Next, she built the BM25 search, covering both the indexing and the retrieval. Finally, she built the UI in Tkinter, with two tabs: the Search tab, whose result cards include a sentiment tag, and the Analysis tab, where she integrated the cluster results and implemented the sentiment analysis graphs and improved the plots using Matplotlib.

## Software usage tutorial presentation:
https://mediaspace.illinois.edu/media/t/1_u0zbeh7w




