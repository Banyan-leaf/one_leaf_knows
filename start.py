import asyncio
from hypercorn.config import Config
from hypercorn.asyncio import serve
from system.presentation.main import app
from system.storage.database import init_databases

async def main():
    init_databases()
    config = Config()
    config.bind = ["0.0.0.0:8000"]
    await serve(app, config)

if __name__ == "__main__":
    asyncio.run(main())