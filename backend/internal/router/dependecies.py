from typing import Annotated
from configuration import FILE_SIZE
from database import PostgresSession
from fastapi import Depends, UploadFile
from internal.service import Service, IService
from internal.middleware import ValidateFiles, get_header_data
from internal.repository import Repository, IRepository, TxManager



async def layer(session: PostgresSession) -> IService:
    repo: IRepository = Repository(session)
    tx: TxManager = TxManager(session)
    service: IService = Service(repo, tx)
    return service

LayerDep = Annotated[IService, Depends(layer)]

UserAgent = Annotated[str, Depends(get_header_data)]

Photos = Annotated[list[UploadFile], Depends(ValidateFiles(10, FILE_SIZE, ".jpg", ".png"))]

