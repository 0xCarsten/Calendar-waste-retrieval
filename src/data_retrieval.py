import json
from io import BytesIO

import httpx
import pandas as pd
import pdfplumber
from loguru import logger

from src.classes import DataSourceUrl


def process_table_headers(table: list[list[str]]) -> tuple[list, list]:
    """
    Process the table headers to extract month and column information.

    Args:
        table: Raw table data from PDF

    Returns:
        Tuple containing month headers and sub-headers
    """
    # Process month headers
    current_value = None
    month_header = [current_value := m if m is not None else current_value for m in table[0]]

    # Process sub-headers (Date and Type)
    counter = 0
    sub_header = [
        ("Datum" if m is not None else ("Tag" if (counter := counter + 1) % 2 == 1 else "Was")) for m in table[0]
    ]

    return month_header, sub_header


async def fetch_waste_collection(url: DataSourceUrl) -> tuple[bytes, str]:
    """
    Fetch waste collection PDF from configured URL.

    Returns:
        Tuple of (PDF content bytes, content type)
    """

    logger.info("Fetching data from URL: {}", url.base_url)
    async with httpx.AsyncClient() as client:
        response = await client.get(url.base_url, params=url.params)
        response.raise_for_status()
        logger.info("Response status: {}", response.status_code)
        logger.info("Content length: {} bytes", len(response.content))
        return response.content, response.headers.get("content-type", url.default_content_type)


def extract_dates_from_pdf(pdf_content: bytes) -> pd.DataFrame:
    """
    Extract waste collection dates from PDF content.

    Args:
        pdf_content: Raw PDF file content

    Returns:
        DataFrame containing structured waste collection data
    """
    results = []
    pdf_file = BytesIO(pdf_content)

    with pdfplumber.open(pdf_file) as pdf:
        for page in pdf.pages:
            table = page.extract_table()
            if table:
                month_header, sub_header = process_table_headers(table)
                headers = [month_header, sub_header]
                results.append(pd.DataFrame(table[1:], columns=headers))

    df = pd.concat(results, ignore_index=False, axis=1)

    return df


def get_collection_data_as_json(df: pd.DataFrame) -> list[dict[str, str]]:
    """Convert DataFrame to JSON format."""
    return json.loads(df.to_json(orient="records"))
