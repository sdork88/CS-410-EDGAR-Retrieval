from textblob import TextBlob

def extract_sentiments(text: str) -> float:
    """Compute the sentiment polarity of a text with TextBlob.

    Args:
        text (str): Text to analyze.

    Returns:
        float: Polarity score.
    """  
    blob = TextBlob(text)
    return blob.sentiment.polarity
