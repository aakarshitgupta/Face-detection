from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import RoiDetection
from app.schemas import RoiCreate


class RoiRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def create(self, roi: RoiCreate) -> RoiDetection:
        row = RoiDetection(**roi.model_dump())
        self.session.add(row)
        await self.session.commit()
        await self.session.refresh(row)
        return row

    async def list_recent(self, limit: int = 100) -> list[RoiDetection]:
        stmt = (
            select(RoiDetection)
            .order_by(RoiDetection.created_at.desc(), RoiDetection.id.desc())
            .limit(limit)
        )
        result = await self.session.execute(stmt)
        return list(result.scalars())

