"""Live Alpine Altimeter SVG endpoint for github.com/maloqab.

Serves real-time 52-week contribution count and snowline curve directly from
GitHub's public profile contributions endpoint (zero tokens required) with
60-second edge + Camo caching and automatic static fallback.
"""

from __future__ import annotations

import hashlib
import sys
from http.server import BaseHTTPRequestHandler
from pathlib import Path
from urllib.parse import parse_qs, urlparse

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.generate_alpine import build_altimeter, fetch_profile_contributions  # noqa: E402

GITHUB_USER = "maloqab"


class handler(BaseHTTPRequestHandler):
    def do_GET(self) -> None:  # noqa: N802
        qs = parse_qs(urlparse(self.path).query)
        mode = (qs.get("theme", ["dark"])[0] or "dark").lower()
        if mode not in ("dark", "light"):
            mode = "dark"

        try:
            total, weekly = fetch_profile_contributions(GITHUB_USER)
            svg = build_altimeter(total, weekly, mode)
            cache_header = "public, max-age=60, s-maxage=60, stale-while-revalidate=300"
            source_header = "live"
        except Exception:
            fallback = ROOT / "assets" / f"altimeter-{mode}.svg"
            svg = fallback.read_text(encoding="utf-8")
            total = -1
            cache_header = "public, max-age=30"
            source_header = "fallback"

        body = svg.encode("utf-8")
        etag = f'"{hashlib.sha256(body).hexdigest()[:16]}"'

        self.send_response(200)
        self.send_header("Content-Type", "image/svg+xml; charset=utf-8")
        self.send_header("Cache-Control", cache_header)
        self.send_header("ETag", etag)
        self.send_header("X-Altimeter-Source", source_header)
        if total >= 0:
            self.send_header("X-Altimeter-Total", str(total))
        self.end_headers()
        self.wfile.write(body)
