#!/usr/bin/env python3
"""Generate Dieter Rams / Teenage Engineering Dual Reel-to-Reel Tape Deck SVGs
synced to real live GitHub contribution data (mechanical counter + 52-week waveform).
"""

from __future__ import annotations

import argparse
import base64
import json
import math
import os
import subprocess
import urllib.request
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
FONTS_DIR = ROOT / "scripts" / "fonts"
ASSETS_DIR = ROOT / "assets"

MONO5_B64 = base64.b64encode((FONTS_DIR / "ibm-plex-mono-500.woff2").read_bytes()).decode("ascii")
MONO4_B64 = base64.b64encode((FONTS_DIR / "ibm-plex-mono-400.woff2").read_bytes()).decode("ascii")

THEMES = {
    "dark": {
        "chassis_top": "#27292C",
        "chassis_bot": "#1C1E21",
        "chassis_rim": "#3B3E43",
        "chassis_outer": "#0B0C0E",
        "drop": "#06080A",
        "well": "#101113",
        "well_rim": "#2E3136",
        "screw_ring": "#131416",
        "screw_face": "#2B2E32",
        "screw_slot": "#0B0C0E",
        "head_top": "#2E3136",
        "head_bot": "#1B1D20",
        "tape": "#0F1012",
        "tape_edge": "#393C42",
        "orange": "#FF4F00",
        "orange_hi": "#FF7235",
        "orange_lo": "#A63200",
        "wave_white": "#ECE9E0",
        "drum_bg": "#0A0B0D",
        "drum_hi": "#1D1F23",
        "drum_ink": "#ECE9E0",
    },
    "light": {
        "chassis_top": "#EAE6DD",
        "chassis_bot": "#DCD7CC",
        "chassis_rim": "#FAF8F3",
        "chassis_outer": "#B8B2A5",
        "drop": "#C9C4B8",
        "well": "#C7C2B6",
        "well_rim": "#F3F0E9",
        "screw_ring": "#B8B3A7",
        "screw_face": "#D8D3C8",
        "screw_slot": "#6E6B64",
        "head_top": "#35383E",
        "head_bot": "#212327",
        "tape": "#1D1E21",
        "tape_edge": "#53565E",
        "orange": "#FF4F00",
        "orange_hi": "#FF7235",
        "orange_lo": "#A63200",
        "wave_white": "#ECE9E0",
        "drum_bg": "#0E1013",
        "drum_hi": "#23262B",
        "drum_ink": "#F2EFE8",
    },
}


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
                "User-Agent": "maloqab-profile-tape",
            },
        )
        with urllib.request.urlopen(req, timeout=20) as resp:
            return json.loads(resp.read().decode("utf-8"))
    out = subprocess.check_output(
        ["gh", "api", "graphql", "-f", f"login={user}", "-f", f"query={query}"],
        text=True,
    )
    return json.loads(out)


def screw_svg(cx: float, cy: float, t: dict[str, str], r: float = 6.2) -> str:
    return (
        f'<g transform="translate({cx:.1f},{cy:.1f})">'
        f'<circle r="{r + 2.2:.1f}" fill="{t["well"]}" opacity="0.85"/>'
        f'<circle r="{r:.1f}" fill="{t["screw_face"]}" stroke="{t["screw_ring"]}" stroke-width="1"/>'
        f'<circle r="{r * 0.56:.1f}" fill="{t["screw_slot"]}"/>'
        f'<polygon points="0,-2.6 2.3,-1.3 2.3,1.3 0,2.6 -2.3,1.3 -2.3,-1.3" fill="{t["screw_face"]}" opacity="0.55"/>'
        f"</g>"
    )


def nab_reel_svg(cx: float, cy: float, tape_pack_r: float, dur: str, phase_deg: float, t: dict[str, str], rid: str) -> str:
    """Machined 3-spoke brushed aluminum NAB reel that rotates continuously."""
    # Cutout mask for the 3 iconic trapezoidal NAB reel windows
    windows = []
    for k in range(3):
        ang = k * 120 - 90
        # Trapezoidal window from r=38 to r=74, angular half-width ~22deg
        a_in1 = math.radians(ang - 16)
        a_in2 = math.radians(ang + 16)
        a_out1 = math.radians(ang - 24)
        a_out2 = math.radians(ang + 24)
        p1 = (38 * math.cos(a_in1), 38 * math.sin(a_in1))
        p2 = (74 * math.cos(a_out1), 74 * math.sin(a_out1))
        p3 = (74 * math.cos(a_out2), 74 * math.sin(a_out2))
        p4 = (38 * math.cos(a_in2), 38 * math.sin(a_in2))
        windows.append(
            f'<path d="M {p1[0]:.1f},{p1[1]:.1f} L {p2[0]:.1f},{p2[1]:.1f} '
            f'A 74,74 0 0,1 {p3[0]:.1f},{p3[1]:.1f} L {p4[0]:.1f},{p4[1]:.1f} '
            f'A 38,38 0 0,0 {p1[0]:.1f},{p1[1]:.1f} Z" fill="#000000"/>'
        )

    # Subtle tape pack concentric grooves behind the flange
    grooves = "".join(
        f'<circle r="{rr}" fill="none" stroke="#24262A" stroke-width="0.7" opacity="0.65"/>'
        for rr in range(42, int(tape_pack_r), 5)
    )

    return f"""
    <g transform="translate({cx:.1f},{cy:.1f})">
      <defs>
        <mask id="reel-mask-{rid}">
          <circle r="84" fill="#FFFFFF"/>
          {''.join(windows)}
        </mask>
      </defs>
      <!-- Deep circular recess well -->
      <circle r="89" fill="{t['well']}" stroke="{t['well_rim']}" stroke-width="1"/>
      <!-- Dark wound magnetic tape pack visible through spokes -->
      <circle r="{tape_pack_r:.1f}" fill="#141517"/>
      {grooves}
      <!-- Drop shadow under aluminum flange -->
      <circle cx="2" cy="4" r="84" fill="#000000" opacity="0.38" mask="url(#reel-mask-{rid})"/>

      <!-- Spinning brushed aluminum NAB flange -->
      <g>
        <animateTransform attributeName="transform" type="rotate" from="{phase_deg:.0f} 0 0" to="{phase_deg + 360:.0f} 0 0" dur="{dur}" repeatCount="indefinite"/>
        <circle r="84" fill="url(#alum-flange)" mask="url(#reel-mask-{rid})"/>
        <circle r="84" fill="none" stroke="#FFFFFF" stroke-opacity="0.45" stroke-width="1"/>
        <!-- 3 tiny alignment rivets on spokes -->
        <circle cx="0" cy="-30" r="1.8" fill="#505256"/>
        <circle cx="26" cy="15" r="1.8" fill="#505256"/>
        <circle cx="-26" cy="15" r="1.8" fill="#505256"/>
        <!-- Safety-orange anodized NAB hub lock ring -->
        <circle r="27" fill="url(#hub-orange)" stroke="{t['orange_lo']}" stroke-width="1"/>
        <circle r="21" fill="url(#alum-hub)"/>
        <circle r="11" fill="{t['orange']}" stroke="#2B1206" stroke-width="1"/>
        <circle r="5.5" fill="#18191C"/>
        <!-- Spindle notch showing spin cleanly -->
        <rect x="-1.5" y="-21" width="3" height="6" rx="1" fill="#2A2B2F" opacity="0.7"/>
      </g>
    </g>
    """


def roller_svg(cx: float, cy: float, r: float = 11.5) -> str:
    return (
        f'<g transform="translate({cx:.1f},{cy:.1f})">'
        f'<circle cx="1.5" cy="2.5" r="{r + 1:.1f}" fill="#000000" opacity="0.45"/>'
        f'<circle r="{r:.1f}" fill="url(#roller-metal)" stroke="#484A50" stroke-width="0.9"/>'
        f'<circle r="{r * 0.42:.1f}" fill="#2B2D32"/>'
        f'<circle r="{r * 0.18:.1f}" fill="#8C8F96"/>'
        f"</g>"
    )


def build_tape(total: int, weekly: list[int], mode: str) -> str:
    t = THEMES[mode]
    style = (
        "<style>"
        f"@font-face{{font-family:'IPM4';font-weight:400;src:url(data:font/woff2;base64,{MONO4_B64}) format('woff2')}}"
        f"@font-face{{font-family:'IPM5';font-weight:500;src:url(data:font/woff2;base64,{MONO5_B64}) format('woff2')}}"
        ".f-mono{font-family:'IPM4','IBM Plex Mono',Menlo,monospace;font-weight:400}"
        ".f-mono5{font-family:'IPM5','IBM Plex Mono',Menlo,monospace;font-weight:500}"
        "</style>"
    )

    # Mechanical split-drum counter characters e.g. "5,703"
    chars = list(f"{total:,}")
    drum_w = 21
    drum_gap = 2
    counter_w = len(chars) * drum_w + (len(chars) - 1) * drum_gap + 10
    drums = []
    for i, ch in enumerate(chars):
        dx = 5 + i * (drum_w + drum_gap)
        drums.append(
            f'<rect x="{dx}" y="5" width="{drum_w}" height="28" rx="3" fill="url(#drum-grad-{mode})" stroke="#26282E" stroke-width="0.7"/>'
            f'<line x1="{dx}" y1="19" x2="{dx + drum_w}" y2="19" stroke="#000000" stroke-opacity="0.38" stroke-width="0.7"/>'
            f'<text x="{dx + drum_w / 2:.1f}" y="24.5" text-anchor="middle" class="f-mono5" font-size="16" fill="{t["drum_ink"]}">{ch}</text>'
        )

    # 52-week mirrored audio waveform bars from real contribution data
    vals = weekly[-52:] if len(weekly) >= 52 else ([0] * (52 - len(weekly)) + weekly)
    max_v = max(max(vals), 1)
    # Apply gentle sqrt compression so quieter active weeks still look musical alongside 648/wk peaks
    bars = []
    wx0 = 50.0
    wx1 = 366.0
    wyc = 352.0
    step = (wx1 - wx0) / max(len(vals) - 1, 1)

    for i, v in enumerate(vals):
        x = wx0 + i * step
        norm = math.sqrt(v / max_v) if v > 0 else 0.0
        half_h = max(2.2, norm * 20.5)
        # Alternate bone white and safety orange organically based on energy + rhythm (matches Comp 2!)
        if v == 0:
            col = "#36383E"
            op = "0.55"
        elif norm >= 0.52 or i % 3 == 0:
            col = t["orange"]
            op = f"{0.65 + 0.35 * norm:.2f}"
        else:
            col = t["wave_white"]
            op = f"{0.60 + 0.38 * norm:.2f}"

        # Subtle alive breathing on top-energy bars
        anim = ""
        if norm > 0.35 and i % 4 == 0:
            h0 = half_h * 2.0
            h1 = min(43.0, h0 * 1.18)
            y0 = wyc - half_h
            y1 = wyc - h1 / 2.0
            dur = f"{2.2 + (i % 5) * 0.35:.2f}s"
            anim = (
                f'<animate attributeName="height" values="{h0:.1f};{h1:.1f};{h0:.1f}" dur="{dur}" repeatCount="indefinite"/>'
                f'<animate attributeName="y" values="{y0:.1f};{y1:.1f};{y0:.1f}" dur="{dur}" repeatCount="indefinite"/>'
            )

        bars.append(
            f'<rect x="{x - 1.7:.1f}" y="{wyc - half_h:.1f}" width="3.4" height="{half_h * 2:.1f}" rx="1.7" fill="{col}" opacity="{op}">{anim}</rect>'
        )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="424" height="424" viewBox="0 0 424 424" role="img" aria-label="Spinning dual reel-to-reel tape deck displaying {total:,} live GitHub contributions and 52-week audio waveform">
{style}
<defs>
  <linearGradient id="td-chassis-{mode}" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0%" stop-color="{t['chassis_top']}"/>
    <stop offset="100%" stop-color="{t['chassis_bot']}"/>
  </linearGradient>
  <linearGradient id="alum-flange" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0%" stop-color="#F0EEE8"/>
    <stop offset="28%" stop-color="#ABA9A3"/>
    <stop offset="52%" stop-color="#E8E5DE"/>
    <stop offset="78%" stop-color="#878681"/>
    <stop offset="100%" stop-color="#DCD9D1"/>
  </linearGradient>
  <linearGradient id="alum-hub" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0%" stop-color="#E8E6DF"/>
    <stop offset="50%" stop-color="#8E8D89"/>
    <stop offset="100%" stop-color="#D4D1C9"/>
  </linearGradient>
  <linearGradient id="hub-orange" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0%" stop-color="{t['orange_hi']}"/>
    <stop offset="100%" stop-color="{t['orange_lo']}"/>
  </linearGradient>
  <linearGradient id="roller-metal" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0%" stop-color="#F1EFE9"/>
    <stop offset="48%" stop-color="#898A8E"/>
    <stop offset="100%" stop-color="#D4D2CB"/>
  </linearGradient>
  <linearGradient id="head-block-{mode}" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0%" stop-color="{t['head_top']}"/>
    <stop offset="100%" stop-color="{t['head_bot']}"/>
  </linearGradient>
  <linearGradient id="drum-grad-{mode}" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0%" stop-color="{t['drum_bg']}"/>
    <stop offset="50%" stop-color="{t['drum_hi']}"/>
    <stop offset="100%" stop-color="{t['drum_bg']}"/>
  </linearGradient>
  <linearGradient id="playhead-sweep" x1="0" y1="0" x2="1" y2="0">
    <stop offset="0%" stop-color="{t['orange']}" stop-opacity="0"/>
    <stop offset="50%" stop-color="{t['orange']}" stop-opacity="0.28"/>
    <stop offset="100%" stop-color="{t['orange']}" stop-opacity="0"/>
  </linearGradient>
  <clipPath id="wave-clip-{mode}">
    <rect x="40" y="324" width="336" height="56" rx="8"/>
  </clipPath>
</defs>

<!-- Offset hardware drop shadow -->
<rect x="12" y="12" width="404" height="404" rx="20" fill="{t['drop']}" opacity="0.6"/>

<!-- Machined square chassis -->
<rect x="6" y="6" width="404" height="404" rx="20" fill="url(#td-chassis-{mode})" stroke="{t['chassis_outer']}" stroke-width="1.5"/>
<rect x="7.5" y="7.5" width="401" height="401" rx="18.5" fill="none" stroke="{t['chassis_rim']}" stroke-width="1" opacity="0.75"/>

<!-- 4 corner machined hex screws -->
{screw_svg(26, 26, t, 6.2)}
{screw_svg(390, 26, t, 6.2)}
{screw_svg(26, 390, t, 6.2)}
{screw_svg(390, 390, t, 6.2)}

<!-- Magnetic tape path peeling tangentially from left reel -> rollers -> tape head -> right reel -->
<path d="M 70,174 L 96,226 L 154,262 L 262,262 L 320,226 L 346,174" fill="none" stroke="{t['tape']}" stroke-width="4" stroke-linejoin="round"/>
<path d="M 70,174 L 96,226 L 154,262 L 262,262 L 320,226 L 346,174" fill="none" stroke="{t['tape_edge']}" stroke-width="0.9" stroke-linejoin="round" stroke-dasharray="6 10">
  <animate attributeName="stroke-dashoffset" from="0" to="-32" dur="1.4s" repeatCount="indefinite"/>
</path>

<!-- Twin spinning brushed aluminum NAB tape reels -->
{nab_reel_svg(112, 118, 72, "7.5s", 18, t, f"L-{mode}")}
{nab_reel_svg(304, 118, 66, "6.8s", 74, t, f"R-{mode}")}

<!-- Sculpted tape head bridge housing -->
<rect x="150" y="216" width="116" height="48" rx="9" fill="{t['well']}" stroke="{t['well_rim']}" stroke-width="0.9"/>
<rect x="154" y="219" width="108" height="39" rx="7" fill="url(#head-block-{mode})" stroke="#44474F" stroke-width="0.8"/>
<!-- Stainless tape head contact block -->
<rect x="193" y="256" width="30" height="10" rx="2" fill="url(#roller-metal)"/>
<line x1="208" y1="256" x2="208" y2="266" stroke="#18191C" stroke-width="1.2"/>
<!-- Tiny orange REC/SYNC LED on head block -->
<circle cx="247" cy="233" r="3" fill="{t['orange']}">
  <animate attributeName="opacity" values="1;0.35;1" dur="2.4s" repeatCount="indefinite"/>
</circle>

<!-- Precision machined stainless tape rollers -->
{roller_svg(96, 226, 11)}
{roller_svg(320, 226, 11)}
{roller_svg(154, 260, 11.5)}
{roller_svg(262, 260, 11.5)}

<!-- Recessed mechanical flip-drum counter (live GitHub contributions) -->
<g transform="translate(40, 274)">
  <rect width="{counter_w}" height="38" rx="6" fill="{t['well']}" stroke="{t['well_rim']}" stroke-width="0.9"/>
  {''.join(drums)}
</g>
<text x="{40 + counter_w + 10}" y="297" class="f-mono" font-size="9.5" fill="{t['screw_slot'] if mode == 'light' else '#6C6F77'}" letter-spacing="0.9">CONTRIB / 52W</text>

<!-- Bottom recessed OLED waveform display (real 52-week cadence) -->
<rect x="38" y="322" width="340" height="60" rx="9" fill="{t['well']}" stroke="{t['well_rim']}" stroke-width="1"/>
<rect x="40" y="324" width="336" height="56" rx="8" fill="#07080A"/>
<g clip-path="url(#wave-clip-{mode})">
  <line x1="46" y1="352" x2="370" y2="352" stroke="#FFFFFF" stroke-opacity="0.1" stroke-width="0.7"/>
  {''.join(bars)}
  <!-- Soft moving playhead scanner across the tape waveform -->
  <rect x="-40" y="324" width="44" height="56" fill="url(#playhead-sweep)">
    <animate attributeName="x" values="20;360;20" dur="8s" repeatCount="indefinite"/>
  </rect>
</g>
</svg>
"""


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--user", default="maloqab")
    parser.add_argument("--input", default=None, help="Optional cached GraphQL JSON file")
    args = parser.parse_args()

    if args.input:
        data = json.loads(Path(args.input).read_text(encoding="utf-8"))
    else:
        data = fetch_contributions(args.user)

    cal = data["data"]["user"]["contributionsCollection"]["contributionCalendar"]
    total = int(cal["totalContributions"])
    weekly = [sum(d["contributionCount"] for d in w["contributionDays"]) for w in cal["weeks"]]

    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    for mode in ("dark", "light"):
        (ASSETS_DIR / f"tape-{mode}.svg").write_text(build_tape(total, weekly, mode), encoding="utf-8")
    print(f"Generated tape deck SVGs: total={total:,}, weeks={len(weekly)}")


if __name__ == "__main__":
    main()
