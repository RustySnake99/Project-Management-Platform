import logging
from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

logger = logging.getLogger(__name__)

class AppError(Exception):
    status_code = 400
    code = "bad_request"
    message = "Bad Request"

    def __init__(self, message: str | None = None):
        self.message = message or self.message
        super().__init__(self.message)

class UnauthorizedError(AppError):
    status_code = 401
    code = "unauthorized"
    message = "User not authenticated"
class ForbiddenError(AppError):
    status_code = 403
    code = "forbidden"
    message = "User doesn't have required permissions for this action!"
class NotFoundError(AppError):
    status_code = 404
    code = "not found"
    message = "No resource(s) found...."
class ConflictError(AppError):
    status_code = 409
    code = "conflict"
    message = "This resource already exists!"

def _error_body(code: str, message: str, details=None) -> dict:
    body = {"error": {"code": code, "message": message}}
    if details:
        body["error"]["details"] = details
    return body

def register_exception_handlers(app: FastAPI) -> None:
    @app.exception_handler(AppError)
    async def handle_app_error(request: Request, exc: AppError):
        headers = {"WWW-Authenticate": "Bearer"} if exc.status_code == 401 else None
        return JSONResponse(status_code=exc.status_code, content=_error_body(exc.code, exc.message), headers=headers)

    @app.exception_handler(RequestValidationError)
    async def handle_validation_error(request: Request, exc: RequestValidationError):
        details = [{"field": ".".join(str(p) for p in e["loc"][1:]), "message": e["msg"]} for e in exc.errors()]
        return JSONResponse(status_code=422, content=_error_body("validation_error", "Invalid input", details))

    @app.exception_handler(Exception)
    async def handle_unexpected(request: Request, exc: Exception):
        logger.exception(f"Unhandled error on {request.method} {request.url.path}")
        return JSONResponse(status_code=500, content=_error_body("internal_error", "Internal server error"))