"""Auditable trial eligibility resets. Claim history is never deleted."""
from __future__ import annotations

from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from app.database import repositories as repo
from app.database.models import Customer, TrialHistory


class TrialService:
    def __init__(self, session_factory: async_sessionmaker[AsyncSession]):
        self._sf = session_factory

    async def reset_user(self, telegram_user_id: int, actor_id: int, note: str = "Admin reset") -> bool:
        async with self._sf() as session, session.begin():
            customer = await repo.get_customer(session, telegram_user_id)
            if customer is None or customer.trial_used_at is None:
                return False
            customer.trial_used_at = None
            session.add(TrialHistory(telegram_user_id=telegram_user_id, event_type="reset_user", actor_id=actor_id, note=note[:200]))
            await repo.audit(session, actor_id, "trial_reset_user", str(telegram_user_id))
            return True

    async def reset_all(self, actor_id: int) -> int:
        async with self._sf() as session, session.begin():
            ids = list((await session.execute(select(Customer.telegram_id).where(Customer.trial_used_at.is_not(None)))).scalars())
            for uid in ids:
                session.add(TrialHistory(telegram_user_id=uid, event_type="reset_all", actor_id=actor_id, note="Global trial reset"))
            await session.execute(update(Customer).where(Customer.trial_used_at.is_not(None)).values(trial_used_at=None))
            await repo.audit(session, actor_id, "trial_reset_all", f"affected={len(ids)}")
            return len(ids)

    async def history(self, limit: int = 15) -> list[TrialHistory]:
        async with self._sf() as session:
            stmt = select(TrialHistory).order_by(TrialHistory.id.desc()).limit(limit)
            return list((await session.execute(stmt)).scalars())
