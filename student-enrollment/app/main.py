from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session

from .database import engine, get_db
from . import models, schemas, crud

# create tables on startup (simple dev path)
models.Base.metadata.create_all(bind=engine)

app = FastAPI(title="Student Course Enrollment API", version="1.0")

# CORS (adjust origins as needed)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# ---- Health ----
@app.get("/health")
def health():
    return {"status": "ok"}

# ---- Students ----
@app.post("/students", response_model=schemas.StudentRead, status_code=201)
def create_student(payload: schemas.StudentCreate, db: Session = Depends(get_db)):
    try:
        return crud.create_student(db, payload)
    except Exception as e:
        if "UNIQUE constraint" in str(e) or "duplicate key" in str(e):
            raise HTTPException(status_code=400, detail="Email already exists")
        raise

@app.get("/students/{student_id}", response_model=schemas.StudentRead)
def get_student(student_id: int, db: Session = Depends(get_db)):
    student = crud.get_student(db, student_id)
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")
    return student

@app.get("/students/{student_id}/schedule", response_model=list[schemas.StudentScheduleItem])
def get_schedule(student_id: int, db: Session = Depends(get_db)):
    # ensure student exists
    if not crud.get_student(db, student_id):
        raise HTTPException(status_code=404, detail="Student not found")
    return crud.student_schedule(db, student_id)

# ---- Instructors ----
@app.post("/instructors", response_model=schemas.InstructorRead, status_code=201)
def create_instructor(payload: schemas.InstructorCreate, db: Session = Depends(get_db)):
    return crud.create_instructor(db, payload)

# ---- Courses ----
@app.post("/courses", response_model=schemas.CourseRead, status_code=201)
def create_course(payload: schemas.CourseCreate, db: Session = Depends(get_db)):
    # (optional) validate instructor exists when provided
    if payload.instructor_id is not None and not crud.get_instructor(db, payload.instructor_id):
        raise HTTPException(status_code=404, detail="Instructor not found")
    return crud.create_course(db, payload)

@app.get("/courses", response_model=list[schemas.CourseWithSeats])
def list_courses(db: Session = Depends(get_db)):
    return crud.list_courses_with_seats(db)

@app.put("/courses/{course_id}", response_model=schemas.CourseRead)
def update_course(course_id: int, payload: schemas.CourseUpdate, db: Session = Depends(get_db)):
    course = crud.update_course(db, course_id, payload)
    if not course:
        raise HTTPException(status_code=404, detail="Course not found")
    return course

# ---- Enrollments ----
@app.post("/enrollments", response_model=schemas.EnrollmentRead, status_code=201)
def enroll(payload: schemas.EnrollmentCreate, db: Session = Depends(get_db)):
    # validate existence
    if not crud.get_student(db, payload.student_id):
        raise HTTPException(status_code=404, detail="Student not found")
    course = db.get(models.Course, payload.course_id)
    if not course:
        raise HTTPException(status_code=404, detail="Course not found")

    # already enrolled?
    if crud.already_enrolled(db, payload.student_id, payload.course_id):
        raise HTTPException(status_code=400, detail="Student already enrolled in this course")

    # capacity check
    taken = crud.count_enrollments(db, payload.course_id)
    if taken >= course.capacity:
        raise HTTPException(status_code=400, detail="Course is full")

    return crud.enroll(db, payload.student_id, payload.course_id)
