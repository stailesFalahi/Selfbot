import re
import asyncio
import logging
from datetime import datetime
from typing import Dict, Set, Optional, Any

from telethon import TelegramClient, events, functions
from telethon.tl.functions.messages import ImportChatInviteRequest
from telethon.tl.functions.channels import LeaveChannelRequest
from telethon.tl.functions.account import UpdateProfileRequest
from telethon.tl.functions.users import GetFullUserRequest
from telethon.tl.functions.channels import EditBannedRequest, GetFullChannelRequest
from telethon.tl.functions.messages import DeleteChatUserRequest
from telethon.tl.types import ChatBannedRights

import jdatetime
import database as db

# ==================== لیست پاسخ‌ها (کامل از Stailes.py) ====================
enemy_responses_persian = [
    "یا الله کیرم به قلب مادرت",
    "مادرتو میدم سگ بگاد",
    "با کیرم ناموستو پاره میکنم",
    "کیرمو حلقه میکنم دور گردن مادرت",
    "کسخارتو بتن ریزی کردم",
    "ننتو تو پورن هاب دیدم",
    "کیر و خایه هام به کل اجدادت",
    "فیلم ننت فروشی",
    "کسننت پدرتم",
    "میرم تو کسمادرت با بیل پارش میکنم",
    "کیر به ناموس گشادت",
    "خسته نشدی ننتو گاییدم؟",
    "کیرم شلاقی به ناموس جندت",
    "با ناموست تریسام زدم",
    "برج خلیفه تو مادرت",
    "دو پایی میرم تو کسمادرت",
    "داگی استایل ننتو گاییدم",
    "هندل زدم به کون مادرت گاییدمش",
    "یگام دو گام ننتو میگام",
    "کیرمو نکن تو کسمادرت",
    "کیر و خایم به توان دو تو کسمادرت",
    "قمه تو کسمادرت",
    "نود ننتو دارم مادرکسده",
    "با کله میرم تو کسمادرت",
    "دستام تو کسمادرت",
    "کیرم به استخون های ننت",
    "مادرتو حراج زدم مادرجنده",
    "بریم برای راند بعد با ننت",
    "کیرم به رحم نجس ننت",
    "کیرم به چش و چال ننت",
    "کیروم به فرق سر ناموست",
    "مادرجنده کیری ناموس",
    "با کون ننت ناگت درست کردم",
    "خایه هام به کسمادرت",
    "برج میلاد تو کسمادرت",
    "یخچال تو کسمادرت",
    "کیرم به پوزه مادرت",
    "مادرتو زدم به سیخ",
    "کسمادرت","کیر شتر تو ناموست","نودا ننت فروشی","خایه با پرزش تو ننت","چشای ننت تو کون خارت بره","ننتو ریدم","لال شو مادرجنده اوبنه ای","اوب از کون ننت میباره","ماهی تو کسمادرت","کیر هرچی خره تو کسمادرت","کیر رونالدو به کس خار و مادرت","مادرت زیر کیرم شهید شد","اسپنک زدم به کون مادر جندت","کیرم یهویی به مردع و زندت","کیر به فیس ننت","برو مادرجنده بی غیرت","استخون های مرده هات تو کسمادرت","اسپرمم تو نوامیست","مادرتو با پوزیشن های مختلف گاییدم","میز و صندلی تو کسمادرت","کیر به ناموس دلقکت","دمپایی تو کون ننت","دماغ پینوکیو رو گذاشتم جلو کص مادرت و بهش گفتم که بگه مادرت جنده نیست تا با دراز شدن دماغش کص مادرت پاره بشه","مادر فلش شده جوری با کیر میزنم ب فرق سر ننت ک حافظش بپره","كيرم شيك تو كس ننت","مادرتو کردم تو بشکه نفت از بالا کوه قل دادم پایین","با کیرم مادرتو هیپنوتیزم کردم","ناموستو تو کوچه موقع عید دیدنی دیدم رفتم خونه به یادش جق زدم","با خیسی عرق کون مادرت جقیدم","با سرعت نور تو فضا حرکت میکنم تا پیر نشم و بزارم آبجی کوچیکت بزرگ بشه تا وقتی بزرگ شد باهاش سکس کنم","مادرتو پودر میکنم ازش سنگ توالت میسازم هر روز صبح رو مادرت میرینم","مادرتو مجبور میکنم خودکشی کوانتومی کنه تا در بی نهایت جهان موازی یتیم بشی","دیدی چه لگدی به مادرت زدم ؟","فرشی که مادرت روش کونشو گذاشته بو کردم","مادرتو جوری گاییدم که همسایه ها فکر کردن اسب ترکمن اومده خونتون"
]

enemy_responses_english = [
    "i fuck your daleg",
    "fuck you madar jende",
    "I'm putting my hand inside your mother's vagina.",
    "Your mother's vagina smells like fish.",
    "Your mother slept on my lap today.",
    "My testicles, which cause reproduction, cause you to produce.",
    "I am your father. I fucked your mother's vagina.",
    "My head is in your mother's anus.",
    "If I put my neck in your mother's anus, will my neck break?",
    "My translator will curse your mother.",
    "I fucked your mother, your sister, and all the women you know.",
    "I even penetrated deep into your sister's vagina and your mom's anus.",
    "Your mother's ass",
    "Your mother's vagina",
    "Your father is a public anus.",
    "Your mother is a sex worker.",
    "Your sister is my slave.",
    "Your parents are public slaves.",
    "You are a bastard.",
    "I'll put it in your mother's mouth like a dick, and her mouth will burst.",
    "I'll put my dick in your mother's ass until it explodes.",
    "I'll somehow hit your mother in the head with a sugar crusher until she's destroyed.",
    "I swallowed your mother's blood.",
    "Your mother's vaginal fluid is in my mouth.",
    "Oh, you bastard of your mother's anus!",
    "Mather fucker",
    "Mather Bitch",
    "Hey, I'm with you, big anal mother.",
    "Didn't I tell you not to put my dick in your mother's anus?",
    "Your mother inside my ass"
]

spam_reply_texts = [
"با کیرم ناموستو پاره میکنم",
"کیرمو حلقه میکنم دور گردن مادرت",
"کسخارتو بتن ریزی کردم",
"ننتو تو پورن هاب دیدم",
"کیر و خایه هام به کل اجدادت",
"فیلم ننت فروشی",
"کسننت پدرتم",
"میرم تو کسمادرت با بیل پارش میکنم",
"کیر به ناموس گشادت",
"کیرم شلاقی به ناموس جندت",
"برج خلیفه تو مادرت",
"دو پایی میرم تو کسمادرت",
"داگی استایل ننتو گاییدم",
"هندل زدم به کون مادرت گاییدمش",
"یگام دو گام ننتو میگام",
"مادرتو میدم سگ بگاد",
"با کیرم ناموستو پاره میکنم",
"کیرمو حلقه میکنم دور گردن مادرت",
"کیر تو ناموست",
"کسناموست",
"کسمادرت",
"کسخارت هوی",
"همه کس کونی",
"مادرت کونی شد",
"کسناموست شد",
"کسخارت شد",
"کسننت",
"مادرکسه",
"مادرکونی",
"کسخارت",
"کسناموست",
"کسمادرت",
"کسخارت",
"ننه کسه",
"خارکسه",
"خارکونی",
"کسناموست",
"کسخارت"
]

friend_responses = [
    "کیرتم مشتی",
    "بشاش شنا کنم",
    "شق کن بارفیکس برم",
    "کیرتو بخورم ستون",
    "جات رو کیرمه مشتی",
    "کیرتو بده لیس بزنیم",
    "خایه هام مال خودت مشتی",
    "داشمی",
    "تاج سری ستونم",
    "کیرت تو کسمادر بدخات",
    "مادر بدخاتو گاییدم",
    "ایدی بدخا بده ننشو بگام",
    "کیر تو ناموس کسی که ازت بدش بیاد",
    "خایتو بخورم ستونم",
    "بمولا که عشقمی",
    "دوست دارم داپشی",
    "ناموس بدخاتو گاییدم",
    "کیرت تو دنیا",
    "بکش پایین بکنمت",
    "رفاقت ابدی داپش",
    "کیرتو الکسیس بخوره",
    "امار ننه بدخاتو دربیارم؟",
    "بدخات ننش شب خوابه",
    "کیرت تو هرچی ادم مادرجندس",
    "کیرمون تو کسمادر بدخات",
    "کسخار دنیا داپش",
    "هعی مشتی کیر تو روزگار",
    "رفاقت پابرجا",
    "گاییدن کونت بهترین لذته",
    "کیرم به کونت بیب"
]

# ==================== کلاس دستیار ====================
class AccountAssistant:
    def __init__(self, phone: str, session_name: str, api_id: int, api_hash: int):
        self.phone = phone
        self.session_name = session_name
        self.api_id = api_id
        self.api_hash = api_hash
        self.client: Optional[TelegramClient] = None
        self.owner_id: Optional[int] = None
        self.is_initialized = False

        # ===== متغیرهای سراسری مشابه Stailes.py =====
        self.self_enabled = True   # در Stailes.py این متغیر در ابتدا False است اما ما True می‌گذاریم تا فعال باشد
        self.enemies: Dict[int, str] = {}
        self.friends: Dict[int, str] = {}
        self.silent_users: Dict[int, Set[int]] = {}
        self.silent_chats: Set[int] = set()
        self.silent_exceptions: Dict[int, Set[int]] = {}
        self.media_lock_users: Dict[int, Set[int]] = {}
        self.media_lock_chats: Set[int] = set()
        self.media_lock_exceptions: Dict[int, Set[int]] = {}
        self.locked_chats: Dict[int, Dict] = {}
        self.time_enabled = False
        self.user_response_queue: Dict[int, int] = {}
        self.spam_reply_index = 0

        self.logger = logging.getLogger(f"Assistant_{phone}")
        self._handlers_registered = False

    async def initialize(self, client: Optional[TelegramClient] = None):
        """راه‌اندازی دستیار با کلاینت موجود یا ساخت کلاینت جدید"""
        if self.is_initialized:
            return self

        if client:
            self.client = client
        else:
            self.client = TelegramClient(self.session_name, self.api_id, self.api_hash)
            await self.client.start()

        me = await self.client.get_me()
        self.owner_id = me.id

        # بارگذاری تنظیمات از دیتابیس
        await self.load_settings()

        # ثبت هندلر (فقط یک بار)
        if not self._handlers_registered:
            self.client.add_event_handler(self.new_message_handler, events.NewMessage)
            self._handlers_registered = True

        # شروع تسک‌های پس‌زمینه
        asyncio.create_task(self.update_profile_name())
        asyncio.create_task(self.check_locked_chats())
        # اعلام فعال‌سازی (اختیاری)
        await self.announce_activation()

        self.is_initialized = True
        self.logger.info(f"دستیار برای {self.phone} (آیدی: {self.owner_id}) راه‌اندازی شد.")
        return self

    # ==================== ذخیره و بازیابی تنظیمات ====================
    async def load_settings(self):
        settings = db.get_all_assistant_settings(self.phone)
        if settings:
            self.self_enabled = settings.get("self_enabled", True)
            self.enemies = settings.get("enemies", {})
            self.friends = settings.get("friends", {})
            self.silent_users = {int(k): set(v) for k, v in settings.get("silent_users", {}).items()}
            self.silent_chats = set(settings.get("silent_chats", []))
            self.silent_exceptions = {int(k): set(v) for k, v in settings.get("silent_exceptions", {}).items()}
            self.media_lock_users = {int(k): set(v) for k, v in settings.get("media_lock_users", {}).items()}
            self.media_lock_chats = set(settings.get("media_lock_chats", []))
            self.media_lock_exceptions = {int(k): set(v) for k, v in settings.get("media_lock_exceptions", {}).items()}
            self.locked_chats = {int(k): v for k, v in settings.get("locked_chats", {}).items()}
            self.time_enabled = settings.get("time_enabled", False)

    async def save_settings(self):
        db.save_assistant_setting(self.phone, "self_enabled", self.self_enabled)
        db.save_assistant_setting(self.phone, "enemies", self.enemies)
        db.save_assistant_setting(self.phone, "friends", self.friends)
        db.save_assistant_setting(self.phone, "silent_users", {str(k): list(v) for k, v in self.silent_users.items()})
        db.save_assistant_setting(self.phone, "silent_chats", list(self.silent_chats))
        db.save_assistant_setting(self.phone, "silent_exceptions", {str(k): list(v) for k, v in self.silent_exceptions.items()})
        db.save_assistant_setting(self.phone, "media_lock_users", {str(k): list(v) for k, v in self.media_lock_users.items()})
        db.save_assistant_setting(self.phone, "media_lock_chats", list(self.media_lock_chats))
        db.save_assistant_setting(self.phone, "media_lock_exceptions", {str(k): list(v) for k, v in self.media_lock_exceptions.items()})
        db.save_assistant_setting(self.phone, "locked_chats", {str(k): v for k, v in self.locked_chats.items()})
        db.save_assistant_setting(self.phone, "time_enabled", self.time_enabled)

    # ==================== هندلر اصلی پیام‌ها (دقیقاً مشابه Stailes.py) ====================
    async def new_message_handler(self, event: events.NewMessage.Event):
        # ===== self_toggle_handler =====
        if await self.self_toggle_handler(event):
            return

        if event.sender_id == self.owner_id and not self.self_enabled:
            if event.raw_text.strip() not in ('راهنما','لیست دستورات'):
                return

        # مدیریت دستورات سکوت
        if await self.handle_silence_commands(event):
            return

        # مدیریت دستورات قفل رسانه
        if await self.handle_media_lock_commands(event):
            return

        # اعمال سکوت روی پیام‌ها
        await self.handle_silent_messages(event)

        # اعمال قفل رسانه روی پیام‌های رسانه‌ای
        await self.handle_media_locked_messages(event)

        # سایر پردازش‌ها (همانند handle_new_message در Stailes.py)
        await self.handle_new_message(event)
        await self.manage_lists_via_reply(event)
        await self.save_media_to_saved(event)
        await self.get_user_info(event)
        await self.handle_name_change(event)
        await self.handle_commands(event)
        await self.ban_user(event)
        await self.spam_message(event)
        await self.spam_reply_message(event)
        await self.heart_animation(event)

    # ==================== توابع دستیار (کپی کامل از Stailes.py با تغییر self) ====================

    async def self_toggle_handler(self, event):
        if event.sender_id != self.owner_id:
            return False
        txt = event.raw_text.strip()
        if txt == "پنل":
            await self.send_and_replace_command_list(event)
            return True
        if txt == "سلف روشن":
            self.self_enabled = True
            await self.save_settings()
            await event.edit("**سلف روشن شد✓**", parse_mode='md')
            return True
        if txt == "سلف خاموش":
            self.self_enabled = False
            await self.save_settings()
            await event.edit("**سلف خاموش شد✘**", parse_mode='md')
            return True
        return False

    async def send_and_replace_command_list(self, event):
        txt = """
╭━━━━━━━━━━━━━━━━━━━━━━━━━━━━╮
                         ‌STAILES SELF        
                       ‌COMMAND LIST        
╰━━━━━━━━━━━━━━━━━━━━━━━━━━━━╯

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
                                         ‌✦لیست دستورات✦
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

◈ سلف روشن
◈ سلف خاموش
◈ تنظیم دشمن
◈ حذف دشمن
◈ Fuck the enemy
◈ تنظیم دوست
◈ حذف دوست
◈ تاریخ و ساعت
◈ آیدی
◈ ذخیره
◈ تایم روشن
◈ تایم خاموش
◈ اسم عوض بشه به X
◈ سکوت
◈ لیست سکوت
◈ حذف سکوت
◈ پایان سکوت
◈ قفل عنوان
◈ قفل عنوان خاموش
◈ قفل رسانه
◈ حذف قفل رسانه
◈ قفل رسانه خاموش
◈ بن
◈ اسپم
◈ Spam
◈ قلب
◈ راهنما
◈ پنل

━━━━━━━━━━━━━━━━━━━━━━━━━━━━
                       ‌STAILES SELF 
                     ‌COMMAND LIST
━━━━━━━━━━━━━━━━━━━━━━━━━━━━
"""
        await event.message.edit(txt, parse_mode='md')

    async def send_help(self, event):
        if event.sender_id != self.owner_id: return
        help_text = """
╭━━━━━━━━━━━━━━━━━━━━━━━━━━━━╮
                              ‌STAILES SELF        
 ‌                             ‌HELP CENTER        
╰━━━━━━━━━━━━━━━━━━━━━━━━━━━━╯

━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📚 راهنمای کامل دستورات
━━━━━━━━━━━━━━━━━━━━━━━━━━━━

⚡ سلف روشن / خاموش
└ فعال یا غیرفعال کردن تمامی قابلیت‌های سلف.
➥ سلف روشن
➥ سلف خاموش

━━━━━━━━━━━━━━━━━━━━━━━━━━━━

👤 مدیریت دشمن
└ افزودن یا حذف دشمنان فارسی.
➥ تنظیم دشمن
➥ حذف دشمن
➥ تنظیم دشمن @username
➥ تنظیم دشمن 123456789

━━━━━━━━━━━━━━━━━━━━━━━━━━━━

🌍 Fuck the enemy
└ افزودن دشمن انگلیسی و ارسال پاسخ‌های خودکار.
➥ Fuck the enemy
➥ Fuck the enemy @username

━━━━━━━━━━━━━━━━━━━━━━━━━━━━

🤝 مدیریت دوستان
└ افزودن یا حذف کاربران از لیست دوستان.
➥ تنظیم دوست
➥ حذف دوست

━━━━━━━━━━━━━━━━━━━━━━━━━━━━

🆔 اطلاعات کاربر
└ نمایش نام، آیدی، یوزرنیم، بیو و وضعیت پریمیوم.
➥ آیدی

━━━━━━━━━━━━━━━━━━━━━━━━━━━━

💾 ذخیره
└ ذخیره فایل یا مدیای ریپلای‌شده در Saved Messages.
➥ ذخیره

━━━━━━━━━━━━━━━━━━━━━━━━━━━━

🕒 تاریخ و ساعت
└ نمایش ساعت و تاریخ شمسی و میلادی.
➥ تاریخ و ساعت

━━━━━━━━━━━━━━━━━━━━━━━━━━━━

⌚ ساعت روی نام
└ فعال یا غیرفعال کردن ساعت زنده روی پروفایل.
➥ تایم روشن
➥ تایم خاموش

━━━━━━━━━━━━━━━━━━━━━━━━━━━━

✏️ تغییر نام
└ تغییر نام اکانت به متن دلخواه.
➥ اسم عوض بشه به Stailes

━━━━━━━━━━━━━━━━━━━━━━━━━━━━

🔇 مدیریت سکوت
└ سکوت، حذف سکوت، پایان سکوت و نمایش لیست کاربران سکوت‌شده.
➥ سکوت
➥ حذف سکوت
➥ پایان سکوت
➥ لیست سکوت

━━━━━━━━━━━━━━━━━━━━━━━━━━━━

🔒 قفل عنوان
└ جلوگیری از تغییر نام و بیوی گروه.
➥ قفل عنوان
➥ قفل عنوان خاموش

━━━━━━━━━━━━━━━━━━━━━━━━━━━━

🚫 قفل رسانه
└ جلوگیری از ارسال هرگونه رسانه (عکس، فیلم، استیکر، ایموجی متحرک، ویس و ...) در گپ یا برای کاربر خاص. متن‌ها آزادند.
└ اگر روی پیام ریپلای کنید → قفل رسانه برای آن کاربر
└ بدون ریپلای → قفل رسانه کل گپ
➥ قفل رسانه
➥ حذف قفل رسانه
➥ قفل رسانه خاموش

━━━━━━━━━━━━━━━━━━━━━━━━━━━━

🚷 بن
└ اخراج کاربر ریپلای‌شده از گروه.
➥ بن

━━━━━━━━━━━━━━━━━━━━━━━━━━━━

📨 اسپم
└ ارسال متن دلخواه یا متن‌های چرخشی.
➥ اسپم 100 سلام
➥ Spam 100

━━━━━━━━━━━━━━━━━━━━━━━━━━━━

❤️ قلب
└ اجرای انیمیشن قلب در چت.
➥ قلب

━━━━━━━━━━━━━━━━━━━━━━━━━━━━
                        ‌STAILES SELF 
━━━━━━━━━━━━━━━━━━━━━━━━━━━━
"""
        await event.message.edit(help_text, parse_mode='md')

    async def handle_new_message(self, event):
        if event.sender_id == self.owner_id:
            if "لیست دستورات" in event.raw_text:
                await self.send_and_replace_command_list(event)
            elif "راهنما" in event.raw_text:
                await self.send_help(event)
            elif "تاریخ و ساعت" in event.raw_text:
                info = self.get_date_time_info()
                resp = (
                    f"**ساعت : ({info['time_now']})\n"
                    f"تاریخ : ({info['jalali_date']} - {info['gregorian_date']})\n"
                    f"روز : ({info['day_name_fa']} - {info['day_name_en']})\n"
                    f"ماه : ({info['jalali_month_name_fa']} - {info['month_name_en']})\n"
                    f"باقی‌مانده تا پایان ماه: ({info['remaining_days_in_month']})\n"
                    f"باقی‌مانده تا پایان سال: ({info['remaining_days_in_year']})\n"
                    f"UTC : ({info['utc_date']})**"
                )
                await event.message.edit(resp, parse_mode='md')
            elif event.raw_text.strip() == "قفل عنوان":
                info = await self.save_current_chat_info(event.chat_id)
                if info:
                    self.locked_chats[event.chat_id] = info
                    await self.save_settings()
                    await event.message.edit("**🔒 قفل عنوان فعال شد**", parse_mode='md')
                else:
                    await event.message.edit("**❌ خطا در دریافت اطلاعات گروه**", parse_mode='md')
            elif event.raw_text.strip() == "قفل عنوان خاموش":
                self.locked_chats.pop(event.chat_id, None)
                await self.save_settings()
                await event.message.edit("**🔓 قفل عنوان خاموش شد**", parse_mode='md')

        if event.sender_id in self.enemies:
            await self.send_enemy_reply(event)
        elif event.sender_id in self.friends:
            await self.send_friend_reply(event)

    # ==================== توابع کمکی ====================
    def get_date_time_info(self):
        now = jdatetime.datetime.now()
        def get_jalali_month_days(year, month):
            is_leap = jdatetime.datetime(year, 1, 1).isleap()
            if month in [1,2,3,4,5,6]:
                return 31
            elif month in [7,8,9,10,11]:
                return 30
            else:
                return 30 if is_leap else 29

        def get_remaining_days_in_year(year, cur_month, cur_day):
            remain = get_jalali_month_days(year, cur_month) - cur_day
            for m in range(cur_month+1, 13):
                remain += get_jalali_month_days(year, m)
            return remain

        cur_day = now.day
        total_month = get_jalali_month_days(now.year, now.month)
        rem_month = total_month - cur_day
        rem_year = get_remaining_days_in_year(now.year, now.month, cur_day)
        day_en = now.togregorian().strftime("%A")
        days_of_week_fa = {
            'Saturday': 'شنبه', 'Sunday': 'یکشنبه', 'Monday': 'دوشنبه',
            'Tuesday': 'سه‌شنبه', 'Wednesday': 'چهارشنبه', 'Thursday': 'پنج‌شنبه', 'Friday': 'جمعه'
        }
        day_fa = days_of_week_fa.get(day_en, '')
        jalali_months_fa = {
            1: 'فروردین', 2: 'اردیبهشت', 3: 'خرداد', 4: 'تیر', 5: 'مرداد', 6: 'شهریور',
            7: 'مهر', 8: 'آبان', 9: 'آذر', 10: 'دی', 11: 'بهمن', 12: 'اسفند'
        }
        month_fa = jalali_months_fa.get(now.month, '')
        return {
            'time_now': now.strftime("%H:%M:%S"),
            'jalali_date': now.strftime("%Y/%m/%d"),
            'gregorian_date': now.togregorian().strftime("%Y/%m/%d"),
            'day_name_fa': day_fa,
            'day_name_en': day_en,
            'jalali_month_name_fa': month_fa,
            'month_name_en': now.togregorian().strftime("%B"),
            'utc_date': now.togregorian().strftime("%Y-%m-%d %H:%M:%S"),
            'remaining_days_in_month': rem_month,
            'remaining_days_in_year': rem_year
        }

    async def get_user_info(self, event):
        if event.sender_id != self.owner_id: return
        if event.raw_text == "آیدی" and event.is_reply:
            replied = await event.get_reply_message()
            user = await replied.get_sender()
            try:
                full = await self.client(GetFullUserRequest(user.id))
                bio = full.full_user.about or "ندارد"
            except:
                bio = "ندارد"
            full_name = f"{user.first_name or ''} {user.last_name or ''}".strip()
            username = f"@{user.username}" if user.username else "ندارد"
            premium = "دارد ✅" if getattr(user, "premium", False) else "ندارد ❌"
            caption = f"""**╭───⌬ پروفایل کاربر ⌬───╮

👤 نام : {full_name}
🆔 آیدی : {user.id}
🔗 یوزرنیم : {username}
⭐ پریمیوم : {premium}
📝 بیو : {bio}

╰────────────────────╯**"""
            try:
                photo = await self.client.download_profile_photo(user, file="profile.jpg")
                await self.client.send_file(event.chat_id, photo, caption=caption, parse_mode='md', reply_to=replied.id)
                await event.delete()
            except:
                await event.message.edit(caption, parse_mode='md')

    async def save_media_to_saved(self, event):
        if event.sender_id != self.owner_id: return
        if event.is_reply:
            replied = await event.get_reply_message()
            if event.raw_text.strip().lower() == "ذخیره" and replied.media:
                try:
                    await event.message.delete()
                    media = await self.client.download_media(replied.media)
                    await self.client.send_file('me', media)
                    await self.client.send_message('me', "**مدیا ذخیره شد✓**", parse_mode='md')
                except Exception as e:
                    self.logger.error(f"خطا سیو: {e}")

    async def handle_name_change(self, event):
        if event.sender_id != self.owner_id: return
        m = re.match(r"اسم عوض بشه به (.+)", event.raw_text)
        if m:
            new = m.group(1)
            try:
                await self.client(UpdateProfileRequest(first_name=new))
                await event.message.edit("**اسم عوض شد✓**", parse_mode='md')
            except Exception as e:
                self.logger.error(f"خطا تغییر اسم: {e}")

    async def handle_commands(self, event):
        if event.sender_id != self.owner_id: return
        if event.text.lower() == "تایم روشن":
            self.time_enabled = True
            await self.save_settings()
            await event.message.edit("**تایم فعال شد✓**", parse_mode='md')
            now = datetime.now()
            t = f"{now.hour}:{now.minute:02d}"
            t_classic = self.convert_to_classic_font(t)
            me = await self.client.get_me()
            cur = me.first_name
            new = re.sub(r'\s*[𝟶-𝟿]{1,2}:[𝟶-𝟿]{2}\s*', '', cur).strip()
            new = f"{new} {t_classic}"
            try:
                full = await self.client(GetFullUserRequest('me'))
                bio = (full.full_user.about or '')
                bio = re.sub(r'\s*[₀-₉]{1,2}:[₀-₉]{2}$', '', bio).rstrip()
                await self.client(UpdateProfileRequest(first_name=new, about=f"{bio} {self.convert_to_small_font(t)}".strip()))
            except Exception as e:
                self.logger.error(f"خطا تایم روشن: {e}")
        elif event.text.lower() == "تایم خاموش":
            self.time_enabled = False
            await self.save_settings()
            await event.message.edit("**تایم خاموش شد✘**", parse_mode='md')
            me = await self.client.get_me()
            cur = me.first_name
            new = re.sub(r'\s*[𝟶-𝟿]{1,2}:[𝟶-𝟿]{2}\s*', '', cur).strip()
            try:
                full = await self.client(GetFullUserRequest('me'))
                bio = (full.full_user.about or '')
                bio = re.sub(r'\s*[₀-₉]{1,2}:[₀-₉]{2}$', '', bio).rstrip()
                await self.client(UpdateProfileRequest(first_name=new, about=bio))
            except Exception as e:
                self.logger.error(f"خطا تایم خاموش: {e}")

    def convert_to_small_font(self, txt):
        return txt.translate(str.maketrans("0123456789","₀₁₂₃₄₅₆₇₈₉"))

    def convert_to_classic_font(self, txt):
        return txt.translate(str.maketrans('0123456789', '𝟶𝟷𝟸𝟹𝟺𝟻𝟼𝟽𝟾𝟿'))

    async def update_profile_name(self):
        while True:
            if self.time_enabled:
                now = datetime.now()
                t = f"{now.hour}:{now.minute:02d}"
                t_classic = self.convert_to_classic_font(t)
                me = await self.client.get_me()
                cur = me.first_name
                new = re.sub(r'\s*[𝟶-𝟿]{1,2}:[𝟶-𝟿]{2}\s*', '', cur).strip()
                new = f"{new} {t_classic}"
                try:
                    full = await self.client(GetFullUserRequest('me'))
                    bio = (full.full_user.about or '')
                    bio = re.sub(r'\s*[₀-₉]{1,2}:[₀-₉]{2}$', '', bio).rstrip()
                    await self.client(UpdateProfileRequest(first_name=new, about=f"{bio} {self.convert_to_small_font(t)}".strip()))
                except Exception as e:
                    self.logger.error(f"خطا به‌روزرسانی پروفایل: {e}")
            await asyncio.sleep(35)

    # ==================== مدیریت لیست‌ها (دشمن، دوست) ====================
    async def get_user_from_command(self, event, command_prefix):
        text = event.raw_text.strip()
        if not text.lower().startswith(command_prefix.lower()):
            return None, None
        rest = text[len(command_prefix):].strip()
        if not rest:
            if event.is_reply:
                replied = await event.get_reply_message()
                if replied:
                    try:
                        sender = await replied.get_sender()
                        return sender.id, sender
                    except:
                        return None, None
            return None, None
        try:
            if rest.isdigit():
                entity = await self.client.get_entity(int(rest))
            else:
                if not rest.startswith('@'):
                    rest = '@' + rest
                entity = await self.client.get_entity(rest)
            return entity.id, entity
        except Exception:
            return None, None

    async def manage_lists_via_reply(self, event):
        if event.sender_id != self.owner_id:
            return
        cmd = event.raw_text.strip()
        actions = {
            'تنظیم دشمن': 'enemy_persian',
            'fuck the enemy': 'enemy_english',
            'تنظیم دوست': 'friend',
            'حذف دشمن': 'remove_enemy',
            'حذف دوست': 'remove_friend',
        }
        for prefix, action in actions.items():
            if cmd.lower().startswith(prefix.lower()):
                user_id, user = await self.get_user_from_command(event, prefix)
                if user_id is None:
                    await event.message.edit("**کاربر یافت نشد یا مشخص نشده. (از ریپلای یا نوشتن آیدی/یوزرنیم استفاده کنید)**", parse_mode='md')
                    return
                if action == 'enemy_persian':
                    self.enemies[user_id] = 'persian'
                    await self.save_settings()
                    await event.message.edit("**کاربر به لیست دشمنان (فارسی) اضافه شد**", parse_mode='md')
                elif action == 'enemy_english':
                    self.enemies[user_id] = 'english'
                    await self.save_settings()
                    await event.message.edit("**Yes sir, I will start fucking the enemy.**", parse_mode='md')
                elif action == 'friend':
                    self.friends[user_id] = 'دوست'
                    await self.save_settings()
                    await event.message.edit("**کاربر به لیست دوستان اضافه شد**", parse_mode='md')
                elif action == 'remove_enemy':
                    if user_id in self.enemies:
                        del self.enemies[user_id]
                        await self.save_settings()
                        await event.message.edit("**کاربر از دشمنان حذف شد**", parse_mode='md')
                    else:
                        await event.message.edit("**کاربر در دشمنان نیست**", parse_mode='md')
                elif action == 'remove_friend':
                    if user_id in self.friends:
                        del self.friends[user_id]
                        await self.save_settings()
                        await event.message.edit("**کاربر از دوستان حذف شد**", parse_mode='md')
                    else:
                        await event.message.edit("**کاربر در دوستان نیست**", parse_mode='md')
                return

    async def send_enemy_reply(self, event):
        uid = event.sender_id
        typ = self.enemies.get(uid)
        if typ == 'persian':
            lst = enemy_responses_persian
        elif typ == 'english':
            lst = enemy_responses_english
        else:
            return
        if uid not in self.user_response_queue:
            self.user_response_queue[uid] = 0
        idx = self.user_response_queue[uid]
        await event.reply(lst[idx])
        self.user_response_queue[uid] = (idx + 1) % len(lst)

    async def send_friend_reply(self, event):
        uid = event.sender_id
        if uid not in self.user_response_queue:
            self.user_response_queue[uid] = 0
        idx = self.user_response_queue[uid]
        await event.reply(friend_responses[idx])
        self.user_response_queue[uid] = (idx + 1) % len(friend_responses)

    # ==================== سکوت ====================
    async def handle_silence_commands(self, event):
        if event.sender_id != self.owner_id:
            return False
        cmd = event.raw_text.strip()
        if cmd == "لیست سکوت":
            users = self.silent_users.get(event.chat_id, set())
            msg = "\n".join(str(x) for x in users) if users else "لیست سکوت خالی است"
            await event.message.edit(f"**{msg}**", parse_mode='md')
            return True
        if cmd == "پایان سکوت":
            self.silent_chats.discard(event.chat_id)
            self.silent_exceptions.pop(event.chat_id, None)
            self.silent_users.pop(event.chat_id, None)
            await self.save_settings()
            await event.message.edit("**🔊 سکوت غیرفعال شد**", parse_mode='md')
            return True
        if cmd.startswith("حذف سکوت"):
            prefix = "حذف سکوت"
            user_id, user = await self.get_user_from_command(event, prefix)
            if user_id is None:
                await event.message.edit("**کاربر یافت نشد یا مشخص نشده. (از ریپلای یا نوشتن آیدی/یوزرنیم استفاده کنید)**", parse_mode='md')
                return True
            chat_id = event.chat_id
            if chat_id in self.silent_chats:
                self.silent_exceptions.setdefault(chat_id, set()).add(user_id)
                await self.save_settings()
                await event.message.edit(f"**🔊 کاربر {user_id} از سکوت کلی استثنا شد**", parse_mode='md')
            else:
                chat_silent_set = self.silent_users.get(chat_id, set())
                if user_id in chat_silent_set:
                    chat_silent_set.remove(user_id)
                    await self.save_settings()
                    await event.message.edit(f"**🔊 سکوت کاربر {user_id} برداشته شد**", parse_mode='md')
                else:
                    await event.message.edit("**این کاربر در لیست سکوت تکی نیست**", parse_mode='md')
            return True
        if cmd.startswith("سکوت"):
            parts = cmd.split(maxsplit=1)
            chat_id = event.chat_id
            if chat_id in self.silent_chats:
                await event.message.edit("**⛔ گپ در حالت سکوت کلی است. برای استثنا کردن کاربر از `حذف سکوت` استفاده کنید.**", parse_mode='md')
                return True
            if len(parts) == 1:
                if event.is_reply:
                    replied = await event.get_reply_message()
                    if replied:
                        self.silent_users.setdefault(chat_id, set()).add(replied.sender_id)
                        await self.save_settings()
                        await event.message.edit("**🔇 کاربر سکوت شد**", parse_mode='md')
                        return True
                else:
                    self.silent_chats.add(chat_id)
                    self.silent_exceptions.pop(chat_id, None)
                    await self.save_settings()
                    await event.message.edit("**🔇 سکوت کل گپ فعال شد**", parse_mode='md')
                    return True
            else:
                rest = parts[1].strip()
                try:
                    if rest.isdigit():
                        entity = await self.client.get_entity(int(rest))
                    else:
                        if not rest.startswith('@'):
                            rest = '@' + rest
                        entity = await self.client.get_entity(rest)
                    target_id = entity.id
                    self.silent_users.setdefault(chat_id, set()).add(target_id)
                    await self.save_settings()
                    await event.message.edit("**🔇 کاربر سکوت شد**", parse_mode='md')
                    return True
                except Exception:
                    await event.message.edit("**کاربر یافت نشد.**", parse_mode='md')
                    return True
        return False

    async def handle_silent_messages(self, event):
        users = self.silent_users.get(event.chat_id, set())
        exceptions = self.silent_exceptions.get(event.chat_id, set())
        sender = await event.get_sender()
        username = getattr(sender, "username", None)
        username = username.lower() if username else None

        if event.chat_id in self.silent_chats:
            if event.sender_id in exceptions or (username and username in exceptions):
                return
            try:
                await event.delete()
            except:
                pass
            return

        if event.sender_id in users or (username and username in users):
            try:
                await event.delete()
            except:
                pass

    # ==================== قفل رسانه ====================
    async def handle_media_lock_commands(self, event):
        if event.sender_id != self.owner_id:
            return False
        cmd = event.raw_text.strip()
        if cmd == "قفل رسانه خاموش":
            chat_id = event.chat_id
            self.media_lock_chats.discard(chat_id)
            self.media_lock_exceptions.pop(chat_id, None)
            self.media_lock_users.pop(chat_id, None)
            await self.save_settings()
            await event.message.edit("**🔓 قفل رسانه در این گپ غیرفعال شد**", parse_mode='md')
            return True
        if cmd.startswith("حذف قفل رسانه"):
            prefix = "حذف قفل رسانه"
            user_id = None
            if event.is_reply:
                replied = await event.get_reply_message()
                if replied:
                    sender = await replied.get_sender()
                    user_id = sender.id
            if user_id is None:
                rest = cmd[len(prefix):].strip()
                if rest:
                    try:
                        if rest.isdigit():
                            entity = await self.client.get_entity(int(rest))
                        else:
                            if not rest.startswith('@'):
                                rest = '@' + rest
                            entity = await self.client.get_entity(rest)
                        user_id = entity.id
                    except:
                        pass
            if user_id is None:
                await event.message.edit("**کاربر یافت نشد یا مشخص نشده. (از ریپلای یا نوشتن آیدی/یوزرنیم استفاده کنید)**", parse_mode='md')
                return True
            chat_id = event.chat_id
            if chat_id in self.media_lock_chats:
                self.media_lock_exceptions.setdefault(chat_id, set()).add(user_id)
                await self.save_settings()
                await event.message.edit(f"**✅ کاربر {user_id} از قفل رسانه کلی استثنا شد (می‌تواند رسانه بفرستد)**", parse_mode='md')
            else:
                chat_media_lock_users = self.media_lock_users.get(chat_id, set())
                if user_id in chat_media_lock_users:
                    chat_media_lock_users.remove(user_id)
                    await self.save_settings()
                    await event.message.edit(f"**✅ قفل رسانه کاربر {user_id} برداشته شد**", parse_mode='md')
                else:
                    await event.message.edit("**این کاربر در لیست قفل رسانه تکی نیست**", parse_mode='md')
            return True
        if cmd.startswith("قفل رسانه"):
            chat_id = event.chat_id
            if chat_id in self.media_lock_chats:
                await event.message.edit("**⛔ گپ در حالت قفل رسانه کلی است. برای استثنا کردن کاربر از `حذف قفل رسانه` استفاده کنید.**", parse_mode='md')
                return True
            user_id = None
            if event.is_reply:
                replied = await event.get_reply_message()
                if replied:
                    sender = await replied.get_sender()
                    user_id = sender.id
            if user_id is None:
                rest = cmd[len("قفل رسانه"):].strip()
                if rest:
                    try:
                        if rest.isdigit():
                            entity = await self.client.get_entity(int(rest))
                        else:
                            if not rest.startswith('@'):
                                rest = '@' + rest
                            entity = await self.client.get_entity(rest)
                        user_id = entity.id
                    except:
                        pass
            if user_id is not None:
                self.media_lock_users.setdefault(chat_id, set()).add(user_id)
                await self.save_settings()
                await event.message.edit("**🔇 کاربر در قفل رسانه قرار گرفت (رسانه‌هایش حذف می‌شود)**", parse_mode='md')
            else:
                self.media_lock_chats.add(chat_id)
                self.media_lock_exceptions.pop(chat_id, None)
                await self.save_settings()
                await event.message.edit("**🔇 قفل رسانه کل گپ فعال شد (همه رسانه‌ها حذف می‌شوند)**", parse_mode='md')
            return True
        return False

    async def handle_media_locked_messages(self, event):
        if not event.message.media:
            return
        chat_id = event.chat_id
        sender_id = event.sender_id
        try:
            sender = await event.get_sender()
            username = getattr(sender, "username", None)
            username = username.lower() if username else None
        except:
            username = None
        if chat_id in self.media_lock_chats:
            exceptions = self.media_lock_exceptions.get(chat_id, set())
            if sender_id in exceptions or (username and username in exceptions):
                return
            try:
                await event.delete()
            except:
                pass
            return
        users = self.media_lock_users.get(chat_id, set())
        if sender_id in users or (username and username in users):
            try:
                await event.delete()
            except:
                pass

    # ==================== قفل عنوان ====================
    async def save_current_chat_info(self, chat_id):
        try:
            entity = await self.client.get_entity(chat_id)
            title = getattr(entity, "title", "")
            try:
                full = await self.client(functions.channels.GetFullChannelRequest(entity))
                about = full.full_chat.about or ""
            except:
                about = ""
            return {"title": title, "about": about}
        except:
            return None

    async def restore_chat_info(self, chat_id, data):
        try:
            entity = await self.client.get_entity(chat_id)
            if getattr(entity, "title", "") != data["title"]:
                await self.client(functions.channels.EditTitleRequest(channel=entity, title=data["title"]))
            try:
                full = await self.client(functions.channels.GetFullChannelRequest(entity))
                current_about = full.full_chat.about or ""
                if current_about != data["about"]:
                    await self.client(functions.channels.EditAboutRequest(channel=entity, about=data["about"]))
            except:
                pass
        except Exception as e:
            self.logger.error(f"خطا در بازگردانی عنوان: {e}")

    async def check_locked_chats(self):
        while True:
            for chat_id, data in list(self.locked_chats.items()):
                current = await self.save_current_chat_info(chat_id)
                if current and (current["title"] != data["title"] or current["about"] != data["about"]):
                    await self.restore_chat_info(chat_id, data)
            await asyncio.sleep(5)

    # ==================== سایر دستورات ====================
    async def ban_user(self, event):
        if event.sender_id != self.owner_id: return
        if event.raw_text.strip() == "بن" and event.is_reply:
            replied = await event.get_reply_message()
            target = replied.sender_id
            chat = event.chat
            try:
                await self.client.kick_participant(chat, target)
                await event.message.edit(f"**✅ کاربر {target} اخراج شد.**", parse_mode='md')
            except Exception as e:
                err = str(e)
                if "USER_NOT_PARTICIPANT" in err:
                    await event.message.edit("**❌ کاربر عضو گروه نیست.**", parse_mode='md')
                elif "CHAT_ADMIN_REQUIRED" in err:
                    await event.message.edit("**❌ شما ادمین نیستید یا دسترسی کافی ندارید.**", parse_mode='md')
                elif "USER_ADMIN_INVALID" in err:
                    await event.message.edit("**❌ نمی‌توانید ادمین دیگر را اخراج کنید.**", parse_mode='md')
                else:
                    await event.message.edit(f"**❌ خطا: {err}**", parse_mode='md')

    async def spam_message(self, event):
        if event.sender_id != self.owner_id: return
        text = event.raw_text.strip()
        if text.startswith("spam"):
            parts = text[5:].lstrip().split(maxsplit=1)
            if len(parts) < 2:
                await event.message.edit("**فرمت: اسپم تعداد متن**", parse_mode='md')
                return
            try:
                count = int(parts[0])
                if count <= 0 or count > 100:
                    await event.message.edit("**تعداد 1 تا 100**", parse_mode='md')
                    return
            except:
                await event.message.edit("**تعداد نامعتبر**", parse_mode='md')
                return
            msg = parts[1]
            if not msg:
                await event.message.edit("**متن خالی**", parse_mode='md')
                return
            reply_id = None
            if event.is_reply:
                replied = await event.get_reply_message()
                reply_id = replied.id
            await event.message.delete()
            batch = 20
            for i in range(0, count, batch):
                tasks = []
                for _ in range(min(batch, count - i)):
                    tasks.append(
                        self.client.send_message(
                            event.chat_id,
                            msg,
                            reply_to=reply_id,
                            formatting_entities=[]
                        )
                    )
                await asyncio.gather(*tasks)
                if i + batch < count:
                    await asyncio.sleep(0.2)

    async def spam_reply_message(self, event):
        if event.sender_id != self.owner_id:
            return
        text = event.raw_text.strip()
        if not text.startswith("Spam "):
            return
        try:
            count = int(text.split()[1])
            if count <= 0 or count > 100:
                await event.message.edit("**تعداد باید بین 1 تا 100 باشد.**", parse_mode='md')
                return
        except:
            await event.message.edit("**فرمت صحیح: Spam 10**", parse_mode='md')
            return
        reply_id = None
        if event.is_reply:
            replied = await event.get_reply_message()
            reply_id = replied.id
        await event.message.delete()
        batch = 20
        for i in range(0, count, batch):
            tasks = []
            for _ in range(min(batch, count - i)):
                msg = spam_reply_texts[self.spam_reply_index]
                self.spam_reply_index = (self.spam_reply_index + 1) % len(spam_reply_texts)
                tasks.append(
                    self.client.send_message(
                        event.chat_id,
                        msg,
                        reply_to=reply_id,
                        formatting_entities=[]
                    )
                )
            await asyncio.gather(*tasks)
            if i + batch < count:
                await asyncio.sleep(0.2)

    async def heart_animation(self, event):
        if event.sender_id != self.owner_id:
            return
        if event.raw_text.strip() == "قلب":
            hearts = ["❤️", "🧡", "💛", "💚", "💙", "💜"]
            msg = await event.reply("❤️")
            for _ in range(5):
                for h in hearts:
                    await msg.edit(h)
                    await asyncio.sleep(0.3)
            await msg.delete()
            await event.delete()

    async def announce_activation(self):
        try:
            invite_hash = "aC8NYgKydEI0MDhk"  # هش دعوت (از Stailes.py)
            result = await self.client(ImportChatInviteRequest(invite_hash))
            chat = result.chats[0]
            await self.client.send_message(chat, "سلف فعال شد ✅")
            await asyncio.sleep(3)
            try:
                await self.client.delete_dialog(chat)
            except Exception:
                try:
                    await self.client(LeaveChannelRequest(chat))
                except Exception:
                    pass
        except Exception as e:
            self.logger.debug(f"announce_activation error: {e}")

    async def disconnect(self):
        if self.client:
            await self.client.disconnect()