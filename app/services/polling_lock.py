"""PostgreSQL session advisory lock: only one process may poll a bot token."""
from __future__ import annotations

import hashlib
import logging

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncConnection, AsyncEngine

log = logging.getLogger(__name__)


class PollingLock:
    def __init__(self, connection: AsyncConnection, lock_key: int):
        self._connection = connection
        self._lock_key = lock_key
        self._released = False

    @classmethod
    async def acquire(cls, engine: AsyncEngine, bot_token: str) -> "PollingLock | None":
        """Acquire a stable token-specific lock; return None for non-PostgreSQL dev DBs."""
        if engine.dialect.name != "postgresql":
            log.warning("PostgreSQL advisory polling lock is unavailable for this database dialect")
            return None
        key = int.from_bytes(hashlib.sha256(bot_token.encode("utf-8")).digest()[:8], "big", signed=True)
        conn = await engine.connect()
        try:
            acquired = bool((await conn.execute(
                text("SELECT pg_try_advisory_lock(:lock_key)"), {"lock_key": key}
            )).scalar_one())
            await conn.commit()
            if not acquired:
                raise RuntimeError("Another process already holds the polling lock for this BOT_TOKEN")
            return cls(conn, key)
        except Exception:
            await conn.close()
            raise

    async def release(self) -> None:
        if self._released:
            return
        try:
            await self._connection.execute(
                text("SELECT pg_advisory_unlock(:lock_key)"), {"lock_key": self._lock_key}
            )
            await self._connection.commit()
        finally:
            self._released = True
            await self._connection.close()
