import os
import json

from src.ingestion.edgar_api import get_text
from src.processing.chunk import chunk_text
from src.processing.clean import clean_text
from src.utils.config import CORPUS_DIR

INDUSTRIES = {"energy": ["XOM","CVX","COP","OXY", "DVN"],"healthcare": ["JNJ", "UNH", "PFE","ABT","HCA"],
              "wellness": ["PLNT","HLF","USNA","MED", "NUS"],"retail": ["M", "KSS", "DDS","GME","AAP"],}
YEARS =[2023,2024,2025]

os.makedirs(CORPUS_DIR, exist_ok=True)

for industry, tickers in INDUSTRIES.items():
    for year in YEARS:
        path = os.path.join(CORPUS_DIR, f"{industry}_{year}.jsonl")
        if os.path.exists(path):
            print("already have", path)
            continue

        with open(path + ".tmp", "w") as out:
            for ticker in tickers:
                try:
                    text = get_text(ticker, year)
                except Exception as e:
                    print("error:", ticker, year, e)
                    continue

                if text is None:
                    continue

                chunks = chunk_text(clean_text(text))
                for i, chunk in enumerate(chunks):
                    doc = {"id": f"{ticker}_{year}_{i}", "contents": chunk,
                           "company": ticker, "industry": industry, "year": year}
                    out.write(json.dumps(doc) + "\n")
                print(industry, year, ticker, len(chunks), "chunks")

        os.replace(path + ".tmp", path)
