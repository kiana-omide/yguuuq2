"""Wallet top-up by card-to-card transfer with admin receipt review, and wallet payment for plans."""
from __future__ import annotations

import logging

from aiogram import Bot, F, Router
from aiogram.filters import Command, StateFilter
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, InlineKeyboardButton as B, InlineKeyboardMarkup as M, Message
from sqlalchemy import select, update
from sqlalchemy.exc import IntegrityError

from app.bot.helpers import show
from app.bot.middlewares.admin_guard import AdminGuard
from app.bot.states.customer_states import Topup as TopupState
from app.bot.states.admin_states import AdminInput
from app.context import AppContext
from app.database import repositories as repo
from app.database.models import Topup
from app.services import settings_service as cfg
from app.services import wallet_service
from app.services.order_service import OrderError
from app.utils.formatters import esc
from app.utils.security import is_admin
from app.utils.usernames import new_public_order_id
from app.utils.validators import parse_positive_int

log = logging.getLogger(__name__)
router = Router(name="wallet")
admin_router = Router(name="wallet_admin")
admin_router.message.middleware(AdminGuard())
admin_router.callback_query.middleware(AdminGuard())


async def begin_topup(event: Message, ctx: AppContext, state: FSMContext) -> None:
    async with ctx.session_factory() as s:
        card, holder = await cfg.get(s, "card_number"), await cfg.get(s, "card_holder")
        lo, hi = await cfg.get_int(s, "topup_min_toman", 50000), await cfg.get_int(s, "topup_max_toman", 5000000)
    if not card or not holder:
        return await event.answer("💳 افزایش موجودی هنوز توسط مدیر فعال نشده است.")
    await state.set_state(TopupState.amount)
    await event.answer(f"💳 <b>افزایش موجودی</b>\nمبلغ مورد نظر را به <b>تومان</b> بفرستید (بین {lo:,} و {hi:,}).\nبرای انصراف /cancel", parse_mode="HTML")


@router.message(Command("topup"))
async def cmd_topup(message: Message, ctx: AppContext, state: FSMContext) -> None:
    await state.clear()
    await begin_topup(message, ctx, state)


@router.callback_query(F.data == "topup:start")
async def topup_cb(cb: CallbackQuery, ctx: AppContext, state: FSMContext) -> None:
    await begin_topup(cb.message, ctx, state)
    await cb.answer()


@router.message(StateFilter(TopupState.amount), F.text)
async def topup_amount(message: Message, ctx: AppContext, state: FSMContext) -> None:
    amount = parse_positive_int(message.text)
    async with ctx.session_factory() as s:
        lo, hi = await cfg.get_int(s, "topup_min_toman", 50000), await cfg.get_int(s, "topup_max_toman", 5000000)
        card, holder = await cfg.get(s, "card_number"), await cfg.get(s, "card_holder")
    if amount is None or not lo <= amount <= hi:
        return await message.answer(f"مبلغ باید عددی بین {lo:,} و {hi:,} تومان باشد.")
    async with ctx.session_factory() as s, s.begin():
        t = Topup(public_id=new_public_order_id(), telegram_user_id=message.from_user.id, amount_toman=amount)
        s.add(t)
        await s.flush()
        tid = t.id
    await state.set_state(TopupState.receipt)
    await state.update_data(topup_id=tid)
    await message.answer(f"💳 مبلغ <b>{amount:,}</b> تومان را به کارت زیر واریز کنید:\n\n<code>{esc(card)}</code>\nبه نام: {esc(holder)}\n\n"
                         "سپس <b>عکس رسید</b> را همین‌جا بفرستید. (انصراف: /cancel)", parse_mode="HTML")


@router.message(StateFilter(TopupState.receipt), F.photo)
async def topup_receipt(message: Message, ctx: AppContext, state: FSMContext, bot: Bot) -> None:
    tid = (await state.get_data()).get("topup_id")
    photo = message.photo[-1]
    file_id, unique_id = photo.file_id, photo.file_unique_id
    async with ctx.session_factory() as s, s.begin():
        res = await s.execute(update(Topup).where(Topup.id == tid, Topup.telegram_user_id == message.from_user.id,
                                                  Topup.status == "awaiting_receipt").values(
                                                      status="awaiting_review", receipt_file_id=file_id,
                                                      duplicate_receipt=False))
        if res.rowcount == 1:
            t = await s.get(Topup, tid)
            try:
                # The unique index makes duplicate detection safe even if two receipts
                # with the same Telegram file_unique_id arrive concurrently.
                async with s.begin_nested():
                    t.receipt_file_unique_id = unique_id
                    await s.flush()
                duplicate = False
            except IntegrityError:
                t.receipt_file_unique_id = None
                t.duplicate_receipt = True
                await s.flush()
                duplicate = True
        else:
            t, duplicate = None, False
    await state.clear()
    if res.rowcount != 1 or t is None:
        return await message.answer("این درخواست دیگر معتبر نیست.")
    user_notice = "✅ رسید شما ثبت شد و پس از بررسی مدیر، نتیجه اعلام می‌شود."
    if duplicate:
        user_notice += "\n⚠️ این تصویر قبلاً در یک درخواست دیگر ثبت شده و برای بررسی بیشتر علامت‌گذاری شد."
    await message.answer(user_notice)
    duplicate_note = "\n⚠️ هشدار: file_unique_id این تصویر قبلاً ثبت شده است." if duplicate else ""
    caption = f"💳 رسید جدید\nکاربر: <code>{t.telegram_user_id}</code>\nمبلغ: {t.amount_toman:,} تومان\nشناسه: <code>{t.public_id}</code>{duplicate_note}"
    kb = M(inline_keyboard=[[B(text="✅ تأیید", callback_data=f"top:ok:{t.id}"), B(text="❌ رد", callback_data=f"top:no:{t.id}")]])
    for aid in ctx.settings.admin_ids:
        try:
            await bot.send_photo(aid, file_id, caption=caption, parse_mode="HTML", reply_markup=kb)
        except Exception:
            log.warning("could not forward receipt to admin %s", aid)


@router.message(StateFilter(TopupState.receipt))
async def topup_receipt_wrong(message: Message) -> None:
    await message.answer("لطفاً «عکس» رسید را بفرستید (یا /cancel).")


@admin_router.callback_query(F.data.regexp(r"^top:(ok|no):\d+$"))
async def review(cb: CallbackQuery, ctx: AppContext, bot: Bot, state: FSMContext) -> None:
    _, verdict, tid_raw = cb.data.split(":")
    tid = int(tid_raw)
    if verdict == "no":
        await state.set_state(AdminInput.topup_reject_reason)
        await state.update_data(reject_topup_id=tid)
        await cb.answer()
        return await cb.message.answer("✍️ دلیل رد این رسید را بنویسید. بدون ثبت دلیل، درخواست رد نمی‌شود.")

    async with ctx.session_factory() as s, s.begin():
        res = await s.execute(update(Topup).where(Topup.id == tid, Topup.status == "awaiting_review")
                              .values(status="approved", reviewed_by=cb.from_user.id, reviewed_at=repo.utcnow(), rejection_reason=None))
        if res.rowcount != 1:
            return await cb.answer("این رسید قبلاً بررسی شده است.", show_alert=True)
        t = await s.get(Topup, tid)
        wallet_result = await wallet_service.apply(s, t.telegram_user_id, int(t.amount_toman), "topup", f"topup:{t.id}", reference=t.public_id)
        if wallet_result.status not in ("ok", "duplicate"):
            raise RuntimeError("top-up wallet credit failed after approval state transition")
        await repo.audit(s, cb.from_user.id, "topup_approved", f"{t.public_id} amount={t.amount_toman} duplicate_receipt={t.duplicate_receipt}")
        uid, amount, balance, public_id = t.telegram_user_id, t.amount_toman, wallet_result.balance, t.public_id
    try:
        cap = (cb.message.caption or "") + "\n\n✅ تأیید شد"
        await cb.message.edit_caption(caption=cap, reply_markup=None)
    except Exception:
        log.warning("could not update approved top-up review message id=%s", tid)
    try:
        await bot.send_message(uid, f"💰 درخواست افزایش موجودی {esc(public_id)} تأیید شد.\nمبلغ واریزی: {amount:,} تومان\nموجودی فعلی: {balance:,} تومان\n✅ مبلغ به کیف پول شما اضافه شد.", parse_mode="HTML")
    except Exception:
        log.warning("could not notify customer about approved top-up id=%s", tid)
    await cb.answer("رسید تأیید شد و کیف پول شارژ شد ✅")


@admin_router.message(StateFilter(AdminInput.topup_reject_reason), F.text)
async def reject_with_reason(message: Message, ctx: AppContext, state: FSMContext) -> None:
    reason = message.text.strip()
    if not reason or len(reason) > 500:
        return await message.answer("دلیل رد باید بین ۱ تا ۵۰۰ نویسه باشد.")
    tid = int((await state.get_data()).get("reject_topup_id", 0))
    async with ctx.session_factory() as s, s.begin():
        res = await s.execute(update(Topup).where(Topup.id == tid, Topup.status == "awaiting_review")
                              .values(status="rejected", reviewed_by=message.from_user.id, reviewed_at=repo.utcnow(), rejection_reason=reason))
        if res.rowcount != 1:
            await state.clear()
            return await message.answer("این رسید دیگر در انتظار بررسی نیست یا قبلاً بررسی شده است.")
        t = await s.get(Topup, tid)
        await repo.audit(s, message.from_user.id, "topup_rejected", f"{t.public_id} reason={reason[:250]}")
        uid, public_id, amount = t.telegram_user_id, t.public_id, t.amount_toman
    await state.clear()
    await message.answer(f"❌ درخواست {esc(public_id)} رد شد. کیف پول شارژ نشد.", parse_mode="HTML")
    try:
        await message.bot.send_message(uid, f"❌ رسید شما رد شد.\nشناسه درخواست: <code>{esc(public_id)}</code>\nمبلغ: {amount:,} تومان\nدلیل رد: {esc(reason)}\nلطفاً اطلاعات را بررسی کنید و در صورت نیاز درخواست جدیدی با رسید خوانا ارسال نمایید.", parse_mode="HTML")
    except Exception:
        log.warning("could not notify customer about rejected top-up id=%s", tid)


# ---------------- pay a plan from the wallet ----------------
@router.callback_query(F.data.regexp(r"^wpay:\d+$"))
async def wallet_pay_ask(cb: CallbackQuery, ctx: AppContext) -> None:
    pid = int(cb.data.split(":")[1])
    async with ctx.session_factory() as s:
        plan = await repo.get_plan(s, pid)
        bal = await wallet_service.get_balance(s, cb.from_user.id)
    if plan is None or not plan.price_toman:
        return await cb.answer("پرداخت با کیف پول برای این پلن فعال نیست.", show_alert=True)
    if bal < plan.price_toman:
        return await cb.answer(f"موجودی کافی نیست. موجودی شما {bal:,} و قیمت {plan.price_toman:,} تومان است.", show_alert=True)
    await show(cb, f"💰 مبلغ <b>{plan.price_toman:,}</b> تومان از کیف پول شما کسر می‌شود. تأیید می‌کنید؟",
               M(inline_keyboard=[[B(text="✅ تأیید پرداخت", callback_data=f"wpay_ok:{pid}"), B(text="❌ انصراف", callback_data=f"plan:{pid}")]]))


@router.callback_query(F.data.regexp(r"^wpay_ok:\d+$"))
async def wallet_pay(cb: CallbackQuery, ctx: AppContext) -> None:
    pid = int(cb.data.split(":")[1])
    try:
        order = await ctx.orders.pay_with_wallet(cb.from_user.id, pid, bypass_sales_gate=is_admin(cb.from_user.id, ctx.settings.admin_ids))
    except OrderError as exc:
        return await cb.answer(str(exc), show_alert=True)
    await cb.answer("✅ پرداخت انجام شد")
    await cb.message.answer("⏳ در حال ساخت سرویس شما…")
    await ctx.subscriptions.provision_order(order.id)
