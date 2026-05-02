import pytest
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from app.models import Base
from app.repository import RoiRepository
from app.schemas import RoiCreate


@pytest.mark.asyncio
async def test_repository_creates_and_lists_roi() -> None:
    engine = create_async_engine("sqlite+aiosqlite:///:memory:")
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    session_factory = async_sessionmaker(engine, expire_on_commit=False)
    async with session_factory() as session:
        repository = RoiRepository(session)
        created = await repository.create(
            RoiCreate(
                frame_id="frame-1",
                timestamp_ms=123,
                x=1,
                y=2,
                width=30,
                height=40,
                confidence=0.8,
                detector="test",
            )
        )

        rows = await repository.list_recent()

    await engine.dispose()

    assert created.id == 1
    assert len(rows) == 1
    assert rows[0].frame_id == "frame-1"
