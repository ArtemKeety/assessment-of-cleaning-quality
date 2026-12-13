import asyncpg
from fastapi_babel import _
from fastapi import UploadFile
from dataclasses import dataclass
from internal.middleware import CustomHTTPException
from internal.shemas import Flat, FullFlat, Pagination


@dataclass(slots=True, frozen=True, init=True)
class FlatRepo:
    conn: asyncpg.Connection


    async def add_flat(self, name: str, user_id: int, preview: UploadFile) -> int:
        if res := await self.conn.fetchval(
            "INSERT INTO flat (name, user_id, preview) VALUES ($1, $2, $3) RETURNING id",
                name, user_id, preview.filename
        ):
            return res
        raise CustomHTTPException(status_code=501, detail=_("Error adding flat"))


    async def add_flat_photo(self, photos: list[UploadFile], flat_id: int) -> None:
        await self.conn.execute(
            """
            INSERT INTO photo (path, flat_id)
            SELECT path, $2
            FROM unnest($1::text[]) AS path
            """,
            [photo.filename for photo in photos],
            flat_id,
        )


    async def delete(self, flat_id: int) -> None:
        await self.conn.fetchval(
            "DELETE FROM flat WHERE id = $1 RETURNING id",
                flat_id
        )


    async def all(self, user_id: int, pages: Pagination) -> list[Flat]:
        if res := await self.conn.fetch(
            "SELECT id, name, preview FROM flat WHERE user_id = $1 LIMIT $2 OFFSET $3",
            user_id, pages.volume, pages.offset
        ):
            return [Flat(**obj) for obj in res]
        return []

    async def get_id(self, flat_id: int) -> list[FullFlat]:
        if res := await self.conn.fetch(
            """
                select p.id, p.path
                from flat f
                join photo p on f.id = p.flat_id
                where f.id = $1
            """,
            flat_id,
        ):
            return [FullFlat(**obj) for obj in res]
        raise CustomHTTPException(status_code=404, detail=_("Flat data not found"))


    async def count(self, user_id: int) -> int:
        return await self.conn.fetchval("select count(*) from flat where user_id = $1", user_id)


    async def lock(self, key: int) -> None:
        await self.conn.execute('select pg_advisory_xact_lock($1)', key)