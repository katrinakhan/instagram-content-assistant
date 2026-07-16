"""Pick the next Thursday Truths post and build the final caption."""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CAPTIONS_PATH = ROOT / "content" / "captions.json"
STATE_PATH = ROOT / "logs" / "post_state.json"


def load_captions() -> dict:
    with CAPTIONS_PATH.open(encoding="utf-8") as f:
        return json.load(f)


def load_state() -> dict:
    if not STATE_PATH.exists():
        return {"next_index": 0, "posted_ids": []}
    with STATE_PATH.open(encoding="utf-8") as f:
        return json.load(f)


def save_state(state: dict) -> None:
    STATE_PATH.parent.mkdir(parents=True, exist_ok=True)
    with STATE_PATH.open("w", encoding="utf-8") as f:
        json.dump(state, f, indent=2)


def build_caption(post: dict, hashtags: list[str]) -> str:
    tags = " ".join(hashtags)
    return f"{post['caption'].rstrip()}\n\n.\n.\n.\n{tags}"


def next_post(mark_used: bool = False) -> dict:
    """Return the next rotating post. Optionally advance the pointer."""
    data = load_captions()
    posts = data["posts"]
    state = load_state()
    index = state.get("next_index", 0) % len(posts)
    post = posts[index]
    caption = build_caption(post, data["hashtags"])

    result = {
        "id": post["id"],
        "hook": post["hook"],
        "caption": caption,
        "image_quote": post["image_quote"],
        "image_sub": post["image_sub"],
        "series_name": data["series_name"],
        "brand": data["brand"],
        "index": index,
    }

    if mark_used:
        state["next_index"] = (index + 1) % len(posts)
        posted = state.setdefault("posted_ids", [])
        posted.append(post["id"])
        save_state(state)

    return result


if __name__ == "__main__":
    preview = next_post(mark_used=False)
    print(f"Next post: {preview['id']} — {preview['hook']}")
    print("-" * 40)
    print(preview["caption"])
