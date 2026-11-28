#!/usr/bin/env python3
"""Generate Alpine Glacier & Mirrored Visor SVGs for github.com/maloqab.

Produces dark & light adaptive SVGs:
  - assets/hero-{dark,light}.svg
  - assets/visor-{dark,light}.svg
  - assets/topo-{dark,light}.svg
  - assets/altimeter-{dark,light}.svg  (live 52-week GitHub contributions, synced daily)
"""

from __future__ import annotations

import argparse
import base64
import json
import math
import os
import re
import subprocess
import urllib.request
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
FONTS_DIR = ROOT / "scripts" / "fonts"
ASSETS_DIR = ROOT / "assets"


def fb64(name: str) -> str:
    return base64.b64encode((FONTS_DIR / name).read_bytes()).decode("ascii")


ARCHIVO = fb64("archivo-700.woff2")
IT3 = fb64("inter-tight-300.woff2")
MONO4 = fb64("ibm-plex-mono-400.woff2")


def css(*used: str) -> str:
    parts = []
    if "disp" in used:
        parts.append(
            f"@font-face{{font-family:'AR';font-weight:700;src:url(data:font/woff2;base64,{ARCHIVO}) format('woff2')}}"
            ".f-disp{font-family:'AR','Archivo',-apple-system,sans-serif;font-weight:700}"
        )
    if "light" in used:
        parts.append(
            f"@font-face{{font-family:'IT3';font-weight:300;src:url(data:font/woff2;base64,{IT3}) format('woff2')}}"
            ".f-light{font-family:'IT3','Inter Tight',-apple-system,sans-serif;font-weight:300}"
        )
    if "mono" in used:
        parts.append(
            f"@font-face{{font-family:'JM4';font-weight:400;src:url(data:font/woff2;base64,{MONO4}) format('woff2')}}"
            ".f-mono{font-family:'JM4','IBM Plex Mono',Menlo,monospace;font-weight:400}"
        )
    return "<style>" + "".join(parts) + "</style>"


def fetch_profile_contributions(user: str) -> tuple[int, list[int]]:
    """Fetch exact profile-page contribution total and weekly buckets with zero auth."""
    req = urllib.request.Request(
        f"https://github.com/users/{user}/contributions",
        headers={
            "User-Agent": "maloqab-alpine-altimeter",
            "Accept": "text/html",
        },
    )
    with urllib.request.urlopen(req, timeout=12) as resp:
        html = resp.read().decode("utf-8", errors="replace")

    id_to_date = dict(
        re.findall(
            r'id="(contribution-day-component-[\d-]+)"[^>]*data-date="(\d{4}-\d{2}-\d{2})"',
            html,
        )
    )
    if not id_to_date:
        pairs = re.findall(
            r'data-date="(\d{4}-\d{2}-\d{2})"[^>]*id="(contribution-day-component-[\d-]+)"',
            html,
        )
        id_to_date = {cid: d for d, cid in pairs}

    days: dict[str, int] = {}
    for cid, txt in re.findall(
        r'<tool-tip[^>]*for="(contribution-day-component-[\d-]+)"[^>]*>(.*?)</tool-tip>',
        html,
        re.S,
    ):
        d = id_to_date.get(cid)
        if not d:
            continue
        cm = re.search(r"(\d+)\s+contribution", txt)
        days[d] = int(cm.group(1)) if cm else 0

    if not days:
        raise ValueError("Could not parse contribution days from profile HTML")

    ordered_counts = [c for _, c in sorted(days.items())]
    weekly = [sum(ordered_counts[i : i + 7]) for i in range(0, len(ordered_counts), 7)]

    hm = re.search(r"([\d,]+)\s+contributions?\s+in the last year", html)
    total = int(hm.group(1).replace(",", "")) if hm else sum(ordered_counts)
    return total, weekly


def fetch_contributions(user: str) -> dict[str, Any]:
    query = """
    query($login: String!) {
      user(login: $login) {
        contributionsCollection {
          contributionCalendar {
            totalContributions
            weeks {
              contributionDays {
                contributionCount
                date
              }
            }
          }
        }
      }
    }
    """
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    if token:
        payload = json.dumps({"query": query, "variables": {"login": user}}).encode("utf-8")
        req = urllib.request.Request(
            "https://api.github.com/graphql",
            data=payload,
            headers={
                "Authorization": f"Bearer {token}",
                "Content-Type": "application/json",
                "User-Agent": "maloqab-alpine-sync",
            },
        )
        with urllib.request.urlopen(req, timeout=20) as resp:
            return json.loads(resp.read().decode("utf-8"))
    out = subprocess.check_output(
        ["gh", "api", "graphql", "-f", f"login={user}", "-f", f"query={query}"],
        text=True,
    )
    return json.loads(out)


def build_hero(mode: str) -> str:
    dark = mode == "dark"
    ink = "#F1F5F9" if dark else "#0F172A"
    muted = "#94A3B8" if dark else "#475569"
    cobalt = "#3B82F6" if dark else "#2563EB"
    ice = "#7DD3FC" if dark else "#0284C7"

    r_ticks = []
    for i in range(13):
        y = 18 + i * 5.2
        major = i in (0, 6, 12)
        w = 13 if major else (8 if i % 2 == 0 else 5)
        op = "0.95" if major else "0.52"
        r_ticks.append(
            f'<line x1="470" y1="{y:.1f}" x2="{470 + w}" y2="{y:.1f}" stroke="{cobalt}" stroke-width="{1.3 if major else 0.9}" opacity="{op}"/>'
        )
    l_ticks = []
    for i in range(5):
        y = 58 + i * 5.2
        major = i in (0, 4)
        w = 11 if major else 6
        op = "0.85" if major else "0.45"
        l_ticks.append(
            f'<line x1="{388 - w}" y1="{y:.1f}" x2="388" y2="{y:.1f}" stroke="{cobalt}" stroke-width="{1.2 if major else 0.9}" opacity="{op}"/>'
        )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="860" height="114" viewBox="0 0 860 114" role="img" aria-label="M @maloqab — Alpine Glacier">
{css('disp', 'mono')}
{''.join(l_ticks)}
<text x="430" y="80" text-anchor="middle" class="f-disp" font-size="74" fill="{ink}" letter-spacing="-2">M</text>
<line x1="470" y1="18" x2="470" y2="81" stroke="{cobalt}" stroke-width="0.9" opacity="0.35"/>
{''.join(r_ticks)}
<polygon points="467,18 463,15.5 463,20.5" fill="{ice}">
  <animateTransform attributeName="transform" type="translate" values="0,6; 0,48; 0,24; 0,56; 0,6" keyTimes="0;0.34;0.62;0.84;1" dur="10s" repeatCount="indefinite"/>
</polygon>
<text x="430" y="104" text-anchor="middle" class="f-mono" font-size="13.5" fill="{muted}" letter-spacing="0.5">@maloqab</text>
</svg>
"""


def build_visor(mode: str) -> str:
    dark = mode == "dark"
    frame_a = "#29303D" if dark else "#CBD5E1"
    frame_b = "#171C25" if dark else "#94A3B8"
    frame_rim = "#475569" if dark else "#F8FAFC"
    frame_out = "#090C12" if dark else "#64748B"
    strap_col = "#1D222D" if dark else "#94A3B8"

    goggle_outer = (
        "M 430,20 "
        "C 562,20 676,34 734,62 "
        "C 758,74 772,96 772,126 "
        "L 770,192 "
        "C 768,236 734,274 670,288 "
        "C 618,300 564,296 522,272 "
        "C 488,252 466,204 430,204 "
        "C 394,204 372,252 338,272 "
        "C 296,296 242,300 190,288 "
        "C 126,274 92,236 90,192 "
        "L 88,126 "
        "C 88,96 102,74 126,62 "
        "C 184,34 298,20 430,20 Z"
    )
    goggle_cobalt = (
        "M 430,36 "
        "C 554,36 662,48 716,74 "
        "C 736,84 748,104 748,128 "
        "L 746,188 "
        "C 744,226 714,260 658,272 "
        "C 612,282 566,278 528,256 "
        "C 494,236 472,188 430,188 "
        "C 388,188 366,236 332,256 "
        "C 294,278 248,282 202,272 "
        "C 146,260 116,226 114,188 "
        "L 112,128 "
        "C 112,104 124,84 144,74 "
        "C 198,48 306,36 430,36 Z"
    )
    goggle_lens = (
        "M 430,43 "
        "C 548,43 654,54 706,79 "
        "C 724,88 736,106 736,129 "
        "L 734,186 "
        "C 732,221 704,252 652,264 "
        "C 610,273 566,270 531,249 "
        "C 496,228 474,180 430,180 "
        "C 386,180 364,228 329,249 "
        "C 294,270 250,273 208,264 "
        "C 156,252 128,221 126,186 "
        "L 124,129 "
        "C 124,106 136,88 154,79 "
        "C 206,54 312,43 430,43 Z"
    )

    sky_contours = []
    for k in range(1, 14):
        rx = 26 + k * 24
        ry = 18 + k * 15
        pts = []
        for j in range(36):
            ang = math.radians(-20 + j * 6.5)
            wob = 1.0 + 0.08 * math.sin(ang * 3.0 + k * 0.4) + 0.05 * math.cos(ang * 5.0 - k * 0.25)
            x = 248 + rx * wob * math.cos(ang)
            y = 42 + ry * wob * math.sin(ang)
            pts.append(f"{x:.1f},{y:.1f}")
        op = max(0.08, 0.36 - k * 0.02)
        sky_contours.append(
            f'<path d="M {" L ".join(pts)}" fill="none" stroke="#BAE6FD" stroke-width="0.85" opacity="{op:.2f}"/>'
        )

    snow_specs = [
        (182, 72, 1.3, 9.2, 0.0), (235, 96, 1.0, 11.4, 2.1), (290, 64, 1.5, 8.6, 4.3),
        (356, 82, 1.1, 10.2, 1.2), (412, 58, 1.6, 8.0, 3.5), (468, 76, 1.2, 11.8, 0.8),
        (518, 62, 1.8, 7.8, 5.1), (562, 88, 1.1, 9.6, 2.7), (610, 68, 1.5, 8.8, 1.5),
        (658, 92, 1.2, 10.6, 4.0), (694, 78, 1.4, 9.0, 6.2), (210, 140, 1.0, 12.0, 3.0),
        (320, 126, 1.3, 9.8, 5.5), (484, 118, 1.5, 8.4, 2.3), (596, 128, 1.2, 10.4, 0.4),
        (672, 142, 1.1, 11.2, 3.8), (156, 116, 1.2, 9.4, 1.9), (446, 94, 1.0, 12.2, 6.8),
    ]
    snow_els = []
    for sx, sy, sr, dur, beg in snow_specs:
        snow_els.append(
            f'<circle cx="{sx}" cy="{sy}" r="{sr}" fill="#F8FAFC" opacity="0">'
            f'<animate attributeName="cy" values="{sy - 28};{sy + 145}" dur="{dur}s" begin="-{beg}s" repeatCount="indefinite"/>'
            f'<animate attributeName="cx" values="{sx};{sx - 26}" dur="{dur}s" begin="-{beg}s" repeatCount="indefinite"/>'
            f'<animate attributeName="opacity" values="0;0.75;0.55;0" keyTimes="0;0.18;0.82;1" dur="{dur}s" begin="-{beg}s" repeatCount="indefinite"/>'
            f"</circle>"
        )

    mountains = """
    <polygon points="116,248 212,158 296,214 388,136 476,184 558,130 658,208 744,148 744,282 116,282" fill="#132554" opacity="0.85"/>
    <polygon points="122,226 196,174 236,192 204,264 122,264" fill="url(#snow-hi)"/>
    <polygon points="196,174 236,192 268,244 204,264" fill="url(#cobalt-mid)"/>
    <polygon points="148,274 342,152 428,78 408,132 432,146 374,174 286,274" fill="url(#snow-hi)"/>
    <polygon points="286,274 374,174 408,132 396,178 338,274" fill="url(#ice-mid)"/>
    <polygon points="428,78 498,176 534,264 338,274 396,178 432,146 408,132" fill="url(#cobalt-deep)"/>
    <polygon points="428,78 474,146 446,182 408,132" fill="url(#cobalt-bright)" opacity="0.88"/>
    <polygon points="434,274 522,174 592,132 612,188 576,274" fill="url(#snow-hi)"/>
    <polygon points="484,274 548,188 592,132 586,204 532,274" fill="url(#ice-soft)" opacity="0.72"/>
    <polygon points="592,132 652,182 732,248 732,278 576,274 612,188" fill="url(#cobalt-deep)"/>
    <polygon points="592,132 634,178 606,216 612,188" fill="url(#cobalt-bright)" opacity="0.9"/>
    <polygon points="694,218 742,166 742,246 710,248" fill="url(#snow-hi)" opacity="0.9"/>
    <polygon points="122,242 246,198 334,244 260,282 122,282" fill="url(#snow-shelf)" opacity="0.92"/>
    <polygon points="246,198 334,244 366,278 260,282" fill="url(#cobalt-mid)" opacity="0.78"/>
    """

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="860" height="314" viewBox="0 0 860 314" role="img" aria-label="Cobalt mirrored ski-goggle visor reflecting snowy Alpine peaks and drifting snow">
<defs>
  <linearGradient id="g-frame-{mode}" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0%" stop-color="{frame_a}"/>
    <stop offset="55%" stop-color="{frame_b}"/>
    <stop offset="100%" stop-color="{frame_a}"/>
  </linearGradient>
  <linearGradient id="g-cobalt-rim" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0%" stop-color="#60A5FA"/>
    <stop offset="35%" stop-color="#2563EB"/>
    <stop offset="70%" stop-color="#1D4ED8"/>
    <stop offset="100%" stop-color="#38BDF8"/>
  </linearGradient>
  <linearGradient id="lens-sky" x1="0.2" y1="0" x2="0.85" y2="1">
    <stop offset="0%" stop-color="#132245"/>
    <stop offset="48%" stop-color="#1D3E8A"/>
    <stop offset="100%" stop-color="#0B183B"/>
  </linearGradient>
  <linearGradient id="snow-hi" x1="0" y1="0" x2="0.8" y2="1">
    <stop offset="0%" stop-color="#FFFFFF"/>
    <stop offset="65%" stop-color="#E2F1FE"/>
    <stop offset="100%" stop-color="#BAE6FD"/>
  </linearGradient>
  <linearGradient id="snow-shelf" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0%" stop-color="#F8FAFC"/>
    <stop offset="100%" stop-color="#C8E4FB"/>
  </linearGradient>
  <linearGradient id="ice-mid" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0%" stop-color="#93C5FD"/>
    <stop offset="100%" stop-color="#3B82F6"/>
  </linearGradient>
  <linearGradient id="ice-soft" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0%" stop-color="#E0F2FE"/>
    <stop offset="100%" stop-color="#93C5FD"/>
  </linearGradient>
  <linearGradient id="cobalt-bright" x1="0" y1="0" x2="0.6" y2="1">
    <stop offset="0%" stop-color="#60A5FA"/>
    <stop offset="55%" stop-color="#2563EB"/>
    <stop offset="100%" stop-color="#1E40AF"/>
  </linearGradient>
  <linearGradient id="cobalt-mid" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0%" stop-color="#3B82F6"/>
    <stop offset="100%" stop-color="#1D4ED8"/>
  </linearGradient>
  <linearGradient id="cobalt-deep" x1="0" y1="0" x2="0.4" y2="1">
    <stop offset="0%" stop-color="#2563EB"/>
    <stop offset="52%" stop-color="#1D4ED8"/>
    <stop offset="100%" stop-color="#102561"/>
  </linearGradient>
  <linearGradient id="visor-sheen" x1="0" y1="0" x2="1" y2="0">
    <stop offset="0%" stop-color="#FFFFFF" stop-opacity="0"/>
    <stop offset="48%" stop-color="#BAE6FD" stop-opacity="0.22"/>
    <stop offset="54%" stop-color="#FFFFFF" stop-opacity="0.34"/>
    <stop offset="100%" stop-color="#FFFFFF" stop-opacity="0"/>
  </linearGradient>
  <linearGradient id="static-glare" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0%" stop-color="#BAE6FD" stop-opacity="0.22"/>
    <stop offset="45%" stop-color="#3B82F6" stop-opacity="0.06"/>
    <stop offset="100%" stop-color="#0F172A" stop-opacity="0"/>
  </linearGradient>
  <filter id="g-sh-{mode}" x="-10%" y="-10%" width="120%" height="130%">
    <feDropShadow dx="0" dy="10" stdDeviation="10" flood-color="#020617" flood-opacity="{ '0.62' if dark else '0.18' }"/>
  </filter>
  <clipPath id="lens-clip-{mode}">
    <path d="{goggle_lens}"/>
  </clipPath>
</defs>

<path d="M 64,116 L 96,104 L 96,204 L 64,192 Z" fill="{strap_col}" stroke="{frame_out}" stroke-width="1.2"/>
<path d="M 796,116 L 764,104 L 764,204 L 796,192 Z" fill="{strap_col}" stroke="{frame_out}" stroke-width="1.2"/>

<g filter="url(#g-sh-{mode})">
  <path d="{goggle_outer}" fill="url(#g-frame-{mode})" stroke="{frame_out}" stroke-width="1.8"/>
  <path d="{goggle_outer}" fill="none" stroke="{frame_rim}" stroke-opacity="0.45" stroke-width="1"/>
</g>

<path d="{goggle_cobalt}" fill="none" stroke="url(#g-cobalt-rim)" stroke-width="3.5" opacity="0.92"/>
<path d="{goggle_lens}" fill="url(#lens-sky)"/>

<g clip-path="url(#lens-clip-{mode})">
  <g>
    <animateTransform attributeName="transform" type="translate" values="0,0; 6,-3; 0,0" dur="14s" repeatCount="indefinite"/>
    {''.join(sky_contours)}
  </g>
  {mountains}
  <polygon points="340,30 580,30 410,286 190,286" fill="url(#static-glare)"/>
  {''.join(snow_els)}
  <rect x="-180" y="20" width="160" height="270" transform="skewX(-24)" fill="url(#visor-sheen)">
    <animate attributeName="x" values="-180;940;940" keyTimes="0;0.34;1" dur="9.5s" repeatCount="indefinite"/>
  </rect>
</g>

<path d="{goggle_lens}" fill="none" stroke="#93C5FD" stroke-opacity="0.52" stroke-width="1.2"/>
</svg>
"""


def build_topo(mode: str) -> str:
    dark = mode == "dark"
    bg = "#131822" if dark else "#F1F5FA"
    border = "#283448" if dark else "#CBD5E1"
    line_col = "#93C5FD" if dark else "#2563EB"
    snow_col = "#E2E8F0" if dark else "#1E293B"
    cobalt = "#3B82F6" if dark else "#2563EB"
    ice = "#7DD3FC" if dark else "#0284C7"

    contours = []
    peaks = [
        (211.0, 88.0, 12, 8.2, 1.25, 0.92, 0.8),
        (58.0, 118.0, 11, 10.5, 1.35, 1.10, 2.4),
        (366.0, 56.0, 11, 10.5, 1.30, 1.05, 4.1),
    ]
    for cx, cy, cnt, step, sxs, sys, seed in peaks:
        for k in range(1, cnt + 1):
            r = 7.0 + k * step
            pts = []
            for j in range(48):
                ang = (2.0 * math.pi * j) / 48.0
                wob = 1.0 + 0.14 * math.sin(ang * 3.0 + seed + k * 0.18) + 0.08 * math.cos(ang * 5.0 - seed)
                x = cx + r * sxs * wob * math.cos(ang)
                y = cy + r * sys * wob * math.sin(ang)
                pts.append(f"{x:.1f},{y:.1f}")
            op = max(0.14, 0.58 - k * 0.03)
            col = snow_col if k % 3 == 0 else line_col
            contours.append(
                f'<path d="M {" L ".join(pts)} Z" fill="none" stroke="{col}" stroke-width="0.85" opacity="{op:.2f}"/>'
            )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="422" height="176" viewBox="0 0 422 176" role="img" aria-label="Alpine topographic contour map and rotating compass reticle">
{css('mono')}
<defs>
  <clipPath id="topo-clip-{mode}">
    <rect x="1" y="1" width="420" height="174" rx="14"/>
  </clipPath>
  <radialGradient id="topo-vig-{mode}" cx="0.5" cy="0.5" r="0.65">
    <stop offset="45%" stop-color="{bg}" stop-opacity="0"/>
    <stop offset="100%" stop-color="{bg}" stop-opacity="0.72"/>
  </radialGradient>
</defs>

<rect x="0.5" y="0.5" width="421" height="175" rx="14" fill="{bg}" stroke="{border}" stroke-width="1.2"/>

<g clip-path="url(#topo-clip-{mode})">
  {''.join(contours)}
  <rect width="422" height="176" fill="url(#topo-vig-{mode})"/>
  <g transform="translate(211, 88)">
    <circle r="64" fill="none" stroke="{snow_col}" stroke-opacity="0.45" stroke-width="1.1"/>
    <circle r="54" fill="none" stroke="{cobalt}" stroke-opacity="0.45" stroke-width="0.8" stroke-dasharray="2 4"/>
    <g>
      <animateTransform attributeName="transform" type="rotate" values="-18;24;-10;16;-18" dur="16s" repeatCount="indefinite"/>
      <polygon points="0,-64 -3.5,-56 3.5,-56" fill="{ice}"/>
      <line x1="0" y1="-54" x2="0" y2="-40" stroke="{ice}" stroke-width="1.4"/>
      <line x1="0" y1="44" x2="0" y2="54" stroke="{cobalt}" stroke-width="1"/>
      <line x1="-54" y1="0" x2="-44" y2="0" stroke="{cobalt}" stroke-width="1"/>
      <line x1="44" y1="0" x2="54" y2="0" stroke="{cobalt}" stroke-width="1"/>
    </g>
    <text x="0" y="-68" text-anchor="middle" class="f-mono" font-size="8.5" fill="{ice}">N</text>
    <text x="0" y="76" text-anchor="middle" class="f-mono" font-size="8.5" fill="{snow_col}" opacity="0.6">S</text>
    <text x="73" y="3" text-anchor="middle" class="f-mono" font-size="8.5" fill="{snow_col}" opacity="0.6">E</text>
    <text x="-73" y="3" text-anchor="middle" class="f-mono" font-size="8.5" fill="{snow_col}" opacity="0.6">W</text>
    <circle r="3" fill="{ice}">
      <animate attributeName="opacity" values="1;0.35;1" dur="2.8s" repeatCount="indefinite"/>
    </circle>
  </g>
</g>
</svg>
"""


def build_altimeter(total: int, weekly: list[int], mode: str) -> str:
    dark = mode == "dark"
    bg_a = "#1A2230" if dark else "#F8FAFC"
    bg_b = "#111620" if dark else "#E6EFFA"
    border = "#2D3B52" if dark else "#CBD5E1"
    ink = "#F1F5F9" if dark else "#0F172A"
    muted = "#7B8CA6" if dark else "#64748B"
    cobalt = "#3B82F6" if dark else "#2563EB"
    ice = "#7DD3FC" if dark else "#0284C7"

    vals = weekly[-52:] if len(weekly) >= 52 else ([0] * (52 - len(weekly)) + weekly)
    max_v = max(max(vals), 1)
    x0, x1 = 238.0, 372.0
    y0, y1 = 44.0, 142.0
    pts = []
    for i, v in enumerate(vals):
        x = x0 + (x1 - x0) * (i / max(len(vals) - 1, 1))
        norm = math.sqrt(v / max_v) if v > 0 else 0.04
        y = y1 - norm * (y1 - y0)
        pts.append((x, y))
    poly_pts = " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
    area_d = f"M {x0:.1f},{y1:.1f} L " + " L ".join(f"{x:.1f},{y:.1f}" for x, y in pts) + f" L {x1:.1f},{y1:.1f} Z"
    last_x, last_y = pts[-1]

    ruler = []
    for i in range(25):
        y = 24 + i * 5.3
        major = i % 5 == 0
        w = 13 if major else 6
        op = "0.78" if major else "0.38"
        ruler.append(
            f'<line x1="{404 - w}" y1="{y:.1f}" x2="404" y2="{y:.1f}" stroke="{ice if major else muted}" stroke-width="{1.1 if major else 0.8}" opacity="{op}"/>'
        )

    total_fmt = f"{total:,}"

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="422" height="176" viewBox="0 0 422 176" role="img" aria-label="Alpine altimeter reading {total_fmt} contributions over 52 weeks">
{css('light', 'mono')}
<defs>
  <linearGradient id="alt-bg-{mode}" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0%" stop-color="{bg_a}"/>
    <stop offset="100%" stop-color="{bg_b}"/>
  </linearGradient>
  <linearGradient id="snowline-fill-{mode}" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0%" stop-color="{ice}" stop-opacity="{ '0.45' if dark else '0.52' }"/>
    <stop offset="60%" stop-color="{cobalt}" stop-opacity="{ '0.18' if dark else '0.22' }"/>
    <stop offset="100%" stop-color="{cobalt}" stop-opacity="0.01"/>
  </linearGradient>
</defs>

<rect x="0.5" y="0.5" width="421" height="175" rx="14" fill="url(#alt-bg-{mode})" stroke="{border}" stroke-width="1.2"/>
<line x1="22" y1="1.5" x2="400" y2="1.5" stroke="#BAE6FD" stroke-opacity="{ '0.35' if dark else '0.9' }" stroke-width="1.2"/>

<text x="28" y="42" class="f-mono" font-size="9.5" fill="{muted}" letter-spacing="1.5">ALTITUDE · 52W</text>
<text x="28" y="110" class="f-light" font-size="60" fill="{ink}" letter-spacing="-2">{total_fmt}</text>
<text x="30" y="138" class="f-mono" font-size="10" fill="{ice}" letter-spacing="1.2">CONTRIBUTIONS</text>

<line x1="222" y1="24" x2="222" y2="152" stroke="{border}" stroke-width="1"/>

<path d="{area_d}" fill="url(#snowline-fill-{mode})"/>
<polyline points="{poly_pts}" fill="none" stroke="{ice}" stroke-width="1.8" stroke-linejoin="round" stroke-linecap="round"/>

<circle cx="{last_x:.1f}" cy="{last_y:.1f}" r="5.5" fill="{ice}" opacity="0.25">
  <animate attributeName="r" values="3.5;7;3.5" dur="2.6s" repeatCount="indefinite"/>
  <animate attributeName="opacity" values="0.35;0.05;0.35" dur="2.6s" repeatCount="indefinite"/>
</circle>
<circle cx="{last_x:.1f}" cy="{last_y:.1f}" r="2.6" fill="#FFFFFF" stroke="{cobalt}" stroke-width="1"/>

{''.join(ruler)}
<polygon points="384,{last_y:.1f} 389,{last_y - 3:.1f} 389,{last_y + 3:.1f}" fill="{cobalt}">
  <animateTransform attributeName="transform" type="translate" values="0,0; 0,-4; 0,0" dur="3.5s" repeatCount="indefinite"/>
</polygon>
</svg>
"""


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--user", default="maloqab")
    parser.add_argument("--input", default=None, help="Optional cached GraphQL JSON file")
    parser.add_argument("--altimeter-only", action="store_true", help="Only regenerate live altimeter SVGs")
    args = parser.parse_args()

    if args.input:
        data = json.loads(Path(args.input).read_text(encoding="utf-8"))
        cal = data["data"]["user"]["contributionsCollection"]["contributionCalendar"]
        total = int(cal["totalContributions"])
        weekly = [sum(d["contributionCount"] for d in w["contributionDays"]) for w in cal["weeks"]]
    else:
        try:
            total, weekly = fetch_profile_contributions(args.user)
        except Exception:
            data = fetch_contributions(args.user)
            cal = data["data"]["user"]["contributionsCollection"]["contributionCalendar"]
            total = int(cal["totalContributions"])
            weekly = [sum(d["contributionCount"] for d in w["contributionDays"]) for w in cal["weeks"]]

    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    for mode in ("dark", "light"):
        if not args.altimeter_only:
            (ASSETS_DIR / f"hero-{mode}.svg").write_text(build_hero(mode), encoding="utf-8")
            (ASSETS_DIR / f"visor-{mode}.svg").write_text(build_visor(mode), encoding="utf-8")
            (ASSETS_DIR / f"topo-{mode}.svg").write_text(build_topo(mode), encoding="utf-8")
        (ASSETS_DIR / f"altimeter-{mode}.svg").write_text(build_altimeter(total, weekly, mode), encoding="utf-8")
    print(f"Generated Alpine Glacier SVGs: total={total:,}, weeks={len(weekly)}")


if __name__ == "__main__":
    main()
