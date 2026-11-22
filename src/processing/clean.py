import re

BOILERPLATE_PATTERNS = [
    r"table of contents",
    r"index to (consolidated )?financial statements",
    r"page \d+( of \d+)?",
]

def remove_tables(text: str, max_ratio: float = 0.5) -> str:
    """
    Removes tables (lines that look like table rows, mostly digits, symbols or pipes)

    Args:
        text (str): Text with line breaks still intact.
        max_ratio (float): Lines with a higher share of non-letter characters are dropped.

    Returns:
        str: Text without table-like lines.
    """
    lines_kept = []
    for line in text.splitlines():
        chars = [c for c in line if not c.isspace()]
        if not chars:
            lines_kept.append(line)
            continue
        non_alpha_chars = sum(1 for c in chars if not c.isalpha())
        if non_alpha_chars / len(chars) <= max_ratio:
            lines_kept.append(line)
    return "\n".join(lines_kept)

def remove_boilerplate(text: str, boilerplate_patterns: list[str] = BOILERPLATE_PATTERNS) -> str:
    """
    Drop lines that fully match page furniture or repeated boilerplate.
    
    Args:
        text (str): Text with line breaks still intact.
        boilerplate_patterns (list[str]): Regex patterns that define boilerplate lines.
    
    Returns:
        str: Text without boilerplates lines.
    """
    compiled_patterns = [re.compile(p, re.IGNORECASE) for p in boilerplate_patterns]
    lines_kept = [
        line for line in text.splitlines()
        if not any(p.fullmatch(line.strip()) for p in compiled_patterns)
    ]
    return "\n".join(lines_kept)

def clean_text(text: str) -> str:
    """
    Clean raw text by removing table rows and boilerplate lines, then collapsing whitespace.

    Args:
        text (str): Raw text.

    Returns:
        str: Cleaned text.
    """
    text = remove_tables(text)
    text = remove_boilerplate(text)
    text = text.replace("\n", " ")
    text = text.replace("\r", " ")
    text = text.replace("\t", " ")
    text = " ".join(text.split())
    return text
