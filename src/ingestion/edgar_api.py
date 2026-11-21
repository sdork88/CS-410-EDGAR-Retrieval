import os
from dotenv import load_dotenv
from edgar import Company, set_identity
from edgar.exceptions import CompanyNotFoundError

load_dotenv()
set_identity(os.getenv("SEC_USER_AGENT"))


def get_text(ticker: str, year: int) -> str | None:
    """Download the plain text of a company's 10-K filing from SEC EDGAR.

    Args:
        ticker (str): Stock ticker symbol, e.g. "XOM".
        year (int): Filing year (when the 10-K was submitted, not the fiscal year).

    Returns:
        str | None: Text of the first matching 10-K, or None if the company
            or the filing is not found.
    """
    try:
        filings = Company(ticker).get_filings(form="10-K", year=year)
    except CompanyNotFoundError:
        return None
    if len(filings) == 0:
        return None
    return filings[0].text()
