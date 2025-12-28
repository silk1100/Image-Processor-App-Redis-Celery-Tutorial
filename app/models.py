from pydantic import BaseModel, Field
from typing import Literal, Optional
import datetime as dt
from enum import Enum


class FilterType(str, Enum):
    GRAYSCALE="grayscale"
    BLUR="blur"
    SEPIA="sepia"
    SHARPEN="sharpen"


class ProcessImageRequest(BaseModel):
    filter_type: FilterType = Field(
        ...,
        description="Type of filter to apply"
    )
    class Config:
        json_schema_extra = {
            "example":{
                "filter_type":"grayscale"
            }
        }


class ProcessImageResponse(BaseModel):
    message: str
    filename: str
    original_path: str
    processed_path: str
    filter_applied: FilterType
    processing_time: float

    class Config:
        json_schema_extra = {
            "example":{
                "message": "Image processed successful",
                "filename": "cat.jpg",
                "original_path": "/uploads/cat.jpg",
                "processed_path": "/processed/cat_grayscale.jpg",
                "filter_applied": "grayscale",
                "processing_time": 2.5

            }
        }

class HealthResponse(BaseModel):
    status: str
    service: str
    timestamp: dt.datetime