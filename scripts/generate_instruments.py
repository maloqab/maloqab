#!/usr/bin/env python3
"""Generate Dieter Rams / Teenage Engineering inspired kinetic SVGs for github.com/maloqab.

Produces dark & light adaptive SVGs:
  - assets/hero-{dark,light}.svg
  - assets/console-{dark,light}.svg   (OP-1 style field console: 3D wave mesh + Lissajous + turning knobs + keybed)
  - assets/torus-{dark,light}.svg     (True 3D projected rotating wireframe torus + orbiting safety-orange node)
"""

from __future__ import annotations

import base64
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FONTS_DIR = ROOT / "scripts" / "fonts"
ASSETS_DIR = ROOT / "assets"


def font_b64(name: str) -> str:
    return base64.b64encode((FONTS_DIR / name).read_bytes()).decode("ascii")


ARCHIVO_B64 = font_b64("archivo-700.woff2")
MONO4_B64 = font_b64("ibm-plex-mono-400.woff2")
MONO5_B64 = font_b64("ibm-plex-mono-500.woff2")


def font_css(*names: str) -> str:
    parts = []
    if "archivo" in names:
        parts.append(
            f"@font-face{{font-family:'AR';font-weight:700;src:url(data:font/woff2;base64,{ARCHIVO_B64}) format('woff2')}}"
            ".f-disp{font-family:'AR','Archivo',-apple-system,Helvetica,Arial,sans-serif;font-weight:700}"
        )
    if "mono4" in names:
        parts.append(
            f"@font-face{{font-family:'IPM4';font-weight:400;src:url(data:font/woff2;base64,{MONO4_B64}) format('woff2')}}"
            ".f-mono{font-family:'IPM4','IBM Plex Mono','SFMono-Regular',Menlo,monospace;font-weight:400}"
        )
    if "mono5" in names:
        parts.append(
            f"@font-face{{font-family:'IPM5';font-weight:500;src:url(data:font/woff2;base64,{MONO5_B64}) format('woff2')}}"
            ".f-mono5{font-family:'IPM5','IBM Plex Mono','SFMono-Regular',Menlo,monospace;font-weight:500}"
        )
    return "<style>" + "".join(parts) + "</style>"


THEMES = {
    "dark": {
        "hero_ink": "#ECE9E0",
        "hero_muted": "#A9A69E",
        "chassis_top": "#27292C",
        "chassis_bot": "#1C1E21",
        "chassis_rim": "#3B3E43",
        "chassis_outer": "#0B0C0E",
        "drop": "#06080A",
        "well": "#101113",
        "well_rim": "#2E3136",
        "screen_bg": "#060709",
        "screen_rim": "#2A2D32",
        "screw_ring": "#131416",
        "screw_face": "#2B2E32",
        "screw_slot": "#0B0C0E",
        "tick": "#5E6168",
        "tick_bright": "#9DA0A8",
        "bone_top": "#ECE9E0",
        "bone_bot": "#D4D0C5",
        "bone_edge": "#A5A196",
        "darkkey_top": "#3D4045",
        "darkkey_bot": "#2D3034",
        "darkkey_edge": "#1A1C1F",
        "orange": "#FF4F00",
        "orange_hi": "#FF7235",
        "orange_lo": "#B83700",
        "wire_front": "#ECE9E0",
        "wire_back": "#6E7075",
    },
    "light": {
        "hero_ink": "#18191B",
        "hero_muted": "#64635D",
        "chassis_top": "#EAE6DD",
        "chassis_bot": "#DCD7CC",
        "chassis_rim": "#FAF8F3",
        "chassis_outer": "#B8B2A5",
        "drop": "#C9C4B8",
        "well": "#C7C2B6",
        "well_rim": "#F3F0E9",
        "screen_bg": "#090A0C",
        "screen_rim": "#9E998D",
        "screw_ring": "#B8B3A7",
        "screw_face": "#D8D3C8",
        "screw_slot": "#6E6B64",
        "tick": "#63666D",
        "tick_bright": "#A5A8B0",
        "bone_top": "#F8F6F0",
        "bone_bot": "#E7E3D9",
        "bone_edge": "#BDB8AC",
        "darkkey_top": "#3A3D42",
        "darkkey_bot": "#292B2F",
        "darkkey_edge": "#16181A",
        "orange": "#FF4F00",
        "orange_hi": "#FF7235",
        "orange_lo": "#B83700",
        "wire_front": "#ECE9E0",
        "wire_back": "#6B6D72",
    },
}


def screw_svg(cx: float, cy: float, t: dict[str, str], r: float = 7.0) -> str:
    return (
        f'<g transform="translate({cx:.1f},{cy:.1f})">'
        f'<circle r="{r + 2.2:.1f}" fill="{t["well"]}" opacity="0.85"/>'
        f'<circle r="{r:.1f}" fill="{t["screw_face"]}" stroke="{t["screw_ring"]}" stroke-width="1"/>'
        f'<circle r="{r * 0.56:.1f}" fill="{t["screw_slot"]}"/>'
        f'<polygon points="0,-2.6 2.3,-1.3 2.3,1.3 0,2.6 -2.3,1.3 -2.3,-1.3" fill="{t["screw_face"]}" opacity="0.55"/>'
        f"</g>"
    )


def build_hero(mode: str) -> str:
    """Monumental floating M + safety-orange Vernier scale + @maloqab (transparent bg)."""
    t = THEMES[mode]
    style = font_css("archivo", "mono4")

    # Vertical safety-orange vernier caliper scale right beside M (matches Comp 1)
    ticks = []
    y0 = 24
    for i in range(15):
        y = y0 + i * 4.5
        if i in (0, 7, 14):
            w = 15
            op = "0.95"
            sw = "1.4"
        elif i % 2 == 0:
            w = 9
            op = "0.7"
            sw = "1.0"
        else:
            w = 5
            op = "0.45"
            sw = "0.9"
        ticks.append(
            f'<line x1="452" y1="{y:.1f}" x2="{452 + w}" y2="{y:.1f}" stroke="{t["orange"]}" stroke-width="{sw}" opacity="{op}"/>'
        )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="860" height="122" viewBox="0 0 860 122" role="img" aria-label="M (@maloqab)">
{style}
<g transform="translate(-16, 0)">
<!-- Monumental M floating directly on GitHub canvas -->
<text x="366" y="96" class="f-disp" font-size="94" fill="{t['hero_ink']}" letter-spacing="-4">M</text>

<!-- Vertical safety-orange Vernier caliper scale -->
<line x1="452" y1="24" x2="452" y2="87" stroke="{t['orange']}" stroke-width="1" opacity="0.45"/>
{''.join(ticks)}

<!-- Tiny animated vernier cursor sliding gently along the scale -->
<polygon points="449,24 445,21.5 445,26.5" fill="{t['orange']}">
  <animateTransform attributeName="transform" type="translate" values="0,0; 0,31.5; 0,58; 0,18; 0,0" keyTimes="0;0.35;0.68;0.86;1" dur="9s" repeatCount="indefinite"/>
</polygon>

<!-- Clean monospace handle -->
<text x="452" y="106" class="f-mono" font-size="14.5" fill="{t['hero_muted']}" letter-spacing="0.4">@maloqab</text>
</g>
</svg>
"""


def wave_mesh_paths(n_frames: int = 24) -> list[tuple[list[str], str, float]]:
    """Compute layered 3D-like modulated harmonic wave ribbons for OLED left half."""
    # Screen left region: x in [58, 198], center y = 104
    x0, x1 = 58.0, 198.0
    yc = 104.0
    n_pts = 44
    n_ribbons = 9

    ribbons: list[tuple[list[str], str, float]] = []
    for r in range(n_ribbons):
        u = (r / (n_ribbons - 1)) * 2.0 - 1.0  # -1 .. +1
        is_orange = r >= n_ribbons // 2
        color = "#FF4F00" if is_orange else "#ECE9E0"
        opacity = 0.88 - abs(u) * 0.42
        frame_ds: list[str] = []

        for f in range(n_frames):
            phase = (2.0 * math.pi * f) / n_frames
            pts = []
            for i in range(n_pts + 1):
                s = i / n_pts  # 0..1
                x = x0 + (x1 - x0) * s
                env = math.exp(-((s - 0.5) / 0.27) ** 2)
                # Carrier + ribbon depth offset
                w1 = math.sin(s * 11.5 - phase + u * 0.95)
                w2 = 0.45 * math.cos(s * 6.0 + phase * 2.0 - u * 0.6)
                amp = (28.0 if not is_orange else 26.0) * env
                y = yc + (w1 + w2) * amp * (0.55 + 0.45 * abs(u)) + u * 5.0 * env
                pts.append(f"{x:.1f},{y:.1f}")
            frame_ds.append("M " + " L ".join(pts))
        # Close loop seamlessly
        frame_ds.append(frame_ds[0])
        ribbons.append((frame_ds, color, opacity))
    return ribbons


def lissajous_paths(n_frames: int = 24) -> list[tuple[list[str], str, float]]:
    """Compute animated nested harmonic Lissajous curves for OLED right half."""
    cx, cy = 278.0, 104.0
    rx, ry = 42.0, 38.0
    n_pts = 72
    layers = [
        (3, 4, 0.0, "#ECE9E0", 0.92, 1.15),
        (3, 4, 0.45, "#FF4F00", 0.85, 1.05),
        (3, 4, 0.90, "#ECE9E0", 0.48, 0.85),
        (3, 4, 1.35, "#FF4F00", 0.42, 0.80),
    ]
    out: list[tuple[list[str], str, float]] = []
    for a, b, offset, color, opacity, _ in layers:
        frame_ds: list[str] = []
        for f in range(n_frames):
            delta = (2.0 * math.pi * f) / n_frames + offset
            pts = []
            for i in range(n_pts + 1):
                ang = (2.0 * math.pi * i) / n_pts
                x = cx + rx * math.sin(a * ang + delta)
                y = cy + ry * math.sin(b * ang)
                pts.append(f"{x:.1f},{y:.1f}")
            frame_ds.append("M " + " L ".join(pts))
        frame_ds.append(frame_ds[0])
        out.append((frame_ds, color, opacity))
    return out


def build_console(mode: str) -> str:
    """OP-1 Field style animated desktop hardware instrument (faithful to Comp 1)."""
    t = THEMES[mode]
    style = font_css("mono4", "mono5")

    # Fine OLED bezel ticks around [44..342] x [44..164]
    oled_ticks = []
    # Top & bottom edges
    for x in range(52, 336, 4):
        major = (x - 52) % 20 == 0
        h = 5 if major else 2.5
        op = "0.55" if major else "0.28"
        oled_ticks.append(f'<line x1="{x}" y1="48" x2="{x}" y2="{48 + h}" stroke="{t["tick_bright"]}" stroke-width="0.8" opacity="{op}"/>')
        oled_ticks.append(f'<line x1="{x}" y1="160" x2="{x}" y2="{160 - h}" stroke="{t["tick_bright"]}" stroke-width="0.8" opacity="{op}"/>')
    # Left & right edges
    for y in range(56, 154, 4):
        major = (y - 56) % 20 == 0
        w = 5 if major else 2.5
        op = "0.55" if major else "0.28"
        oled_ticks.append(f'<line x1="48" y1="{y}" x2="{48 + w}" y2="{y}" stroke="{t["tick_bright"]}" stroke-width="0.8" opacity="{op}"/>')
        oled_ticks.append(f'<line x1="338" y1="{y}" x2="{338 - w}" y2="{y}" stroke="{t["tick_bright"]}" stroke-width="0.8" opacity="{op}"/>')

    # Animated 3D wave mesh + Lissajous
    wave_els = []
    for ds, col, op in wave_mesh_paths(24):
        vals = ";".join(ds)
        wave_els.append(
            f'<path d="{ds[0]}" fill="none" stroke="{col}" stroke-width="0.95" opacity="{op:.2f}" stroke-linecap="round">'
            f'<animate attributeName="d" values="{vals}" dur="7.2s" repeatCount="indefinite"/>'
            f"</path>"
        )

    liss_els = []
    for ds, col, op in lissajous_paths(24):
        vals = ";".join(ds)
        liss_els.append(
            f'<path d="{ds[0]}" fill="none" stroke="{col}" stroke-width="1.05" opacity="{op:.2f}" stroke-linejoin="round">'
            f'<animate attributeName="d" values="{vals}" dur="9.6s" repeatCount="indefinite"/>'
            f"</path>"
        )

    # 4 Rotary Encoder Knobs (balanced symmetrically across right deck x=416..760)
    # Centers: x = 418, 528, 638, 748; y = 104
    knobs_spec = [
        # (cx, body_fill, cap_fill, rim_stroke, notch_color, rot_values, dur)
        (418, "url(#k-charcoal)", "url(#k-charcoal-cap)", "#46494F", "#121315", "-28 0 0; 48 0 0; 12 0 0; -28 0 0", "11s"),
        (528, "url(#k-bone)", "url(#k-bone-cap)", "#FAF8F2", "#9D998F", "35 0 0; -45 0 0; 15 0 0; 35 0 0", "9.5s"),
        (638, "url(#k-titanium)", "url(#k-titanium-cap)", "#E3E1DB", "#2B2D30", "-15 0 0; 72 0 0; -5 0 0; -15 0 0", "13s"),
        (748, "url(#k-orange)", "url(#k-orange-cap)", "#FF8955", "#7A2200", "20 0 0; -68 0 0; 45 0 0; 20 0 0", "8.4s"),
    ]
    knob_els = []
    for cx, body_fill, cap_fill, rim, notch, rots, dur in knobs_spec:
        knob_els.append(
            f'<g transform="translate({cx}, 104)">'
            # Outer recessed circular well
            f'<circle r="43" fill="{t["well"]}" stroke="{t["well_rim"]}" stroke-width="1"/>'
            # Directional drop shadow inside well
            f'<circle cx="4" cy="6" r="38" fill="#000000" opacity="0.42"/>'
            # Rotating knob body + inner stepped cap + machined notch
            f"<g>"
            f'<animateTransform attributeName="transform" type="rotate" values="{rots}" keyTimes="0;0.42;0.74;1" dur="{dur}" repeatCount="indefinite"/>'
            f'<circle r="38" fill="{body_fill}" stroke="{rim}" stroke-opacity="0.45" stroke-width="1"/>'
            f'<circle r="27" fill="{cap_fill}" stroke="{rim}" stroke-opacity="0.35" stroke-width="0.9"/>'
            f'<rect x="-2" y="-35" width="4" height="16" rx="2" fill="{notch}" opacity="0.88"/>'
            f'<rect x="-1.2" y="-34.5" width="1.2" height="15" rx="0.6" fill="#FFFFFF" opacity="0.18"/>'
            f"</g>"
            f"</g>"
        )

    # 13 Mechanical Keys along bottom — mathematically centered inside chassis (x=45..807)
    pattern = ["d", "d", "b", "d", "b", "b", "b", "b", "b", "b", "d", "d", "b"]
    press_schedule = {2: 0.08, 5: 0.24, 7: 0.40, 9: 0.56, 12: 0.72, 4: 0.86}
    key_els = []
    kx0 = 45.0
    kw = 54.0
    gap = 5.0
    ky = 198
    kh = 68

    for idx, kind in enumerate(pattern):
        kx = kx0 + idx * (kw + gap)
        top_fill = "url(#key-bone)" if kind == "b" else "url(#key-dark)"
        face_fill = t["bone_top"] if kind == "b" else t["darkkey_top"]
        edge_col = t["bone_edge"] if kind == "b" else t["darkkey_edge"]
        hi_col = "#FFFFFF" if kind == "b" else "#555961"

        press_anim = ""
        led_anim = ""
        if idx in press_schedule:
            p0 = press_schedule[idx]
            p1 = min(0.95, p0 + 0.025)
            p2 = min(0.97, p0 + 0.075)
            p3 = min(0.99, p0 + 0.105)
            kt = f"0;{p0:.3f};{p1:.3f};{p2:.3f};{p3:.3f};1"
            press_anim = f'<animateTransform attributeName="transform" type="translate" values="0,0; 0,0; 0,2.6; 0,2.6; 0,0; 0,0" keyTimes="{kt}" dur="9s" repeatCount="indefinite"/>'
            led_anim = (
                f'<rect x="14" y="{kh - 10}" width="{kw - 28}" height="2.4" rx="1.2" fill="{t["orange"]}" opacity="0">'
                f'<animate attributeName="opacity" values="0;0;0.95;0.95;0;0" keyTimes="{kt}" dur="9s" repeatCount="indefinite"/>'
                f"</rect>"
            )

        key_els.append(
            f'<g transform="translate({kx:.1f}, {ky})">'
            f'<rect x="0" y="0" width="{kw}" height="{kh}" rx="6" fill="{t["well"]}"/>'
            f"<g>{press_anim}"
            # Key base bevel
            f'<rect x="1.5" y="1.5" width="{kw - 3}" height="{kh - 3}" rx="5" fill="{top_fill}" stroke="{edge_col}" stroke-width="0.9"/>'
            # Raised tactile center keycap dish
            f'<rect x="6.5" y="5.5" width="{kw - 13}" height="{kh - 15}" rx="3.5" fill="{face_fill}" stroke="{hi_col}" stroke-opacity="0.32" stroke-width="0.8"/>'
            f"{led_anim}"
            f"</g>"
            f"</g>"
        )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="860" height="304" viewBox="0 0 860 304" role="img" aria-label="Animated Teenage Engineering inspired desktop synthesizer instrument with live OLED waves, rotating encoder knobs, and mechanical keybed">
{style}
<defs>
  <linearGradient id="c-chassis-{mode}" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0%" stop-color="{t['chassis_top']}"/>
    <stop offset="100%" stop-color="{t['chassis_bot']}"/>
  </linearGradient>
  <linearGradient id="k-charcoal" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0%" stop-color="#3E4147"/>
    <stop offset="100%" stop-color="#1E2023"/>
  </linearGradient>
  <linearGradient id="k-charcoal-cap" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0%" stop-color="#35383D"/>
    <stop offset="100%" stop-color="#25272B"/>
  </linearGradient>
  <linearGradient id="k-bone" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0%" stop-color="#F4F1E8"/>
    <stop offset="100%" stop-color="#C8C3B6"/>
  </linearGradient>
  <linearGradient id="k-bone-cap" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0%" stop-color="#EFECE3"/>
    <stop offset="100%" stop-color="#D8D3C7"/>
  </linearGradient>
  <linearGradient id="k-titanium" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0%" stop-color="#E4E2DC"/>
    <stop offset="32%" stop-color="#8A8B8E"/>
    <stop offset="56%" stop-color="#D5D3CC"/>
    <stop offset="82%" stop-color="#6A6B6F"/>
    <stop offset="100%" stop-color="#B9B8B2"/>
  </linearGradient>
  <linearGradient id="k-titanium-cap" x1="1" y1="0" x2="0" y2="1">
    <stop offset="0%" stop-color="#DCDAD4"/>
    <stop offset="45%" stop-color="#8C8D90"/>
    <stop offset="70%" stop-color="#CECCC6"/>
    <stop offset="100%" stop-color="#6F7074"/>
  </linearGradient>
  <linearGradient id="k-orange" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0%" stop-color="{t['orange_hi']}"/>
    <stop offset="55%" stop-color="{t['orange']}"/>
    <stop offset="100%" stop-color="{t['orange_lo']}"/>
  </linearGradient>
  <linearGradient id="k-orange-cap" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0%" stop-color="#FF6521"/>
    <stop offset="100%" stop-color="#DF4200"/>
  </linearGradient>
  <linearGradient id="key-bone" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0%" stop-color="{t['bone_top']}"/>
    <stop offset="100%" stop-color="{t['bone_bot']}"/>
  </linearGradient>
  <linearGradient id="key-dark" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0%" stop-color="{t['darkkey_top']}"/>
    <stop offset="100%" stop-color="{t['darkkey_bot']}"/>
  </linearGradient>
  <clipPath id="oled-clip-{mode}">
    <rect x="44" y="44" width="298" height="120" rx="6"/>
  </clipPath>
</defs>

<!-- Solid offset hardware drop shadow -->
<rect x="14" y="14" width="840" height="282" rx="18" fill="{t['drop']}" opacity="0.65"/>

<!-- Main anodized aluminum chassis -->
<rect x="6" y="6" width="840" height="282" rx="18" fill="url(#c-chassis-{mode})" stroke="{t['chassis_outer']}" stroke-width="1.5"/>
<!-- Crisp inner machined bevel highlight -->
<rect x="7.5" y="7.5" width="837" height="279" rx="16.5" fill="none" stroke="{t['chassis_rim']}" stroke-width="1" opacity="0.8"/>

<!-- 4 corner machined hex screws -->
{screw_svg(24, 24, t, 6.2)}
{screw_svg(828, 24, t, 6.2)}
{screw_svg(24, 270, t, 6.2)}
{screw_svg(828, 270, t, 6.2)}

<!-- Recessed OLED screen housing -->
<rect x="41" y="41" width="304" height="126" rx="8" fill="{t['well']}" stroke="{t['screen_rim']}" stroke-width="1"/>
<rect x="44" y="44" width="298" height="120" rx="6" fill="{t['screen_bg']}"/>

<g clip-path="url(#oled-clip-{mode})">
  <!-- Subtle horizontal center reference axis -->
  <line x1="56" y1="104" x2="200" y2="104" stroke="#FFFFFF" stroke-opacity="0.09" stroke-width="0.7" stroke-dasharray="2 3"/>
  <!-- Fine bezel vernier ticks -->
  {''.join(oled_ticks)}
  <!-- Animated 3D wave mesh (left) -->
  {''.join(wave_els)}
  <!-- Animated Lissajous harmonic knot (right) -->
  {''.join(liss_els)}
</g>

<!-- 4 Rotating Tactile Encoder Knobs -->
{''.join(knob_els)}

<!-- Recessed keybed well (symmetrically centered x=41..811) -->
<rect x="41" y="194" width="770" height="76" rx="8" fill="{t['well']}" stroke="{t['well_rim']}" stroke-width="0.9"/>
<!-- 13 Mechanical Keys -->
{''.join(key_els)}
</svg>
"""


def project_3d(x: float, y: float, z: float, ax: float, ay: float, az: float) -> tuple[float, float, float]:
    # Rotate around X
    ca, sa = math.cos(ax), math.sin(ax)
    y, z = y * ca - z * sa, y * sa + z * ca
    # Rotate around Y
    cb, sb = math.cos(ay), math.sin(ay)
    x, z = x * cb + z * sb, -x * sb + z * cb
    # Rotate around Z
    cc, sc = math.cos(az), math.sin(az)
    x, y = x * cc - y * sc, x * sc + y * cc
    # Mild perspective projection
    d = 4.2
    scale = d / (d - z)
    return x * scale, y * scale, z


def build_torus(mode: str) -> str:
    """True 3D projected rotating wireframe torus with orbiting safety-orange node (424x424)."""
    t = THEMES[mode]
    style = font_css("mono4")
    cx, cy = 212.0, 212.0
    radius_px = 104.0

    # Generate 28 smooth frames of 3D rotation
    n_frames = 28
    R, r = 1.0, 0.44
    n_u = 20  # major rings (meridians)
    n_v = 10  # minor rings (parallels)

    # Precompute torus rings as closed polylines animated across frames
    # Use 12 latitude circles + 16 longitude meridians -> crisp dense mesh without bloated SVG size
    n_lat = 10
    n_lon = 18

    lat_frames: list[list[str]] = [[] for _ in range(n_lat)]
    lon_frames: list[list[str]] = [[] for _ in range(n_lon)]
    node_xs: list[str] = []
    node_ys: list[str] = []
    trail_ds: list[str] = []

    for f in range(n_frames):
        theta = (2.0 * math.pi * f) / n_frames
        # Smooth organic tumbling precession
        ax = 0.72 + 0.36 * math.sin(theta)
        ay = theta
        az = 0.25 * math.cos(theta)

        # Latitude rings (v constant, u goes 0..2pi)
        for vi in range(n_lat):
            v = (2.0 * math.pi * vi) / n_lat
            pts = []
            for ui in range(33):
                u = (2.0 * math.pi * ui) / 32
                x = (R + r * math.cos(v)) * math.cos(u)
                y = (R + r * math.cos(v)) * math.sin(u)
                z = r * math.sin(v)
                px, py, _ = project_3d(x, y, z, ax, ay, az)
                pts.append(f"{cx + px * radius_px:.1f},{cy + py * radius_px:.1f}")
            lat_frames[vi].append("M " + " L ".join(pts) + " Z")

        # Longitude meridian rings (u constant, v goes 0..2pi)
        for ui in range(n_lon):
            u = (2.0 * math.pi * ui) / n_lon
            pts = []
            for vi in range(17):
                v = (2.0 * math.pi * vi) / 16
                x = (R + r * math.cos(v)) * math.cos(u)
                y = (R + r * math.cos(v)) * math.sin(u)
                z = r * math.sin(v)
                px, py, _ = project_3d(x, y, z, ax, ay, az)
                pts.append(f"{cx + px * radius_px:.1f},{cy + py * radius_px:.1f}")
            lon_frames[ui].append("M " + " L ".join(pts) + " Z")

        # Orbiting safety-orange node tracing a (2,1) torus knot curve!
        nu = theta * 2.0
        nv = theta
        nx = (R + r * math.cos(nv)) * math.cos(nu)
        ny = (R + r * math.cos(nv)) * math.sin(nu)
        nz = r * math.sin(nv)
        npx, npy, _ = project_3d(nx, ny, nz, ax, ay, az)
        node_xs.append(f"{cx + npx * radius_px:.1f}")
        node_ys.append(f"{cy + npy * radius_px:.1f}")

        # Short orange orbital arc behind the node
        tpts = []
        for k in range(9):
            back = k * 0.09
            tu = nu - back * 2.0
            tv = nv - back
            tx = (R + r * math.cos(tv)) * math.cos(tu)
            ty = (R + r * math.cos(tv)) * math.sin(tu)
            tz = r * math.sin(tv)
            tpx, tpy, _ = project_3d(tx, ty, tz, ax, ay, az)
            tpts.append(f"{cx + tpx * radius_px:.1f},{cy + tpy * radius_px:.1f}")
        trail_ds.append("M " + " L ".join(tpts))

    # Close loops
    for arr in lat_frames:
        arr.append(arr[0])
    for arr in lon_frames:
        arr.append(arr[0])
    node_xs.append(node_xs[0])
    node_ys.append(node_ys[0])
    trail_ds.append(trail_ds[0])

    # Build radial graduation ring ticks (120 ticks)
    dial_ticks = []
    for i in range(120):
        ang = math.radians(i * 3)
        major = i % 10 == 0
        mid = i % 5 == 0
        r_out = 176.0
        r_in = 165.0 if major else (170.0 if mid else 172.5)
        op = "0.65" if major else ("0.42" if mid else "0.22")
        sw = "1.1" if major else "0.7"
        x1 = cx + r_in * math.cos(ang)
        y1 = cy + r_in * math.sin(ang)
        x2 = cx + r_out * math.cos(ang)
        y2 = cy + r_out * math.sin(ang)
        dial_ticks.append(
            f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{t["tick_bright"]}" stroke-width="{sw}" opacity="{op}"/>'
        )

    wire_els = []
    for idx, frames in enumerate(lat_frames):
        # Vary subtle opacity for depth richness
        op = 0.58 if idx in (0, 1, 2, 8, 9) else 0.30
        wire_els.append(
            f'<path d="{frames[0]}" fill="none" stroke="{t["wire_front"]}" stroke-width="0.72" opacity="{op:.2f}">'
            f'<animate attributeName="d" values="{";".join(frames)}" dur="12s" repeatCount="indefinite"/>'
            f"</path>"
        )
    for idx, frames in enumerate(lon_frames):
        op = 0.44 if idx % 2 == 0 else 0.24
        wire_els.append(
            f'<path d="{frames[0]}" fill="none" stroke="{t["wire_front"]}" stroke-width="0.65" opacity="{op:.2f}">'
            f'<animate attributeName="d" values="{";".join(frames)}" dur="12s" repeatCount="indefinite"/>'
            f"</path>"
        )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="424" height="424" viewBox="0 0 424 424" role="img" aria-label="3D rotating wireframe torus scope with orbiting safety-orange node">
{style}
<defs>
  <linearGradient id="t-chassis-{mode}" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0%" stop-color="{t['chassis_top']}"/>
    <stop offset="100%" stop-color="{t['chassis_bot']}"/>
  </linearGradient>
  <radialGradient id="t-scope-{mode}" cx="0.5" cy="0.45" r="0.58">
    <stop offset="0%" stop-color="#14161A"/>
    <stop offset="100%" stop-color="#050608"/>
  </radialGradient>
  <filter id="t-glow-{mode}" x="-60%" y="-60%" width="220%" height="220%">
    <feGaussianBlur stdDeviation="3.5" result="b"/>
    <feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
  </filter>
  <clipPath id="t-clip-{mode}">
    <circle cx="212" cy="212" r="179"/>
  </clipPath>
</defs>

<!-- Offset hardware shadow -->
<rect x="12" y="12" width="404" height="404" rx="20" fill="{t['drop']}" opacity="0.6"/>

<!-- Machined square chassis -->
<rect x="6" y="6" width="404" height="404" rx="20" fill="url(#t-chassis-{mode})" stroke="{t['chassis_outer']}" stroke-width="1.5"/>
<rect x="7.5" y="7.5" width="401" height="401" rx="18.5" fill="none" stroke="{t['chassis_rim']}" stroke-width="1" opacity="0.75"/>

<!-- 4 corner hex screws -->
{screw_svg(26, 26, t, 6.2)}
{screw_svg(390, 26, t, 6.2)}
{screw_svg(26, 390, t, 6.2)}
{screw_svg(390, 390, t, 6.2)}

<!-- 4 delicate corner reticle brackets -->
<g stroke="{t['tick']}" stroke-width="1" fill="none" opacity="0.65">
  <path d="M 46,62 L 46,46 L 62,46"/>
  <path d="M 354,46 L 370,46 L 370,62"/>
  <path d="M 46,354 L 46,370 L 62,370"/>
  <path d="M 354,370 L 370,370 L 370,354"/>
</g>

<!-- Recessed circular pitch-black viewport -->
<circle cx="208" cy="208" r="181" fill="{t['well']}" stroke="{t['well_rim']}" stroke-width="1"/>
<circle cx="208" cy="208" r="178" fill="url(#t-scope-{mode})"/>

<g transform="translate(-4,-4)" clip-path="url(#t-clip-{mode})">
  <!-- Radial vernier compass ticks -->
  {''.join(dial_ticks)}

  <!-- Precision crosshair & center reticle -->
  <line x1="36" y1="212" x2="388" y2="212" stroke="{t['wire_front']}" stroke-opacity="0.18" stroke-width="0.8"/>
  <line x1="212" y1="36" x2="212" y2="388" stroke="{t['wire_front']}" stroke-opacity="0.18" stroke-width="0.8"/>
  <line x1="202" y1="212" x2="222" y2="212" stroke="{t['wire_front']}" stroke-opacity="0.55" stroke-width="1"/>
  <line x1="212" y1="202" x2="212" y2="222" stroke="{t['wire_front']}" stroke-opacity="0.55" stroke-width="1"/>

  <!-- True 3D rotating wireframe torus -->
  {''.join(wire_els)}

  <!-- Orange orbital comet trail -->
  <path d="{trail_ds[0]}" fill="none" stroke="{t['orange']}" stroke-width="2" stroke-linecap="round" opacity="0.85">
    <animate attributeName="d" values="{';'.join(trail_ds)}" dur="12s" repeatCount="indefinite"/>
  </path>

  <!-- Glowing safety-orange orbital node -->
  <circle cx="{node_xs[0]}" cy="{node_ys[0]}" r="5.5" fill="{t['orange']}" filter="url(#t-glow-{mode})">
    <animate attributeName="cx" values="{';'.join(node_xs)}" dur="12s" repeatCount="indefinite"/>
    <animate attributeName="cy" values="{';'.join(node_ys)}" dur="12s" repeatCount="indefinite"/>
  </circle>
  <circle cx="{node_xs[0]}" cy="{node_ys[0]}" r="2.2" fill="#FFF3EC">
    <animate attributeName="cx" values="{';'.join(node_xs)}" dur="12s" repeatCount="indefinite"/>
    <animate attributeName="cy" values="{';'.join(node_ys)}" dur="12s" repeatCount="indefinite"/>
  </circle>
</g>
</svg>
"""


def main() -> None:
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    for mode in ("dark", "light"):
        (ASSETS_DIR / f"hero-{mode}.svg").write_text(build_hero(mode), encoding="utf-8")
        (ASSETS_DIR / f"console-{mode}.svg").write_text(build_console(mode), encoding="utf-8")
        (ASSETS_DIR / f"torus-{mode}.svg").write_text(build_torus(mode), encoding="utf-8")
    print("Generated hero, console, and 3D torus SVGs (dark + light).")


if __name__ == "__main__":
    main()
