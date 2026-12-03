from textblob import TextBlob

def extract_sentiments(texts: list) -> float:
    # simple sentiment extractor    
    blob = TextBlob(text)
    return blob.sentiment.polarity