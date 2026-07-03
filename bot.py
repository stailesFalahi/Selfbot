import asyncio
import logging
from datetime import datetime, timedelta
from typing import Dict, Optional

from telethon import TelegramClient, events, Button
from telethon.errors import (
    SessionPasswordNeededError,
    PhoneCodeInvalidError,
    PhoneCodeExpiredError
)

import database as db
import session_manager as sm
from config import API_ID, API_HASH, BOT_TOKEN, ADMINS, CHECK_INTERVAL
from assistant import AccountAssistant

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# ===== کلاینت ربات =====
bot = TelegramClient("bot_session_final8", API_ID, API_HASH)

# ===== دیکشنری نگهداری نمونه‌های دستیار =====
assistants: Dict[str, AccountAssistant] = {}

# ===== وضعیت کاربران (ادمین‌ها) =====
user_states: Dict[int, Dict] = {}
STATE_NONE = "none"
STATE_WAITING_PHONE = "waiting_phone"
STATE_WAITING_CODE = "waiting_code"
STATE_WAITING_2FA = "waiting_2fa"

def get_state(user_id: int) -> Dict:
    if user_id not in user_states:
        user_states[user_id] = {"state": STATE_NONE, "data": {}}
    return user_states[user_id]

def set_state(user_id: int, state: str, data: Optional[Dict] = None):
    state_data = get_state(user_id)
    state_data["state"] = state
    if data:
        state_data["data"].update(data)
    else:
        state_data["data"] = {}
    user_states[user_id] = state_data

def clear_state(user_id: int):
    if user_id in user_states:
        del user_states[user_id]

# ===== منوها =====
def main_menu_buttons():
    return [
        [Button.inline("➕ افزودن اکانت", b"add_account")],
        [Button.inline("📋 لیست اکانت‌ها", b"list_accounts")],
        [Button.inline("📊 آمار", b"stats")],
        [Button.inline("🔄 انتخاب اشتراک", b"select_subscription")],
        [Button.inline("❌ حذف اکانت", b"remove_account")],
    ]

def is_admin(user_id: int) -> bool:
    return user_id in ADMINS

# ===== ثبت هندلرهای ربات =====
def register_bot_handlers():
    @bot.on(events.NewMessage(pattern="/start"))
    async def start_handler(event: events.NewMessage.Event):
        user_id = event.sender_id
        if not is_admin(user_id):
            await event.respond("⛔ شما دسترسی به این ربات ندارید.")
            return
        clear_state(user_id)
        await event.respond(
            "👋 به پنل مدیریت اکانت‌های تلگرام خوش آمدید.",
            buttons=main_menu_buttons()
        )

    @bot.on(events.CallbackQuery)
    async def callback_handler(event: events.CallbackQuery.Event):
        user_id = event.sender_id
        if not is_admin(user_id):
            await event.answer("دسترسی ندارید.", alert=True)
            return

        data = event.data.decode()

        if data == "add_account":
            await event.answer("لطفاً شماره تلفن را وارد کنید.")
            set_state(user_id, STATE_WAITING_PHONE)
            await event.edit("📱 شماره تلفن را به فرمت بین‌المللی وارد کنید:\nمثال: +989123456789")
            return

        elif data == "list_accounts":
            await show_accounts(event, user_id)
            return

        elif data == "stats":
            await show_stats(event, user_id)
            return

        elif data == "select_subscription":
            await show_accounts_for_subscription(event, user_id)
            return

        elif data == "remove_account":
            await show_accounts_for_removal(event, user_id)
            return

        elif data == "back":
            clear_state(user_id)
            await event.edit("🔙 بازگشت به منوی اصلی", buttons=main_menu_buttons())
            return

        if data.startswith("plan_"):
            parts = data.split("_")
            if len(parts) == 3:
                account_id = int(parts[1])
                months = int(parts[2])
                await assign_subscription(event, user_id, account_id, months)
                return

        if data.startswith("del_"):
            account_id = int(data.split("_")[1])
            await confirm_delete_account(event, user_id, account_id)
            return

        await event.answer("گزینه نامعتبر است.", alert=True)

    @bot.on(events.NewMessage)
    async def message_handler(event: events.NewMessage.Event):
        user_id = event.sender_id
        if not is_admin(user_id):
            return

        state_data = get_state(user_id)
        state = state_data["state"]

        if state == STATE_WAITING_PHONE:
            await process_phone(event, user_id)
        elif state == STATE_WAITING_CODE:
            await process_code(event, user_id)
        elif state == STATE_WAITING_2FA:
            await process_2fa(event, user_id)

# ===== توابع اصلی =====
async def process_phone(event: events.NewMessage.Event, user_id: int):
    phone = event.raw_text.strip()
    if not phone.startswith("+") or not phone[1:].isdigit():
        await event.respond("❌ شماره نامعتبر. لطفاً با فرمت +کدکشور وارد کنید.")
        return

    session_name = sm.get_session(phone)
    client = TelegramClient(session_name, API_ID, API_HASH)

    try:
        await client.connect()
        await client.send_code_request(phone)
        set_state(user_id, STATE_WAITING_CODE, {
            "phone": phone,
            "client": client,
            "session_name": session_name
        })
        await event.respond("✅ کد تایید ارسال شد. کد ۵ رقمی را وارد کنید:")
    except Exception as e:
        logger.error(f"Error sending code: {e}")
        await event.respond(f"❌ خطا در ارسال کد: {str(e)}")
        clear_state(user_id)

async def process_code(event: events.NewMessage.Event, user_id: int):
    code = event.raw_text.strip()
    if not code.isdigit() or len(code) != 5:
        await event.respond("❌ کد باید ۵ رقم باشد. دوباره وارد کنید:")
        return

    state_data = get_state(user_id)
    phone = state_data["data"].get("phone")
    client = state_data["data"].get("client")
    session_name = state_data["data"].get("session_name")

    if not client:
        await event.respond("❌ نشست منقضی شد. دوباره شروع کنید.")
        clear_state(user_id)
        return

    try:
        await client.sign_in(phone, code)
        # شروع حلقه آپدیت (مهم)
        await client.start()
        await finalize_account_login(event, user_id, client, session_name, phone)
    except PhoneCodeInvalidError:
        await event.respond("❌ کد نامعتبر. دوباره وارد کنید:")
    except PhoneCodeExpiredError:
        await event.respond("❌ کد منقضی شده. دوباره درخواست کد دهید.")
        clear_state(user_id)
    except SessionPasswordNeededError:
        set_state(user_id, STATE_WAITING_2FA, state_data["data"])
        await event.respond("🔐 این اکانت رمز دو مرحله‌ای دارد. رمز را وارد کنید:")
    except Exception as e:
        logger.error(f"Sign-in error: {e}")
        await event.respond(f"❌ خطا: {str(e)}")
        clear_state(user_id)

async def process_2fa(event: events.NewMessage.Event, user_id: int):
    password = event.raw_text.strip()
    state_data = get_state(user_id)
    client = state_data["data"].get("client")
    phone = state_data["data"].get("phone")
    session_name = state_data["data"].get("session_name")

    if not client:
        await event.respond("❌ نشست منقضی شد.")
        clear_state(user_id)
        return

    try:
        await client.sign_in(password=password)
        # شروع حلقه آپدیت
        await client.start()
        await finalize_account_login(event, user_id, client, session_name, phone)
    except SessionPasswordNeededError:
        await event.respond("❌ رمز دو مرحله‌ای اشتباه است. دوباره وارد کنید:")
    except Exception as e:
        logger.error(f"2FA error: {e}")
        await event.respond(f"❌ خطا: {str(e)}")

async def finalize_account_login(event: events.NewMessage.Event, user_id: int,
                                 client: TelegramClient, session_name: str, phone: str):
    me = await client.get_me()
    expire_default = (datetime.now() + timedelta(days=1)).isoformat()
    db.add_account(
        phone=phone,
        api_id=API_ID,
        api_hash=API_HASH,
        session_file=session_name,
        expire_date=expire_default,
        first_name=me.first_name or "",
        last_name=me.last_name or "",
        username=me.username or "",
        user_id=me.id
    )

    # ===== ساخت دستیار با کلاینت موجود =====
    assistant = AccountAssistant(phone, session_name, API_ID, API_HASH)
    await assistant.initialize(client)
    assistants[phone] = assistant
    logger.info(f"دستیار برای {phone} راه‌اندازی شد.")

    clear_state(user_id)
    await event.respond(
        f"✅ اکانت با موفقیت اضافه شد!\n"
        f"👤 {me.first_name or ''} {me.last_name or ''}\n"
        f"📱 {phone}\n"
        f"🆔 {me.id}\n"
        f"📅 تاریخ انقضای فعلی: {expire_default}\n"
        f"⚠️ برای تعیین اشتراک از منو گزینه 'انتخاب اشتراک' را بزنید.",
        buttons=main_menu_buttons()
    )
    account = db.get_account(phone)
    if account:
        db.add_log(account["id"], "add_account", f"اکانت {phone} اضافه شد")

# ===== نمایش لیست اکانت‌ها و ... (همان کد قبلی) =====
async def show_accounts(event: events.CallbackQuery.Event, user_id: int):
    accounts = db.get_accounts()
    if not accounts:
        await event.edit("📭 هیچ اکانتی ثبت نشده است.", buttons=main_menu_buttons())
        return

    text = "📋 لیست اکانت‌ها:\n\n"
    for acc in accounts:
        expire = acc["expire_date"] or "نامشخص"
        status = "✅ فعال" if acc["status"] == 1 else "❌ غیرفعال"
        text += (f"🆔 {acc['id']} - {acc['first_name']} {acc['last_name'] or ''} "
                 f"(@{acc['username'] or 'بدون یوزرنیم'})\n"
                 f"📱 {acc['phone']}   {status}\n"
                 f"📅 انقضا: {expire}\n\n")
    await event.edit(text, buttons=main_menu_buttons())

async def show_stats(event: events.CallbackQuery.Event, user_id: int):
    total = db.total_accounts()
    active = db.active_accounts()
    inactive = db.inactive_accounts()
    text = f"📊 آمار کلی:\n"
    text += f"کل اکانت‌ها: {total}\n"
    text += f"فعال: {active}\n"
    text += f"غیرفعال: {inactive}\n"
    await event.edit(text, buttons=main_menu_buttons())

async def show_accounts_for_subscription(event: events.CallbackQuery.Event, user_id: int):
    accounts = db.get_accounts()
    if not accounts:
        await event.edit("❌ ابتدا اکانتی اضافه کنید.", buttons=main_menu_buttons())
        return

    plan_buttons = []
    for acc in accounts:
        row = [
            Button.inline(f"{acc['first_name']} - 1م", f"plan_{acc['id']}_1"),
            Button.inline(f"3م", f"plan_{acc['id']}_3"),
            Button.inline(f"6م", f"plan_{acc['id']}_6"),
            Button.inline(f"1س", f"plan_{acc['id']}_12"),
        ]
        plan_buttons.append(row)
    plan_buttons.append([Button.inline("🔙 بازگشت", b"back")])
    await event.edit("🔄 لطفاً اکانت و مدت اشتراک را انتخاب کنید:", buttons=plan_buttons)

async def assign_subscription(event: events.CallbackQuery.Event, user_id: int,
                              account_id: int, months: int):
    account = db.get_account_by_id(account_id)
    if not account:
        await event.answer("اکانت یافت نشد.", alert=True)
        return

    now = datetime.now()
    expire_date = now + timedelta(days=30 * months)
    expire_str = expire_date.isoformat()

    db.update_expire_by_id(account_id, expire_str)
    db.deactivate_licenses(account_id)
    db.add_license(account_id, f"{months} ماه", now.isoformat(), expire_str, active=1)
    db.add_log(account_id, "subscription", f"اشتراک {months} ماهه تا {expire_str}")

    await event.edit(
        f"✅ اشتراک {months} ماهه برای اکانت {account['phone']} ثبت شد.\n"
        f"📅 تاریخ انقضا: {expire_str}",
        buttons=main_menu_buttons()
    )

async def show_accounts_for_removal(event: events.CallbackQuery.Event, user_id: int):
    accounts = db.get_accounts()
    if not accounts:
        await event.edit("❌ هیچ اکانتی برای حذف وجود ندارد.", buttons=main_menu_buttons())
        return

    buttons = []
    for acc in accounts:
        buttons.append([Button.inline(
            f"{acc['first_name']} ({acc['phone']})",
            f"del_{acc['id']}"
        )])
    buttons.append([Button.inline("🔙 بازگشت", b"back")])
    await event.edit("❌ لطفاً اکانت مورد نظر برای حذف را انتخاب کنید:", buttons=buttons)

async def confirm_delete_account(event: events.CallbackQuery.Event, user_id: int, account_id: int):
    account = db.get_account_by_id(account_id)
    if not account:
        await event.answer("اکانت وجود ندارد.", alert=True)
        return

    phone = account["phone"]

    if phone in assistants:
        try:
            await assistants[phone].disconnect()
        except:
            pass
        del assistants[phone]

    db.delete_account_by_id(account_id)
    sm.delete_session(phone)
    db.delete_assistant_settings(phone)

    await event.edit(f"✅ اکانت {phone} با موفقیت حذف شد.", buttons=main_menu_buttons())

async def check_expired_accounts():
    while True:
        try:
            now = datetime.now().isoformat()
            accounts = db.get_accounts()
            for acc in accounts:
                if acc["expire_date"] and acc["expire_date"] < now and acc["status"] == 1:
                    db.update_status(acc["phone"], 0)
                    db.add_log(acc["id"], "expired", f"اکانت به دلیل انقضا غیرفعال شد")
                    logger.info(f"Account {acc['phone']} expired and deactivated.")
            await asyncio.sleep(CHECK_INTERVAL)
        except Exception as e:
            logger.error(f"Error in check_expired_accounts: {e}")
            await asyncio.sleep(CHECK_INTERVAL)

# ===== تابع اصلی =====
async def main():
    await bot.start(bot_token=BOT_TOKEN)
    logger.info("ربات شروع به کار کرد...")

    register_bot_handlers()

    accounts = db.get_accounts()
    for acc in accounts:
        phone = acc["phone"]
        session_name = sm.get_session(phone)
        if acc["status"] == 1:
            try:
                assistant = AccountAssistant(phone, session_name, API_ID, API_HASH)
                await assistant.initialize()
                assistants[phone] = assistant
                logger.info(f"دستیار برای {phone} از قبل راه‌اندازی شد.")
            except Exception as e:
                logger.error(f"خطا در راه‌اندازی دستیار برای {phone}: {e}")

    asyncio.create_task(check_expired_accounts())
    await bot.run_until_disconnected()

if __name__ == "__main__":
    asyncio.run(main())