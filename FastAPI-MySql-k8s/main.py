import asyncio
import logging
from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI
from pydantic import BaseModel, Field
from sqlalchemy import select, text
from sqlalchemy.exc import OperationalError
from sqlalchemy.orm import Session

from database import Base, engine, get_db
from exceptions import TodoNotFoundException, register_exception_handlers
from models import Todo

logger = logging.getLogger("uvicorn.error")


class TodoRequest(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    completed: bool = False


@asynccontextmanager
async def lifespan(app: FastAPI):
    # MySQL may start after the API, so retry before giving up
    for attempt in range(1, 11):
        try:
            Base.metadata.create_all(engine)
            break
        except OperationalError:
            if attempt == 10:
                raise
            logger.warning("Database not ready, retry %s of 10", attempt)
            await asyncio.sleep(3)
    yield


app = FastAPI(lifespan=lifespan)
register_exception_handlers(app)


def find_todo(todo_id: int, db: Session = Depends(get_db)) -> Todo:
    todo = db.get(Todo, todo_id)
    if todo is None:
        raise TodoNotFoundException(todo_id)
    return todo


@app.get("/health")
def health():
    return {"status": "UP"}


@app.get("/ready")
def ready(db: Session = Depends(get_db)):
    db.execute(text("SELECT 1"))  # returns 503 through the handler if the DB is down
    return {"status": "READY"}


@app.post("/todos", status_code=201)
def create(req: TodoRequest, db: Session = Depends(get_db)):
    todo = Todo(**req.model_dump())
    db.add(todo)
    db.commit()
    db.refresh(todo)
    return todo


@app.get("/todos")
def list_all(db: Session = Depends(get_db)):
    return db.scalars(select(Todo)).all()


@app.get("/todos/{todo_id}")
def get_one(todo: Todo = Depends(find_todo)):
    return todo


@app.put("/todos/{todo_id}")
def update(req: TodoRequest, todo: Todo = Depends(find_todo),
           db: Session = Depends(get_db)):
    todo.title, todo.completed = req.title, req.completed
    db.commit()
    db.refresh(todo)
    return todo


@app.delete("/todos/{todo_id}", status_code=204)
def delete(todo: Todo = Depends(find_todo), db: Session = Depends(get_db)):
    db.delete(todo)
    db.commit()
