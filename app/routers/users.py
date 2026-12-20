from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.models.user import User
from app.schemas.user import UserCreate, UserList, UserResponse
from app.utils.security import hash_password

router = APIRouter(prefix="/users", tags=["Users"])


@router.post("/")
def create_user(payload: UserCreate, db: Session = Depends(get_db)):
    normalize_email = payload.email.strip().lower()

    existing_user = db.execute(
        select(User).where(User.email == normalize_email)
    ).scalar_one_or_none()

    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A user with this email already exists",
        )

    new_user = User(
        email=normalize_email,
        username=payload.username,
        gender=payload.gender,
        full_name=payload.full_name,
        hashed_password=hash_password(payload.password),
    )

    try:
        db.add(new_user)
        db.commit()
        db.refresh(new_user)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A user with this email already exists",
        )

    return new_user


@router.get("/", response_model=UserList)
def get_users(db: Session = Depends(get_db)):

    all_users = db.execute(select(User)).scalars().all()
    return UserList(users=list(all_users))

    # data = [user for user in users if search.lower().strip() in user["email"]]
    # offset = (page - 1) * int(limit)
    # paginated = data[offset : offset + int(limit)]
    # return UserList(users=paginated)


@router.get("/{user_id}", response_model=UserResponse)
def get_user_profile(user_id: int, db: Session = Depends(get_db)) -> User:
    user = db.execute(select(User).where(User.id == user_id)).scalar_one_or_none()
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found",
        )
    return user
