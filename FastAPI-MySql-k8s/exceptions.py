import logging

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from sqlalchemy.exc import IntegrityError, OperationalError, SQLAlchemyError

logger = logging.getLogger("uvicorn.error")


class TodoNotFoundException(Exception):
    def __init__(self, todo_id: int):
        self.todo_id = todo_id


def error(status: int, message: str) -> JSONResponse:
    return JSONResponse(status_code=status, content={"error": message})


def register_exception_handlers(app: FastAPI) -> None:

    @app.exception_handler(TodoNotFoundException)
    def not_found(request: Request, exc: TodoNotFoundException):
        return error(404, f"Todo {exc.todo_id} not found")

    @app.exception_handler(IntegrityError)
    def conflict(request: Request, exc: IntegrityError):
        logger.warning("Integrity error: %s", exc)
        return error(409, "Data conflicts with a database constraint")

    @app.exception_handler(OperationalError)
    def db_unavailable(request: Request, exc: OperationalError):
        logger.error("Database operational error: %s", exc)
        return error(503, "Database is unavailable")

    @app.exception_handler(SQLAlchemyError)
    def db_error(request: Request, exc: SQLAlchemyError):
        logger.error("Database error: %s", exc)
        return error(500, "Database error")

    @app.exception_handler(Exception)
    def unexpected(request: Request, exc: Exception):
        logger.error("Unhandled error: %s", exc)
        return error(500, "Internal server error")
