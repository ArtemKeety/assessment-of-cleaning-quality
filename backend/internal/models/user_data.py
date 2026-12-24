from typing import TypedDict, NotRequired


class UserData(TypedDict):
    id: int
    agent: str
    session: NotRequired[str]