"""
Thursday Truths — Instagram auto-poster for @hnfathima

Runs every Thursday at 16:40 (local time / TZ from .env).
Generates a branded quote card + caption, then posts via Selenium.
"""

from __future__ import annotations

import argparse
import logging
import os
import sys
import time
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

# Avoid Windows cp1252 crashes when printing emoji captions
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

import schedule
from dotenv import load_dotenv

from content_engine import next_post
from generate_quote_image import create_quote_card
from instagram_poster import InstagramPoster

ROOT = Path(__file__).resolve().parent
MEDIA_DIR = ROOT / "content" / "media"
LOG_DIR = ROOT / "logs"

load_dotenv(ROOT / ".env")

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler(LOG_DIR / "thursday_bot.log", encoding="utf-8"),
    ],
)
logger = logging.getLogger(__name__)


def env_bool(name: str, default: bool = False) -> bool:
    raw = os.getenv(name)
    if raw is None:
        return default
    return raw.strip().lower() in {"1", "true", "yes", "on"}


def run_thursday_post(force: bool = False) -> None:
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    tz_name = os.getenv("TIMEZONE", "Asia/Dubai")
    now = datetime.now(ZoneInfo(tz_name))

    if not force and now.weekday() != 3:
        logger.info("Skipping — today is %s (Thursday only).", now.strftime("%A"))
        return

    username = os.getenv("IG_USERNAME", "").strip()
    password = os.getenv("IG_PASSWORD", "").strip()
    if not username or not password:
        raise SystemExit("Set IG_USERNAME and IG_PASSWORD in .env before posting.")

    dry_run = env_bool("DRY_RUN", True)
    headless = env_bool("HEADLESS", False)
    pause = env_bool("PAUSE_BEFORE_SHARE", True)

    post = next_post(mark_used=False)
    image_path = MEDIA_DIR / f"{post['id']}.png"
    create_quote_card(
        quote=post["image_quote"],
        subtitle=post["image_sub"],
        brand=post["brand"],
        series=post["series_name"],
        outfile=image_path,
    )
    logger.info("Prepared %s → %s", post["id"], image_path.name)
    logger.info("Hook: %s", post["hook"])

    poster = InstagramPoster(
        username=username,
        password=password,
        headless=headless,
        dry_run=dry_run,
        pause_before_share=pause and not dry_run,
    )
    poster.post_photo(image_path, post["caption"])

    if not dry_run:
        next_post(mark_used=True)
        logger.info("Marked %s as posted.", post["id"])
    else:
        logger.info("Dry run — post pointer not advanced.")


def start_scheduler() -> None:
    post_time = os.getenv("POST_TIME", "16:40")
    tz_name = os.getenv("TIMEZONE", "Asia/Dubai")
    logger.info(
        "Scheduler live — every Thursday at %s (%s). DRY_RUN=%s",
        post_time,
        tz_name,
        env_bool("DRY_RUN", True),
    )
    schedule.every().thursday.at(post_time).do(run_thursday_post)

    while True:
        schedule.run_pending()
        time.sleep(20)


def main() -> None:
    parser = argparse.ArgumentParser(description="Thursday Truths Instagram bot")
    parser.add_argument(
        "--once",
        action="store_true",
        help="Run one post cycle now (skips weekday check with --force).",
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="Allow posting on a non-Thursday when used with --once.",
    )
    parser.add_argument(
        "--preview",
        action="store_true",
        help="Print next caption + generate image only (no Instagram).",
    )
    args = parser.parse_args()

    LOG_DIR.mkdir(parents=True, exist_ok=True)

    if args.preview:
        post = next_post(mark_used=False)
        path = create_quote_card(
            quote=post["image_quote"],
            subtitle=post["image_sub"],
            brand=post["brand"],
            series=post["series_name"],
            outfile=MEDIA_DIR / f"{post['id']}.png",
        )
        print(f"Series: {post['series_name']}")
        print(f"Next: {post['id']} — {post['hook']}")
        print(f"Image: {path}")
        print("-" * 40)
        print(post["caption"])
        return

    if args.once:
        run_thursday_post(force=args.force)
        return

    start_scheduler()


if __name__ == "__main__":
    main()
