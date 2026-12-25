import redis
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import or_, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.database.redis import get_redis
from app.models.user import User
from app.schemas.user import UserCreate, UserList, UserLogin, UserResponse, UserUpdate
from app.utils.security import create_access_token, hash_password, verify_password

router = APIRouter(prefix="/users", tags=["Users"])
CACHE_TTL_SECONDS = 300


def _normalize_updates(updates: dict) -> dict:
    normalized = dict(updates)

    if "email" in normalized:
        if normalized["email"] is None:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="Email cannot be null",
            )
        normalized["email"] = normalized["email"].strip().lower()

    if "username" in normalized:
        if normalized["username"] is None:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="Username cannot be null",
            )
        normalized["username"] = normalized["username"].strip().lower()

    if "full_name" in normalized and normalized["full_name"] is not None:
        normalized["full_name"] = normalized["full_name"].strip()

    return normalized


@router.post("/")
def create_user(payload: UserCreate, db: Session = Depends(get_db)):
    normalize_email = payload.email.strip().lower()

    # existing_user = db.execute(
    #     select(User).where(User.email == normalize_email)
    # ).scalar_one_or_none()

    existing_user = db.scalar(
        select(User).where(
            (User.email == normalize_email) | (User.username == payload.username)
        )
    )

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
def get_user_profile(
    user_id: int, db: Session = Depends(get_db), cache: redis.Redis = Depends(get_redis)
) -> User:
    cache_key = f"user:{user_id}"

    cached = cache.get(cache_key)
    if cached is not None:
        return UserResponse.model_validate_json(cached)

    user = db.execute(select(User).where(User.id == user_id)).scalar_one_or_none()

    if user is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found",
        )

    response_data = UserResponse.model_validate(user)
    cache.setex(cache_key, CACHE_TTL_SECONDS, response_data.model_dump_json())

    return response_data


@router.patch("/{user_id}", response_model=UserResponse)
def update_user_partially(
    user_id: int,
    payload: UserUpdate,
    db: Session = Depends(get_db),
    cache: redis.Redis = Depends(get_redis),
) -> User:
    user = db.get(User, user_id)
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found",
        )

    updates = _normalize_updates(payload.model_dump(exclude_unset=True))
    if not updates:
        return user

    conflict_filters = []
    if "email" in updates:
        conflict_filters.append(User.email == updates["email"])
    if "username" in updates:
        conflict_filters.append(User.username == updates["username"])

    if conflict_filters:
        duplicate = db.execute(
            select(User).where(
                User.id != user_id,
                or_(*conflict_filters),
            )
        ).scalar_one_or_none()
        if duplicate is not None:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Email or username already registered",
            )

    for field, value in updates.items():
        setattr(user, field, value)
    try:
        db.commit()
        db.refresh(user)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A user with this email already exists",
        )

    cache.delete(f"user:{user_id}")
    return user


@router.post("/login")
def login(data: UserLogin, db: Session = Depends(get_db)):

    user = db.scalar(select(User).where(User.email == data.email))

    if not user or not verify_password(data.password, user.hashed_password):
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    if not user.is_active:
        raise HTTPException(status_code=403, detail="Account is inactive")

    access_token = create_access_token(data={"sub": str(user.id)})

    return {"access_token": access_token, "token_type": "bearer"}
