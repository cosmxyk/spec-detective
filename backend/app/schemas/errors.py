"""Common API error response schemas."""

from pydantic import BaseModel


class ErrorDetail(BaseModel):
    field: str
    reason: str


class ApiError(BaseModel):
    code: str
    message: str
    details: list[ErrorDetail]


class ErrorResponse(BaseModel):
    error: ApiError
    meta: dict[str, str]
