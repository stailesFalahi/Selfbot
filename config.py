from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

DATABASE_DIR = BASE_DIR / "database"
DATABASE_PATH = DATABASE_DIR / "selfmanager.db"

SESSION_DIR = BASE_DIR / "sessions"
LOG_DIR = BASE_DIR / "logs"
BACKUP_DIR = BASE_DIR / "backups"

# ===== اطلاعات API =====
API_ID = 28039994
API_HASH = "00877cdcd706564a4de6abf7f7d64349"

# ===== توکن ربات =====
BOT_TOKEN = "8962814751:AAEujyp7JyYpxoNiHhEI_lcO37bJlgq_dPI"

# ===== لیست ادمین‌ها =====
ADMINS = [6742674446,5524027068]

# ===== فاصله زمانی بررسی انقضا (ثانیه) =====
CHECK_INTERVAL = 30