from sqlalchemy.orm import Session
from app.repositories import course_repo
from app.schemas.course import CourseCreate, CourseUpdate

def create_course(db: Session, course: CourseCreate, user_id: int):
    return course_repo.create_user_course(db=db, course=course, user_id=user_id)

def get_courses(db: Session, skip: int = 0, limit: int = 100):
    return course_repo.get_courses(db=db, skip=skip, limit=limit)

def update_course(db: Session, course_id: int, course_update: CourseUpdate, user_id: int):
    # Check if the course exists
    db_course = course_repo.get_course(db=db, course_id=course_id)
    if not db_course:
        raise ValueError("Course not found")
    # Only the course owner can update it
    if db_course.owner_id != user_id:
        raise PermissionError("You do not own this course")
    return course_repo.update_course(db=db, course_id=course_id, course_update=course_update)

def delete_course(db: Session, course_id: int, user_id: int):
    db_course = course_repo.get_course(db=db, course_id=course_id)
    if not db_course:
        raise ValueError("Course not found")
    if db_course.owner_id != user_id:
        raise PermissionError("You do not own this course")
    return course_repo.delete_course(db=db, course_id=course_id)
