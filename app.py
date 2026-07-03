import os
from pathlib import Path
from config import DATABASE_DIR, SESSION_DIR, LOG_DIR, BACKUP_DIR

for folder in [DATABASE_DIR, SESSION_DIR, LOG_DIR, BACKUP_DIR]:
    folder.mkdir(exist_ok=True)

print("✅ پوشه‌ها با موفقیت ایجاد شدند.")