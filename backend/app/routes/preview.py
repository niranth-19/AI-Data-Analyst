from fastapi import APIRouter
from app.storage.dataset_store import get_dataset
from app.services.preview_service import (
    get_head,
    get_tail,
    get_sample,
    get_dataset_info
)

router = APIRouter(
    prefix="/preview",
    tags=["Data Preview"]
)


@router.post("/head")
async def preview_head(dataset_id: str):

    df = get_dataset(dataset_id)

    if df is None:
        return {
            "success": False,
            "message": "Dataset not found."
        }

    return get_head(df)


@router.post("/tail")
async def preview_tail(dataset_id: str):

    df = get_dataset(dataset_id)

    if df is None:
        return {
            "success": False,
            "message": "Dataset not found."
        }

    return get_tail(df)


@router.post("/sample")
async def preview_sample(dataset_id: str):

    df = get_dataset(dataset_id)

    if df is None:
        return {
            "success": False,
            "message": "Dataset not found."
        }

    return get_sample(df)


@router.post("/info")
async def preview_info(dataset_id: str):

    df = get_dataset(dataset_id)

    if df is None:
        return {
            "success": False,
            "message": "Dataset not found."
        }

    return get_dataset_info(df)