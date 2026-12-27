
import asyncio

from sqlalchemy import text
from backend.app.core.database import engine


async def test_connection():
    try:
        async with engine.connect() as connection:
            result = await connection.execute(
                text("SELECT version()")
            )
            print("DATABASE CONNECTED SUCCESSFULLY!")
            print(result.scalar())

    except Exception as error:
        print("DATABASE CONNECTION FAILED!")
        print(error)

    finally:
        await engine.dispose()


if __name__ == "__main__":
    asyncio.run(test_connection())

