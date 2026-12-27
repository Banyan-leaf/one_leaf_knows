from fastapi import APIRouter

router = APIRouter()

@router.get("/api/v2/health")
def health():
    return {"status": "ok"}