from pathlib import Path

APP_DIR = Path(__file__).resolve().parent
ROOT_DIR = APP_DIR.parent

RESOURCES_DIR = APP_DIR / "resources"
STYLES_PATH = RESOURCES_DIR / "styles" / "styles.qss"
ICONS_DIR = RESOURCES_DIR / "icons"

STORAGE_DIR = ROOT_DIR / "storage"
DB_PATH = STORAGE_DIR / "orders.db"

DEFAULT_ADMIN_USERNAME = "admin"
DEFAULT_ADMIN_PASSWORD = "admin123"
