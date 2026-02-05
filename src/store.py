from typing import Literal

from loguru import logger


def save_file(content: bytes, file_path: str, type: Literal["pdf", "ics"]) -> None:
    """
    Save content to a specified file.

    Args:
        content: Content to be saved
        file_path: Path to the file where content will be saved
        type: Type of the file (pdf, ics, csv)
    """
    try:
        with open(f"{file_path}.{type}", "wb") as f:
            f.write(content)
        logger.info(f"File saved to {file_path}.{type}")
    except Exception as e:
        logger.error(f"Error saving file {file_path}.{type}: {str(e)}")
