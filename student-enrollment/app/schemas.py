from pydantic import BaseModel, EmailStr, Field
from typing import Optional, List

# ---- Students ----
class StudentBase(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    email: EmailStr

class StudentCreate(StudentBase):
    pass

class StudentRead(StudentBase):
    id: int
    class Config:
        from_attributes = True

# ---- Instructors ----
class InstructorBase(BaseModel):
    name: str
    dept: Optional[str] = None

class InstructorCreate(InstructorBase): pass

class InstructorRead(InstructorBase):
    id: int
    class Config:
        from_attributes = True

# ---- Courses ----
class CourseBase(BaseModel):
    title: str
    capacity: int = Field(ge=1, le=1000)
    instructor_id: Optional[int] = None

class CourseCreate(CourseBase): pass

class CourseUpdate(BaseModel):
    title: Optional[str] = None
    capacity: Optional[int] = Field(default=None, ge=1, le=1000)
    instructor_id: Optional[int] = None

class CourseRead(CourseBase):
    id: int
    class Config:
        from_attributes = True

# ---- Enrollments ----
class EnrollmentCreate(BaseModel):
    student_id: int
    course_id: int

class EnrollmentRead(BaseModel):
    id: int
    student_id: int
    course_id: int
    class Config:
        from_attributes = True

# ---- Derived views ----
class CourseWithSeats(CourseRead):
    seats_taken: int
    seats_left: int

class StudentScheduleItem(BaseModel):
    course_id: int
    course_title: str
