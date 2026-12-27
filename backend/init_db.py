
import asyncio

from backend.app.core.database import Base, engine

# Import models so SQLAlchemy registers them
from backend.app.models import User, Match, BallEvent

async def create_tables():
    async with engine.begin() as connection:
        await connection.run_sync(Base.metadata.create_all)

    print("DATABASE TABLES CREATED SUCCESSFULLY!")

    await engine.dispose()


if __name__ == "__main__":
    asyncio.run(create_tables())
