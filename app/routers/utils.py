from fastapi import APIRouter

router = APIRouter(
    prefix="/utils",
    tags=["Home"]
)

@router.get("/health")
def health_check():
    return {"status":"healthy"}
