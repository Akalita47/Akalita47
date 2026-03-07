from __future__ import annotations

import asyncio
import logging

from scraper.ingestion_engine import IngestionEngine


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s - %(message)s",
)


async def main() -> None:
    engine = IngestionEngine()
    await engine.run_forever()


if __name__ == "__main__":
    asyncio.run(main())
