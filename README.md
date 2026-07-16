# Thursday Truths — Instagram Auto-Poster

Automates a weekly Instagram post for [@hnfathima](https://www.instagram.com/hnfathima) every **Thursday at 4:40 PM**.

## The idea

Your brand is nutrition + sustainable fat loss (certified nutritionist / coach who lost 20kg). Instead of repeating generic tip dumps, this bot runs a series called **Thursday Truths**:

| Style upgrade | What it does |
|---|---|
| Hook-first captions | Stops the scroll in line 1 |
| Myth-busting + real-life | Matches your no-fad-diet positioning |
| Soft CTAs | Comment keywords / DM prompts / consult nudge |
| Branded quote cards | Auto-generated 1080×1080 graphics |

Content rotates through 8 posts in `content/captions.json` — edit or add more anytime.

## Safety (read this)

Instagram automation via Selenium can break Meta’s rules and risk temporary blocks or bans. This project defaults to **dry-run** (fills the post, does **not** click Share).

For a real business account long-term, prefer the official [Instagram Graph API](https://developers.facebook.com/docs/instagram-platform/instagram-graph-api) (Business/Creator + Facebook Page).

## Setup

```bash
cd "Custom automation"
pip install -r requirements.txt
copy .env.example .env
```

Edit `.env`:

- `IG_USERNAME` / `IG_PASSWORD`
- Keep `DRY_RUN=true` for the first tests
- `TIMEZONE=Asia/Dubai` (change if needed)
- `POST_TIME=16:40`

## Commands

Preview next caption + generate image (no login):

```bash
python main.py --preview
```

Dry-run one full Selenium cycle now:

```bash
python main.py --once --force
```

Go live (after testing): set `DRY_RUN=false` in `.env`, then:

```bash
python main.py --once --force
```

Leave the scheduler running (posts every Thursday 16:40):

```bash
python main.py
```

On Windows, you can also create a Task Scheduler job that starts `python main.py` at login so it keeps running.

## Project layout

```
main.py                  # scheduler + CLI
instagram_poster.py      # Selenium login → create → upload → caption → share
content_engine.py        # rotates Thursday Truths captions
generate_quote_image.py  # branded square cards
content/captions.json    # your post bank
content/media/           # generated images
logs/                    # state + bot log
```

## Customize content

Edit `content/captions.json`. Each post needs:

- `hook` — short scroll-stopper
- `caption` — full Instagram text
- `image_quote` / `image_sub` — text drawn on the graphic
