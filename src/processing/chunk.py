def chunk_text(text: str, chunk_size: int = 1000, overlap_ratio: float = 0.1) -> list[str]:
    """
    Split text into fixes-size character chunks with overlap.

    Args:
        text (str): Cleaned text to split.
        chunk_size (int): Maximum characters per chunk.
        overlap_ratio (float): Fraction of each chunk shared with the next one.

    Returns:
        list[str]: List os text chunks.
    """
    step = int(chunk_size * (1 - overlap_ratio))
    chunks = []
    for i in range(0, len(text), step):
        chunks.append(text[i:i + chunk_size])
        if i + chunk_size >= len(text):
            break
    return chunks


