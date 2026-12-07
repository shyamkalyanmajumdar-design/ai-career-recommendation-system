
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import List

from .. import schemas, crud, database


router = APIRouter(
    prefix="/careers",
    tags=["Careers"]
)


# 1. CREATE A CAREER
@router.post(
    "/",
    response_model=schemas.CareerResponse,
    status_code=status.HTTP_201_CREATED
)
def create_career(
    career: schemas.CareerCreate,
    db: Session = Depends(database.get_db)
):
    try:
        return crud.create_career(
            db=db,
            career=career
        )

    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(error)
        )


# 2. GET ALL CAREERS
@router.get(
    "/",
    response_model=List[schemas.CareerResponse]
)
def read_careers(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=500),
    db: Session = Depends(database.get_db)
):
    careers = crud.get_careers(
        db=db,
        skip=skip,
        limit=limit
    )

    return careers


# 3. GET A SPECIFIC CAREER BY ID
@router.get(
    "/{career_id}",
    response_model=schemas.CareerResponse
)
def read_career(
    career_id: int,
    db: Session = Depends(database.get_db)
):
    db_career = crud.get_career(
        db=db,
        career_id=career_id
    )

    if db_career is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Career not found"
        )

    return db_career
