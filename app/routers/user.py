from typing import List

from fastapi import status, HTTPException, Depends, APIRouter
from sqlalchemy.orm import Session
from app.database import get_db
from app import models, schemas, utils, oauth2
from app.schemas import UserOut

router = APIRouter(
    prefix="/users",
    tags=["Users"]
)

# Users table
# All the CRUD functions on users table

@router.post("/", status_code=status.HTTP_201_CREATED, response_model=UserOut)
def create_user(user: schemas.UserCreate, db: Session = Depends(get_db)):
    #Check if email already exists
    existing_user = db.query(models.User).filter(models.User.email == user.email).first()
    if existing_user:
        raise HTTPException(status_code=400, detail="User email already exists")

    #Hash the password - user.password
    hashed_password = utils.hash_password(user.password)
    user.password = hashed_password

    new_user = models.User(**user.model_dump())
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return new_user

@router.get("/{id_user}", response_model=schemas.UserOut)
def get_users(id_user: int, db: Session = Depends(get_db)):
    user = db.query(models.User).filter(models.User.id == id_user).first()
    if not user:
        raise HTTPException(status_code=404, detail= f"User with id: {id_user} does not exist")
    return user

@router.get("/", response_model=List[schemas.UserOut])
def get_all_users(db: Session = Depends(get_db)):
    users = db.query(models.User).all()
    return users