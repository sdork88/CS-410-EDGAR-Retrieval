def chunk_text(text):
    # simple chunker
    chunks = []
    for i in range(0, len(text), 1000):
        chunks.append(text[i:i + 1000])
    return chunks


