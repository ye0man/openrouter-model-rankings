#!/usr/bin/env python3
"""Build the published site: the JSON feed, and a page that sends visitors to jakedat.com."""

from __future__ import annotations

import json
import logging
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
PUBLIC_DIR = BASE_DIR / "public"
PUBLIC_DIR.mkdir(exist_ok=True)

SITE_URL = "https://www.jakedat.com/projects/openrouter-model-rankings"

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
logger = logging.getLogger(__name__)

# The script keeps the query and hash. The meta refresh cannot, so it only runs
# without JavaScript, where it has no script to race.
REDIRECT_HTML = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>OpenRouter Model Rankings has moved</title>
  <link rel="canonical" href="{SITE_URL}" />
  <script>location.replace("{SITE_URL}" + location.search + location.hash);</script>
  <noscript><meta http-equiv="refresh" content="0; url={SITE_URL}" /></noscript>
</head>
<body>
  <p>The rankings have moved to <a href="{SITE_URL}">jakedat.com/projects/openrouter-model-rankings</a>.</p>
</body>
</html>
"""


def load_data() -> dict:
    path = DATA_DIR / "rankings.json"
    with path.open("r", encoding="utf-8") as f:
        return json.load(f)


def write_feed(data: dict) -> None:
    """Publish the rankings as compact JSON for pages on other sites.

    The ``models`` catalog is left out: it is more than half the file, no page
    reads it, and every ranking row already carries its own prices and features.
    """
    feed = {key: value for key, value in data.items() if key != "models"}
    path = PUBLIC_DIR / "rankings.json"
    path.write_text(json.dumps(feed, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    logger.info(f"Wrote {path}")


def main() -> int:
    write_feed(load_data())
    path = PUBLIC_DIR / "index.html"
    path.write_text(REDIRECT_HTML, encoding="utf-8")
    logger.info(f"Wrote {path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
