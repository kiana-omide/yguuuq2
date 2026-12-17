"""Data access helpers. All statements are parameterized through SQLAlchemy."""
from __future__ import annotations

from datetime import datetime, timedelta, timezone

from sqlalchemy import func, or_, select, update
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.database.models import (
    Administrator, Customer, Order, OrderStatus, PaymentEvent, Plan, Setting, Subscription, TrialHistory,
)
from app.utils.usernames import new_public_order_id
from app.utils.validators import make_invoice_payload

STALE_LOCK = timedelta(minutes=10)


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


# ---------- customers / admins ----------
async def upsert_customer(session: AsyncSession, telegram_id: int, username: str | None, first_name: str | None) -> Customer:
    row = (await session.execute(select(Customer).where(Customer.telegram_id == telegram_id))).scalar_one_or_none()
    if row is None:
        row = Customer(telegram_id=telegram_id, username=username, first_name=first_name, last_activity_at=utcnow())
        session.add(row)
    else:
        row.username, row.first_name = username, first_name
        row.last_activity_at = utcnow()
    await session.flush()
    return row


async def sync_admins(session: AsyncSession, admin_ids: tuple[int, ...]) -> None:
    existing = set((await session.execute(select(Administrator.telegram_id))).scalars())
    for tid in admin_ids:
        if tid not in existing:
            session.add(Administrator(telegram_id=tid))


async def is_customer_restricted(session: AsyncSession, customer: Customer | None) -> bool:
    """Return current restriction state and automatically clear expired temporary bans."""
    if customer is None or not customer.is_banned:
        return False
    until = customer.ban_until
    if until is not None:
        # SQLite may return naive datetimes even for timezone=True columns.
        if until.tzinfo is None:
            until = until.replace(tzinfo=timezone.utc)
        if until <= utcnow():
            old_reason = customer.ban_reason
            customer.is_banned = False
            customer.ban_until = None
            customer.ban_reason = None
            await audit(session, 0, "customer_restriction_expired",
                        f"telegram_id={customer.telegram_id} reason={old_reason or ''}"[:500])
            await session.flush()
            return False
    return True


async def touch_customer_activity(session: AsyncSession, telegram_id: int, *, min_interval_seconds: int = 60) -> None:
    """Persist last activity at most once per minute per customer."""
    now = utcnow()
    cutoff = now - timedelta(seconds=max(1, min_interval_seconds))
    await session.execute(
        update(Customer)
        .where(Customer.telegram_id == telegram_id, or_(Customer.last_activity_at.is_(None), Customer.last_activity_at < cutoff))
        .values(last_activity_at=now)
    )


async def find_customers_by_username(session: AsyncSession, username: str, limit: int = 2) -> list[Customer]:
    value = username.strip().lstrip("@").lower()
    if not value:
        return []
    stmt = select(Customer).where(func.lower(Customer.username) == value).order_by(Customer.id.desc()).limit(limit)
    return list((await session.execute(stmt)).scalars())


# ---------- settings ----------
async def get_setting(session: AsyncSession, key: str, default: str | None = None) -> str | None:
    row = (await session.execute(select(Setting).where(Setting.key == key))).scalar_one_or_none()
    return row.value if row is not None and row.value is not None else default


async def get_settings(session: AsyncSession) -> dict[str, str]:
    rows = (await session.execute(select(Setting))).scalars().all()
    return {r.key: (r.value or "") for r in rows}


async def set_setting(session: AsyncSession, key: str, value: str | None) -> None:
    row = (await session.execute(select(Setting).where(Setting.key == key))).scalar_one_or_none()
    if row is None:
        session.add(Setting(key=key, value=value))
    else:
        row.value = value
    await session.flush()


# ---------- plans ----------
async def list_plans(session: AsyncSession, active_only: bool = False) -> list[Plan]:
    stmt = select(Plan).order_by(Plan.price_stars, Plan.id)
    if active_only:
        stmt = stmt.where(Plan.is_active.is_(True))
    return list((await session.execute(stmt)).scalars())


async def get_plan(session: AsyncSession, plan_id: int) -> Plan | None:
    return await session.get(Plan, plan_id)


async def create_plan(session: AsyncSession, **fields) -> Plan:
    plan = Plan(**fields)
    session.add(plan)
    await session.flush()
    return plan


async def delete_plan(session: AsyncSession, plan_id: int) -> bool:
    plan = await session.get(Plan, plan_id)
    if plan is None:
        return False
    await session.delete(plan)
    await session.flush()
    return True


def plan_snapshot(plan: Plan) -> dict:
    return {
        "name": plan.name,
        "traffic_gb": plan.traffic_gb,
        "duration_days": plan.duration_days,
        "price_stars": plan.price_stars,
        "price_toman": plan.price_toman,
        "panel_group_ids": list(plan.panel_group_ids or []),
    }


# ---------- orders ----------
async def create_order(session: AsyncSession, telegram_user_id: int, plan: Plan, *, payment_method: str = "stars",
                       amount: int | None = None, currency: str = "XTR", eligible_amount_toman: int | None = None,
                       status: str = OrderStatus.PENDING, snapshot: dict | None = None, public_id: str | None = None) -> Order:
    for _ in range(5):
        pid = public_id or new_public_order_id()
        order = Order(
            public_order_id=pid,
            telegram_user_id=telegram_user_id,
            plan_id=plan.id,
            plan_snapshot=snapshot or plan_snapshot(plan),
            amount=plan.price_stars if amount is None else amount,
            currency=currency,
            invoice_payload=make_invoice_payload(pid),
            status=status,
            payment_method=payment_method,
            eligible_amount_toman=eligible_amount_toman,
        )
        try:
            async with session.begin_nested():
                session.add(order)
                await session.flush()
            return order
        except IntegrityError:
            continue
    raise RuntimeError("could not allocate a unique order id")


async def get_order(session: AsyncSession, order_id: int) -> Order | None:
    return await session.get(Order, order_id)


async def get_order_by_public_id(session: AsyncSession, public_id: str) -> Order | None:
    return (await session.execute(select(Order).where(Order.public_order_id == public_id.strip().lower()))).scalar_one_or_none()


async def list_orders(session: AsyncSession, *, user_id: int | None = None, limit: int = 10, offset: int = 0) -> list[Order]:
    stmt = select(Order).order_by(Order.id.desc()).limit(limit).offset(offset)
    if user_id is not None:
        stmt = stmt.where(Order.telegram_user_id == user_id)
    return list((await session.execute(stmt)).scalars().unique())


async def count_orders(session: AsyncSession, status: str | None = None) -> int:
    stmt = select(func.count(Order.id))
    if status:
        stmt = stmt.where(Order.status == status)
    return (await session.execute(stmt)).scalar_one()


async def claim_order_for_delivery(session: AsyncSession, order_id: int) -> bool:
    """Atomically move an order to 'processing'. Only one worker/handler can win."""
    now = utcnow()
    stmt = (
        update(Order)
        .where(
            Order.id == order_id,
            or_(
                Order.status.in_([OrderStatus.PAID, OrderStatus.DELIVERY_FAILED]),
                (Order.status == OrderStatus.PROCESSING) & (Order.locked_at < now - STALE_LOCK),
            ),
        )
        .values(status=OrderStatus.PROCESSING, locked_at=now, attempts=Order.attempts + 1)
    )
    result = await session.execute(stmt)
    await session.flush()
    return result.rowcount == 1


async def due_orders(session: AsyncSession, now: datetime, max_attempts: int, limit: int = 20) -> list[int]:
    stmt = (
        select(Order.id)
        .where(
            Order.attempts < max_attempts,
            or_(
                Order.status == OrderStatus.PAID,
                (Order.status == OrderStatus.DELIVERY_FAILED) & (or_(Order.next_retry_at.is_(None), Order.next_retry_at <= now)),
                (Order.status == OrderStatus.PROCESSING) & (Order.locked_at < now - STALE_LOCK),
            ),
        )
        .order_by(Order.id)
        .limit(limit)
    )
    return list((await session.execute(stmt)).scalars())


async def stale_pending_orders(session: AsyncSession, older_than: timedelta) -> list[Order]:
    cutoff = utcnow() - older_than
    stmt = select(Order).where(Order.status == OrderStatus.PENDING, Order.created_at < cutoff)
    return list((await session.execute(stmt)).scalars().unique())


# ---------- subscriptions ----------
async def get_subscription_for_order(session: AsyncSession, order_id: int) -> Subscription | None:
    return (await session.execute(select(Subscription).where(Subscription.order_id == order_id))).scalar_one_or_none()


async def list_user_subscriptions(session: AsyncSession, telegram_user_id: int, limit: int = 20) -> list[Subscription]:
    stmt = (
        select(Subscription)
        .where(Subscription.telegram_user_id == telegram_user_id)  # ownership enforced in the query
        .order_by(Subscription.id.desc())
        .limit(limit)
    )
    return list((await session.execute(stmt)).scalars().unique())


async def get_user_subscription(session: AsyncSession, sub_id: int, telegram_user_id: int) -> Subscription | None:
    stmt = select(Subscription).where(Subscription.id == sub_id, Subscription.telegram_user_id == telegram_user_id)
    return (await session.execute(stmt)).scalar_one_or_none()


async def unnotified_subscriptions(session: AsyncSession, limit: int = 20) -> list[Subscription]:
    stmt = select(Subscription).where(Subscription.notified_at.is_(None)).order_by(Subscription.id).limit(limit)
    return list((await session.execute(stmt)).scalars().unique())


# ---------- payment events ----------
async def record_payment_event(session: AsyncSession, charge_id: str, order_id: int | None, event_type: str) -> bool:
    """Returns False if this (charge id, event type) was already processed."""
    try:
        async with session.begin_nested():
            session.add(PaymentEvent(telegram_payment_charge_id=charge_id, order_id=order_id, event_type=event_type))
            await session.flush()
        return True
    except IntegrityError:
        return False


# ---------- stats ----------
async def sales_report(session: AsyncSession) -> dict:
    """Sales by Tehran calendar periods, keeping Toman and Stars separate.

    Gross includes paid orders later fully refunded; net excludes refunded orders.
    Stars are never converted to Toman without an explicitly configured rate.
    """
    from datetime import datetime, timezone
    from zoneinfo import ZoneInfo

    tehran = ZoneInfo("Asia/Tehran")
    local_now = datetime.now(tehran)
    today_start = local_now.replace(hour=0, minute=0, second=0, microsecond=0)
    week_start = today_start - timedelta(days=today_start.weekday())
    month_start = today_start.replace(day=1)
    starts = {
        "today": today_start,
        "7d": week_start,
        "30d": month_start,
        "all": None,
    }
    out: dict = {"by_status": {}, "revenue": {}}
    rows = (await session.execute(select(Order.status, func.count(Order.id)).group_by(Order.status))).all()
    out["by_status"] = {s: c for s, c in rows}
    gross_states = (OrderStatus.PAID, OrderStatus.PROCESSING, OrderStatus.DELIVERED,
                    OrderStatus.DELIVERY_FAILED, OrderStatus.REFUNDED)
    net_states = (OrderStatus.PAID, OrderStatus.PROCESSING, OrderStatus.DELIVERED,
                  OrderStatus.DELIVERY_FAILED)

    for label, local_start in starts.items():
        revenue: dict = {"gross": {}, "net": {}}
        for currency in ("IRT", "XTR"):
            base = [Order.paid_at.is_not(None), Order.currency == currency]
            if local_start is not None:
                cutoff = local_start.astimezone(timezone.utc)
                base.append(Order.paid_at >= cutoff)
            gross_total, gross_count = (await session.execute(
                select(func.coalesce(func.sum(Order.amount), 0), func.count(Order.id))
                .where(*base, Order.status.in_(gross_states))
            )).one()
            net_total, net_count = (await session.execute(
                select(func.coalesce(func.sum(Order.amount), 0), func.count(Order.id))
                .where(*base, Order.status.in_(net_states))
            )).one()
            revenue["gross"][currency] = (int(gross_total), int(gross_count))
            revenue["net"][currency] = (int(net_total), int(net_count))
        out["revenue"][label] = revenue
    return out


# ---------- customers (extended) ----------
from app.database.models import Customer as _Customer  # noqa: E402


async def get_customer(session: AsyncSession, telegram_id: int):
    return (await session.execute(select(_Customer).where(_Customer.telegram_id == telegram_id))).scalar_one_or_none()


async def count_customers(session: AsyncSession) -> int:
    return (await session.execute(select(func.count(_Customer.id)))).scalar_one()


async def audit(session: AsyncSession, actor_id: int, action: str, detail: str | None = None) -> None:
    from app.database.models import AuditLog
    session.add(AuditLog(actor_id=actor_id, action=action[:64], detail=(detail or "")[:500]))
    await session.flush()
