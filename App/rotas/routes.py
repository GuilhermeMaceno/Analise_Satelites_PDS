from fastapi import APIRouter

router = APIRouter(
    prefix = "/terrenos"
)

@router.get("/")
async def get_terrenos():
    return {"message": "Lista de terrenos"}