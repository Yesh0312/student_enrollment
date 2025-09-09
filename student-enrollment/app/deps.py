from fastapi import Depends, HTTPException, status
from sqlalchemy.orm import Session
from .database import get_db
from . import crud, models

def get_db_dep():
    return next(get_db())

def ensure_student(db: Session = Depends(get_db), student_id: int | None = None):
    if student_id is None:
        return None
    obj = crud.get_student(db, student_id)
    if not obj:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Student not found")
    return obj
