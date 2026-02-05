from typing import Literal

from pydantic import BaseModel, Field


class DataSourceUrl(BaseModel):
    base_url: str = Field(..., description="Base URL for  data")
    params: dict = Field(..., description="Parameters for the URL request")
    default_content_type: Literal["application/pdf", "application/json"] = Field(
        default="application/pdf", description="Expected content type of the response"
    )


class DataSourcePath(BaseModel):
    file_path: str = Field(..., description="Local file path")
    file_type: Literal[".pdf", ".csv"] = Field(default=".pdf", description="Type of the file")
