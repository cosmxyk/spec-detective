"""Safe exception handlers that implement the shared API error envelope."""

import logging
from collections.abc import Mapping

from fastapi import Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException

from app.schemas.errors import ApiError, ErrorDetail, ErrorResponse

logger = logging.getLogger(__name__)

HTTP_ERROR_INFO: dict[int, tuple[str, str]] = {
    400: ("BAD_REQUEST", "요청이 올바르지 않습니다."),
    401: ("UNAUTHORIZED", "인증이 필요합니다."),
    403: ("FORBIDDEN", "요청한 작업을 수행할 권한이 없습니다."),
    404: ("RESOURCE_NOT_FOUND", "요청한 리소스를 찾을 수 없습니다."),
    409: ("RESOURCE_CONFLICT", "현재 리소스 상태와 요청이 충돌합니다."),
    413: ("FILE_TOO_LARGE", "업로드 파일 크기가 허용 범위를 초과했습니다."),
    415: ("UNSUPPORTED_MEDIA_TYPE", "지원하지 않는 미디어 형식입니다."),
    422: ("VALIDATION_ERROR", "요청 데이터가 올바르지 않습니다."),
    429: ("RATE_LIMIT_EXCEEDED", "요청 횟수 제한을 초과했습니다."),
    500: ("INTERNAL_SERVER_ERROR", "서버 내부 오류가 발생했습니다."),
    502: ("AI_PROVIDER_ERROR", "외부 AI 제공자 요청에 실패했습니다."),
    503: ("SERVICE_UNAVAILABLE", "현재 서비스를 이용할 수 없습니다."),
}


def _error_response(
    status_code: int,
    code: str,
    message: str,
    details: list[ErrorDetail] | None = None,
    headers: Mapping[str, str] | None = None,
) -> JSONResponse:
    payload = ErrorResponse(
        error=ApiError(code=code, message=message, details=details or []),
        meta={},
    )
    return JSONResponse(
        status_code=status_code,
        content=payload.model_dump(mode="json"),
        headers=dict(headers) if headers else None,
    )


async def handle_http_exception(_: Request, exc: HTTPException) -> JSONResponse:
    code, message = HTTP_ERROR_INFO.get(
        exc.status_code,
        ("HTTP_ERROR", "요청 처리 중 오류가 발생했습니다."),
    )
    return _error_response(exc.status_code, code, message, headers=exc.headers)


async def handle_validation_error(
    _: Request, exc: RequestValidationError
) -> JSONResponse:
    details = [
        ErrorDetail(
            field=".".join(str(part) for part in error.get("loc", ())),
            reason="invalid value",
        )
        for error in exc.errors()
    ]
    code, message = HTTP_ERROR_INFO[422]
    return _error_response(422, code, message, details)


async def handle_unexpected_exception(_: Request, exc: Exception) -> JSONResponse:
    # Log only the exception type; exception text can contain paths or credentials.
    logger.error("Unhandled API exception type=%s", type(exc).__name__)
    code, message = HTTP_ERROR_INFO[500]
    return _error_response(500, code, message)
