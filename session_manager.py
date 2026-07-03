from pathlib import Path

from telethon import TelegramClient
from telethon.errors import (
    SessionPasswordNeededError,
    PhoneCodeInvalidError,
    PhoneCodeExpiredError
)

from config import API_ID, API_HASH, SESSION_DIR

# ==============================
# Clients Cache
# ==============================

clients = {}


# ==============================
# Get Session Path
# ==============================

def get_session(phone: str):

    SESSION_DIR.mkdir(exist_ok=True)

    return str(Path(SESSION_DIR) / phone)


# ==============================
# Create Client
# ==============================

def create_client(phone: str):

    return TelegramClient(
        get_session(phone),
        API_ID,
        API_HASH
    )


# ==============================
# Send Login Code
# ==============================

async def send_code(phone: str):

    client = create_client(phone)

    await client.connect()

    if await client.is_user_authorized():

        clients[phone] = client

        return {
            "status": True,
            "authorized": True
        }

    await client.send_code_request(phone)

    clients[phone] = client

    return {
        "status": True,
        "authorized": False
    }


# ==============================
# Login With Code
# ==============================

async def login(phone: str, code: str):

    client = clients.get(phone)

    if not client:

        return {
            "status": False,
            "message": "Client Not Found"
        }

    try:

        await client.sign_in(
            phone=phone,
            code=code
        )

        me = await client.get_me()

        return {
            "status": True,
            "password": False,
            "user": me
        }

    except SessionPasswordNeededError:

        return {
            "status": True,
            "password": True
        }

    except PhoneCodeInvalidError:

        return {
            "status": False,
            "message": "کد اشتباه است."
        }

    except PhoneCodeExpiredError:

        return {
            "status": False,
            "message": "کد منقضی شده است."
        }

    except Exception as e:

        return {
            "status": False,
            "message": str(e)
        }


# ==============================
# Login With Password
# ==============================

async def login_password(phone: str, password: str):

    client = clients.get(phone)

    if not client:

        return {
            "status": False,
            "message": "Client Not Found"
        }

    try:

        await client.sign_in(password=password)

        me = await client.get_me()

        return {
            "status": True,
            "user": me
        }

    except Exception as e:

        return {
            "status": False,
            "message": str(e)
        }


# ==============================
# Get Client
# ==============================

def get_client(phone):

    return clients.get(phone)


# ==============================
# Is Authorized
# ==============================

async def is_authorized(phone):

    client = clients.get(phone)

    if not client:

        return False

    return await client.is_user_authorized()


# ==============================
# Disconnect
# ==============================

async def disconnect(phone):

    client = clients.get(phone)

    if client:

        await client.disconnect()

        clients.pop(phone, None)


# ==============================
# Delete Session
# ==============================

def delete_session(phone):

    session = Path(get_session(phone) + ".session")

    if session.exists():

        session.unlink()

        return True

    return False