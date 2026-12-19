from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.utils.db import get_db
from app.models.user import User
from app.schemas.user import UserCreate, UserRequest,UserResponse,UserList
from app.utils.security import hash_password
from app.utils.profile import get_active_user

router = APIRouter(
    prefix="/users",
    tags=["Users"]
)

# users = [
#     {
#         "email":"as@gmails.com",
#         "password":"asim123"
#     },
# ]

@router.post("/")
def create_user(payload: UserCreate, db: Session = Depends(get_db)):
    normalize_email = payload.email.strip().lower()

    existing_user = db.execute(
        select(User).where(User.email == normalize_email)
    ).scalar_one_or_none()

    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A user with this email already exists"
        )

    new_user = User(
        email = normalize_email,
        full_name = payload.full_name,
        hashed_password = hash_password(payload.password)
    )


    try:
        db.add(new_user)
        db.commit()
        db.refresh(new_user)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A user with this email already exists"
        )
    
    return new_user
    
    user_id = len(users) + 1
    user = {
        "id": user_id,
        "email": request.email,
        "password": request.password
    }

    users.append(user)
    return {"user":UserResponse(id=user_id,email=request.email)}

@router.get("/")
def get_users(page=1, limit=20,search=""):
    data = [user for user in users if search.lower().strip() in user["email"]]
    offset = (page - 1) * int(limit)
    paginated = data[offset:offset+int(limit)]
    return UserList(users=paginated)

@router.get("/profile")
def get_user_profile(db: Session = Depends(get_db),user: dict = Depends(get_active_user)):
    print(f"db:{db}")

    return {"profile": user}