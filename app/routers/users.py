from fastapi import APIRouter
from app.schemas.user import UserRequest,UserResponse,UserList

router = APIRouter(
    prefix="/users",
    tags=["Users"]
)

users = [
    {
    "email":"as@gmails.com",
    "password":"asim123"
    },
]

@router.post("/")
def create_user(request: UserRequest):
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
    