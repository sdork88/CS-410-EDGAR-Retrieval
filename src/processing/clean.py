def clean_text(text):
    # simple cleaner
    text =text.replace("\n", " ")
    text=text.replace("\r", " ")
    text =text.replace("\t", " ")
    text = " ".join(text.split())

    # todo: remove boilerplate, tables, etc.
    return text