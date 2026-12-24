from .user import UserService
from .flat import FlatService
from .report import ReportService
from internal.repository import IRepository, TxManager
from .interface_service import IFlatService, IUserService, IReportService, IService


class Service(IService):
    __slots__ = ('User', 'Flat', 'Report')

    def __init__(self, repo: IRepository, tx: TxManager):
        self.User: IUserService = UserService(repository=repo, Tx=tx)
        self.Flat: IFlatService = FlatService(repository=repo, Tx=tx)
        self.Report: IReportService = ReportService(repository=repo, Tx=tx)