from sqlalchemy.orm import Session
from sqlalchemy import select, func
from . import models, schemas

# Students
def create_student(db: Session, payload: schemas.StudentCreate) -> models.Student:
    student = models.Student(name=payload.name, email=payload.email)
    db.add(student)
    db.commit()
    db.refresh(student)
    return student


def get_student(db: Session, student_id: int) -> models.Student | None:
    return db.get(models.Student, student_id)

# Instructors
def create_instructor(db: Session, payload: schemas.InstructorCreate) -> models.Instructor:
    inst = models.Instructor(name=payload.name, dept=payload.dept)
    db.add(inst)
    db.commit()
    db.refresh(inst)
    return inst

def get_instructor(db: Session, instructor_id: int) -> models.Instructor | None:
    return db.get(models.Instructor, instructor_id)

# Courses
def create_course(db: Session, payload: schemas.CourseCreate) -> models.Course:
    course = models.Course(title=payload.title, capacity=payload.capacity, instructor_id=payload.instructor_id)
    db.add(course)
    db.commit()
    db.refresh(course)
    return course

def update_course(db: Session, course_id: int, payload: schemas.CourseUpdate) -> models.Course | None:
    course = db.get(models.Course, course_id)
    if not course:
        return None
    if payload.title is not None:
        course.title = payload.title
    if payload.capacity is not None:
        course.capacity = payload.capacity
    if payload.instructor_id is not None:
        course.instructor_id = payload.instructor_id
    db.commit()
    db.refresh(course)
    return course

def list_courses_with_seats(db: Session):
    # seats taken per course
    sub = (
        select(models.Enrollment.course_id, func.count(models.Enrollment.id).label("taken"))
        .group_by(models.Enrollment.course_id)
        .subquery()
    )
    q = (
        select(
            models.Course.id,
            models.Course.title,
            models.Course.capacity,
            models.Course.instructor_id,
            func.coalesce(sub.c.taken, 0).label("seats_taken"),
        )
        .select_from(models.Course)
        .join(sub, sub.c.course_id == models.Course.id, isouter=True)
        .order_by(models.Course.id)
    )
    rows = db.execute(q).all()
    result = []
    for id, title, capacity, instructor_id, seats_taken in rows:
        result.append({
            "id": id,
            "title": title,
            "capacity": capacity,
            "instructor_id": instructor_id,
            "seats_taken": seats_taken,
            "seats_left": max(capacity - seats_taken, 0),
        })
    return result

# Enrollments
def count_enrollments(db: Session, course_id: int) -> int:
    return db.scalar(select(func.count()).select_from(models.Enrollment).where(models.Enrollment.course_id == course_id)) or 0

def already_enrolled(db: Session, student_id: int, course_id: int) -> bool:
    return db.scalar(
        select(func.count()).select_from(models.Enrollment).where(
            (models.Enrollment.student_id == student_id) & (models.Enrollment.course_id == course_id)
        )
    ) > 0

def enroll(db: Session, student_id: int, course_id: int) -> models.Enrollment:
    enrollment = models.Enrollment(student_id=student_id, course_id=course_id)
    db.add(enrollment)
    db.commit()
    db.refresh(enrollment)
    return enrollment

def student_schedule(db: Session, student_id: int):
    q = (
        select(models.Course.id, models.Course.title)
        .join(models.Enrollment, models.Enrollment.course_id == models.Course.id)
        .where(models.Enrollment.student_id == student_id)
        .order_by(models.Course.title)
    )
    return [{"course_id": cid, "course_title": title} for cid, title in db.execute(q).all()]
