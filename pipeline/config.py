import os
from pathlib import Path

# Base Paths
BASE_DIR = Path(__file__).resolve().parent.parent
CONTENT_DIR = BASE_DIR / "content"
IMAGES_DIR = BASE_DIR / "images"
TEMPLATES_DIR = BASE_DIR / "templates"
STATIC_DIR = BASE_DIR / "static"
DIST_DIR = BASE_DIR / "dist"

# Optional dotenv loading (pure fallback if python-dotenv is not installed)
try:
    from dotenv import load_dotenv
    load_dotenv(BASE_DIR / ".env")
except ImportError:
    pass

# Pure Python fallback .env parser
env_file = BASE_DIR / ".env"
if env_file.exists():
    with open(env_file, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                k = k.strip()
                v = v.strip().strip("'\"")
                if k not in os.environ or not os.environ[k]:
                    os.environ[k] = v

# V1 archive location (legacy Food-MMU folder, set in .env)
V1_BASE_DIR = Path(os.getenv("V1_BASE_DIR")) if os.getenv("V1_BASE_DIR") else None

# Discord Bot Configuration
DISCORD_BOT_TOKEN = os.getenv("DISCORD_BOT_TOKEN", "")
DISCORD_CHANNEL_ID = os.getenv("DISCORD_CHANNEL_ID", "")
REVIEW_SERVER_PORT = int(os.getenv("REVIEW_SERVER_PORT", 8000))

# Image Settings
MEAL_IMAGE_SIZE = (400, 400)
MEAL_IMAGE_FORMAT = "PNG"

CONFIG_FILE = BASE_DIR / "config.json"

import json
import re

def load_site_config() -> dict:
    default_cfg = {
        "author": {
            "name": "Lord Junn",
            "nickname": "The Food Man",
            "tagline": "With passion For Real, Good Food",
            "discord": "lordjunn",
            "avatar": "images/avatars/mutsumi.png"
        },
        "site": {
            "title": "Dine with Junn",
            "legacy_mmu_url": "https://lordjunn.github.io/Food-MMU/index.html"
        },
        "labels": {
            "nom_nom_days": "Nom nom days"
        },
        "expense_categories": {
            "etc": {"label": "Etc. Expenses", "personal_spending": "include"},
            "work_claims": {
                "label": "💼 Work Claims (Reimbursed)",
                "personal_spending": "exclude",
            },
            "flexi_claims": {"label": "Flexi Claims", "personal_spending": "exclude"},
        },
    }
    if not CONFIG_FILE.exists():
        return default_cfg

    try:
        with open(CONFIG_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
    except (OSError, json.JSONDecodeError) as exc:
        raise ValueError(f"Unable to read {CONFIG_FILE.name}: {exc}") from exc

    if not isinstance(data, dict):
        raise ValueError(f"{CONFIG_FILE.name} must contain a JSON object.")

    for section in (
        "author",
        "site",
        "labels",
        "recurring_monthly_expenses",
        "expense_categories",
    ):
        if section in data and not isinstance(data[section], dict):
            raise ValueError(f"{CONFIG_FILE.name} section '{section}' must be an object.")

    result = {**default_cfg, **data}
    for section in ("author", "site", "labels"):
        if section in data:
            result[section] = {**default_cfg[section], **data[section]}
    categories = {
        **default_cfg["expense_categories"],
        **data.get("expense_categories", {}),
    }
    reserved_category_keys = {
        "rental",
        "adulting_fees",
        "adulting",
        "utilities",
        "household_contribution",
        "petrol",
    }
    for key, definition in categories.items():
        if not isinstance(key, str) or not re.fullmatch(r"[a-z][a-z0-9_]*", key):
            raise ValueError(
                f"{CONFIG_FILE.name} expense category keys must be lowercase "
                "snake_case identifiers."
            )
        if key in reserved_category_keys:
            raise ValueError(
                f"{CONFIG_FILE.name} expense category '{key}' conflicts with a "
                "built-in monthly expense field."
            )
        if not isinstance(definition, dict):
            raise ValueError(
                f"{CONFIG_FILE.name} expense category '{key}' must be an object."
            )
        label = definition.get("label")
        if not isinstance(label, str) or not label.strip():
            raise ValueError(
                f"{CONFIG_FILE.name} expense category '{key}' needs a non-empty label."
            )
        spending_mode = definition.get("personal_spending")
        if spending_mode not in ("include", "exclude"):
            raise ValueError(
                f"{CONFIG_FILE.name} expense category '{key}' personal_spending "
                "must be 'include' or 'exclude'."
            )
    result["expense_categories"] = categories
    return result

# Site Metadata
SITE_TITLE = "Dine with Junn"
SITE_AUTHOR = "Lord Junn"
LEGACY_MMU_ARCHIVE_URL = "https://lordjunn.github.io/Food-MMU/index.html"
