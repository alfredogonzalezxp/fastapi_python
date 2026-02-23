from typing import List, Annotated
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.api import deps
from app.schemas.course import CourseCreate, CourseUpdate, CourseResponse
from app.schemas.user import UserResponse
from app.services import course_service

router = APIRouter()

@router.post("/", response_model=CourseResponse)
def create_course(
    course: CourseCreate, 
    db: Session = Depends(deps.get_db),
    #    current_user: UserResponse = Depends(deps.get_current_user)
    # 1. Authentication: This dependency acts as a "Security Guard".
    #    It ensures only authenticated (logged-in) users can access this endpoint.
    #    If the token is invalid or missing, it rejects the request (401).
    #
    # 2. Identification: It resolves the specific 'current_user' who is making the request.
    #    We use 'current_user.id' to correctly assign ownership of the new course
    #    to this specific user (ensuring strict access control).
    current_user: UserResponse = Depends(deps.get_current_user)
):
    return course_service.create_course(db=db, course=course, user_id=current_user.id)

@router.get("/", response_model=List[CourseResponse])
# Currently, this endpoint REQUIRES authentication because we included 'current_user'.
# This means only logged-in users can see the list of courses.
#
# If you wanted to make this PUBLIC (so anyone can see courses), 
# you would simply remove the 'current_user' argument line below.
# Yes, exactly. Even though you aren't using the 
# current_user
# variable inside the function to filter results (like showing only 
# their courses), the simple presence of current_user: UserResponse = 
# Depends(deps.get_current_user) acts as a gatekeeper.
def read_courses(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(deps.get_db),
    current_user: UserResponse = Depends(deps.get_current_user)
):
    return course_service.get_courses(db=db, skip=skip, limit=limit)

@router.put("/{course_id}", response_model=CourseResponse)
def update_course(
    course_id: int,
    course_update: CourseUpdate,
    db: Session = Depends(deps.get_db),
    current_user: UserResponse = Depends(deps.get_current_user)
):
    """
    PUT /courses/{course_id}
    Updates a course's information. Requires authentication.
    Only the course OWNER can update it (returns 403 otherwise).
    """
    try:
        return course_service.update_course(
            db=db, course_id=course_id, course_update=course_update, user_id=current_user.id
        )
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except PermissionError as e:
        raise HTTPException(status_code=403, detail=str(e))

@router.delete("/{course_id}", response_model=CourseResponse)
def delete_course(
    course_id: int,
    db: Session = Depends(deps.get_db),
    current_user: UserResponse = Depends(deps.get_current_user)
):
    """
    DELETE /courses/{course_id}
    Deletes a course from the database. Requires authentication.
    Only the course OWNER can delete it (returns 403 otherwise).
    """
    try:
        return course_service.delete_course(
            db=db, course_id=course_id, user_id=current_user.id
        )
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except PermissionError as e:
        raise HTTPException(status_code=403, detail=str(e))
