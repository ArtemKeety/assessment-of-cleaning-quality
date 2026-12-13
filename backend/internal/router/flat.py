from typing import Any
from datetime import timedelta

from .dependecies import LayerDep, Photos
from fastapi import APIRouter, Form, Query, Depends
from internal.shemas import Flat, FullFlat, Pagination
from internal.middleware import user_identy, UserIdenty, CustomRateLimit


router = APIRouter(prefix="/api/v1")


@router.post(
    "/add",
    response_model=Flat,
    summary="Add flat",
    description="Create a flat with preview and photo gallery",
)
async def add_flat(
        photos: Photos,
        service: LayerDep,
        user_data: dict[str, Any] = Depends(CustomRateLimit(2, timedelta(minutes=1), uniq_prefix="flat")),
        name: str = Form(),
):
    return await service.Flat.add(name, user_data.get('user_id'), photos)


@router.get(
    '/all',
    response_model=list[Flat],
    summary="List flats",
    description="Get paginated list of flats for the current user",
)
async def get_flats(user_data: UserIdenty, service: LayerDep, pages: Pagination = Query()):
    return await service.Flat.all(user_data.get('user_id'), pages)


@router.get(
    '/{flat_id}',
    response_model=list[FullFlat],
    summary="Get flat photos",
    description="Get all photos for a flat by id",
)
async def get_id(flat_id: int, service: LayerDep):
    return await service.Flat.get_id(flat_id)


@router.delete(
    '/{flat_id}',
    response_model=None,
    dependencies=[Depends(user_identy)],
    status_code=204,
    summary="Delete flat",
    description="Delete a flat by id",
)
async def delete(flat_id: int, service: LayerDep):
    return await service.Flat.delete(flat_id)
