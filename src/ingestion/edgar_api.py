import os
from dotenv import load_dotenv
from edgar import Company, set_identity
from edgar.exceptions import CompanyNotFoundError

load_dotenv()
set_identity(os.getenv("SEC_USER_AGENT"))


def get_text(ticker, year):
    try:
        filings = Company(ticker).get_filings(form="10-K", year=year)
    except CompanyNotFoundError:
        return None
    if len(filings) == 0:
        return None
    return filings[0].text()
