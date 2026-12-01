import os
from dotenv import load_dotenv

load_dotenv()

CORPUS_DIR = os.getenv("CORPUS_DIR","data/corpus")
INDEX_DIR = os.getenv("INDEX_DIR", "data/index")
OUTPUT_DIR = os.getenv("OUTPUT_DIR", "data/output")
K =int(os.getenv("RETRIEVER_K", 10))
K1= float(os.getenv("PYSERINI_K1",0.9))
B = float(os.getenv("PYSERINI_B", 0.4))
