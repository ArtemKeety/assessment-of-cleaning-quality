from datetime import timedelta

from internal.shemas import Pagination
from .dependecies import LayerDep, Photos
from internal.shemas import Report, ReportPath
from fastapi.responses import StreamingResponse
from fastapi import APIRouter, Form, Request, Query, Depends
from internal.middleware import user_identy, UserIdenty, CustomRateLimit


router = APIRouter(prefix="/api/v1")


@router.post(
    "/add",
    response_model=Report,
    dependencies=[Depends(CustomRateLimit(1, timedelta(minutes=3), uniq_prefix="report"))],
    summary="Add report",
    description="Create a cleaning quality report for a flat",
)
async def add(
        photos: Photos,
        service: LayerDep,
        flat_id: int = Form(),
):
    return await service.Report.add(flat_id, photos)


@router.get(
    "/all",
    response_model=list[Report],
    summary="List reports",
    description="Get all reports for the current user",
)
async def reports(user_data: UserIdenty, service: LayerDep, pages: Pagination = Query()):
    return await service.Report.get_reports(user_data.get("user_id"), pages)


@router.get(
    "/flat/{flat_id}",
    response_model=list[Report],
    summary="List reports by flat",
    description="Get all reports for a specific flat",
    dependencies=[Depends(user_identy)],
)
async def get_an_flat(flat_id: int, service: LayerDep, pages: Pagination = Query()):
    return await service.Report.get_an_flat(flat_id, pages)


@router.get(
    '/{report_id}',
    response_model=list[ReportPath],
    summary="Get report details",
    description="Show full report content by id",
)
async def current_report(report_id: int, service: LayerDep):
    return await service.Report.get_current(report_id)


@router.get(
    '/task/{report_id}',
    response_class=StreamingResponse,
    summary="Report processing progress",
    description="SSE stream with AI processing progress for a report",
)
async def task(report_id: int, request: Request, service: LayerDep):
    return StreamingResponse(service.Report.task(report_id, request), media_type="text/event-stream")


@router.delete(
    '/{report_id}',
    response_model=None,
    dependencies=[Depends(user_identy)],
    status_code=204,
    summary="Delete report",
    description="Delete a report by id",
)
async def del_report(report_id: int, service: LayerDep):
    return await service.Report.delete_report(report_id)
