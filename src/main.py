import asyncio
import json
import os

import httpx
from dotenv import load_dotenv
from loguru import logger

from src.calendar import create_ics_from_dataframe
from src.classes import DataSourceUrl
from src.data_retrieval import extract_dates_from_pdf, fetch_waste_collection
from src.store import save_file

load_dotenv()
URL_PATH = os.getenv("url_path", "www.google.com")
LOCAL_PATH = os.getenv("local_path", "data/sample.pdf")


def _load_url_info(url_path: str) -> DataSourceUrl:
    try:
        with open(url_path) as file:
            config_data = json.load(file)
        return DataSourceUrl(**config_data)
    except FileNotFoundError as e:
        logger.error("Error: Configuration file not found")
        raise e
    with open(url_path) as file:
        config_data = json.load(file)
    return DataSourceUrl(**config_data)


def _load_from_local(file_path: str) -> bytes:
    try:
        with open(file_path, "rb") as f:
            return f.read()
    except FileNotFoundError as e:
        logger.error("Error: PDF file not found")
        raise e


async def main(
    url: DataSourceUrl | None = None,
    local_path: str | None = None,
    save_files: bool = False,
    file_name: str = "waste_collection",
):

    try:
        if local_path:
            content = _load_from_local(local_path)

        elif url and not local_path:
            content, _ = await fetch_waste_collection(url)
        else:
            raise RuntimeError("No valid data source provided")

        if save_files and content:
            save_file(content, file_name, "pdf")

        await post_processing(content, file_name)

    except FileNotFoundError:
        logger.error("Error: Configuration file not found")
    except json.JSONDecodeError:
        logger.error("Error: Invalid configuration file")
    except RuntimeError:
        logger.error("No content to process")
    except httpx.HTTPError as e:
        logger.error(f"Error fetching waste collection data: {str(e)}")


async def post_processing(content: bytes, file_name: str = "waste_collection"):

    df = extract_dates_from_pdf(content)
    create_ics_from_dataframe(df, f"{file_name}.ics")


def run():
    url_info = _load_url_info(URL_PATH)
    asyncio.run(main(url_info, save_files=True, file_name="waste_collection_26"))


if __name__ == "__main__":

    url_info = _load_url_info(URL_PATH)

    asyncio.run(main(url_info, save_files=True, file_name="waste_collection_26"))
