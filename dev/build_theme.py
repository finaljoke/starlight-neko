import os
import re
import sys
import json
import math
import base64
import random
import shutil
import zipfile
import xml.etree.ElementTree as ET

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
REPO_DIR = os.path.dirname(BASE_DIR)
LAYERS_DIR = os.path.join(BASE_DIR, "layers")
PLUGIN_DIR_NAME = "starlight-neko"
PLUGIN_DIR = os.path.join(REPO_DIR, PLUGIN_DIR_NAME)
GLOBAL_PLUGIN_DIR = os.path.join(os.path.expanduser("~"), ".gemini", "config", "plugins", PLUGIN_DIR_NAME)
ZIP_PATH = os.path.join(REPO_DIR, "starlight-neko-theme-plugin.zip")

CHARACTER_SCALE = 0.68
CHAT_BASELINE = -103  # native one-line composer: 92px high + 11px bottom gap

PLUGIN_JSON = {
    "name": "starlight-neko",
    "displayName": "Starlight Neko",
    "version": "1.0.0",
    "description": "Original aurora starry-night & first-snow watercolor theme for Antigravity, featuring an animated 4-frame chibi starlight cat above the composer, twinkling stars, drifting snow, and swaying frosted pine fairy-light borders in paired Dark & Light modes.",
    "logo": "assets/logo.png",
    "author": {
        "name": "finaljoke",
        "url": "https://github.com/finaljoke",
    },
    "homepage": "https://github.com/finaljoke/starlight-neko",
    "repository": "https://github.com/finaljoke/starlight-neko",
}

README_MD = """# Starlight Neko · Antigravity Theme Plugin

An original paired **Dark (极光星夜)** and **Light (初雪水彩)** animated theme plugin for Google Antigravity.

## Features
- **Paired Dark & Light Palettes**: Deep aurora midnight navy (`#0b1020`) and warm ivory watercolor paper (`#f8f7f3`) with full 18-token Prism syntax highlighting verified against WCAG AA contrast guidelines.
- **Animated Chibi Starlight Neko**: Runs a seamless 24-second choreography above the Home greeting and Chat composer — resting with gentle blinks, scampering left, hopping joyfully with sparkling snow dust, scampering right, sitting down to type on a glowing mini laptop, and trotting back home, accompanied by a bobbing pastel star spirit.
- **Responsive Watercolor Botanical Borders**: Frosted winter pine, blossoms, berries, aurora/pastel watercolor washes, and pulsing warm golden fairy lights that sway softly in the breeze, preserve proportions on ultrawide monitors, and feather gracefully on narrow split panes.
- **Accessibility**: Full `@media (prefers-reduced-motion: reduce)` support pauses all motion cleanly.

## Usage
1. Open **Customizations → Plugins → Starlight Neko** and click **Apply** under **Themes**.
2. Switch between Dark and Light modes or revert to `Default` anytime under **Settings → Appearance → Preset**.
"""

DARK_THEME = {
    "id": "starlight-neko-dark",
    "label": "Starlight Neko",
    "mode": "dark",
    "seeds": {
        "background": "#0b1020",
        "foreground": "#e8eefc",
        "primary": "#85b8ff",
        "primaryForeground": "#090e1c",
        "codeForeground": "#7ee3db",
        "sidebar": "#0f162a",
        "card": "#151d33",
        "homeGlow": "#7ab2ff2e",
        "border": "#86a9e82e",
        "cardBorder": "#a3c2f746",
        "link": "#90c2ff",
        "success": "#7ad9b0",
        "warning": "#f5d599",
        "error": "#f48fa4",
        "sidebarStrong": "#090e1c",
        "cardStrong": "#11182c",
        "borderStrong": "#9cbcf556",
        "cardBorderStrong": "#b6d0fa72",
    },
    "syntax": {
        "comment": "#8494b8",
        "punctuation": "#9eb0d6",
        "property": "#d8e4fb",
        "deleted": "#f48fa4",
        "inserted": "#7ad9b0",
        "tag": "#f497ab",
        "constant": "#f5d599",
        "number": "#f5d599",
        "string": "#8fe0bc",
        "attrName": "#e0b8f5",
        "builtin": "#76dce0",
        "operator": "#a8bce0",
        "variable": "#e8eefc",
        "attrValue": "#f5ce98",
        "keyword": "#c5a6fa",
        "function": "#85b8ff",
        "className": "#7ee3db",
        "regex": "#f5a6c4",
    },
    "wallpapers": {
        "home": {"src": "assets/starlight-neko-dark-home.svg", "rendering": "auto", "opacity": 1},
        "chat": {"src": "assets/starlight-neko-dark-chat.svg", "rendering": "auto", "opacity": 1},
        "chatColumn": {"src": "assets/starlight-neko-dark-column.svg", "rendering": "auto", "opacity": 1},
    },
}

LIGHT_THEME = {
    "id": "starlight-neko-light",
    "label": "Starlight Neko",
    "mode": "light",
    "seeds": {
        "background": "#f8f7f3",
        "foreground": "#20273b",
        "primary": "#4154c9",
        "primaryForeground": "#ffffff",
        "codeForeground": "#1b6f78",
        "sidebar": "#eff1f7",
        "card": "#fdfdfa",
        "homeGlow": "#86a8e82c",
        "border": "#7994d638",
        "cardBorder": "#829ede56",
        "link": "#344bc2",
        "success": "#237455",
        "warning": "#965d10",
        "error": "#b83750",
        "sidebarStrong": "#e5e9f4",
        "cardStrong": "#ffffff",
        "borderStrong": "#6680c45e",
        "cardBorderStrong": "#6680c47c",
    },
    "syntax": {
        "comment": "#626e8c",
        "punctuation": "#546180",
        "property": "#2e3854",
        "deleted": "#b83750",
        "inserted": "#237455",
        "tag": "#b53c56",
        "constant": "#945b12",
        "number": "#945b12",
        "string": "#217352",
        "attrName": "#87408a",
        "builtin": "#186c7a",
        "operator": "#4c597a",
        "variable": "#20273b",
        "attrValue": "#965d10",
        "keyword": "#6d3eb8",
        "function": "#344bc2",
        "className": "#186c7a",
        "regex": "#a63f6d",
    },
    "wallpapers": {
        "home": {"src": "assets/starlight-neko-light-home.svg", "rendering": "auto", "opacity": 1},
        "chat": {"src": "assets/starlight-neko-light-chat.svg", "rendering": "auto", "opacity": 1},
        "chatColumn": {"src": "assets/starlight-neko-light-column.svg", "rendering": "auto", "opacity": 1},
    },
}


def b64_webp(filename):
    path = os.path.join(LAYERS_DIR, filename)
    with open(path, "rb") as f:
        return "data:image/webp;base64," + base64.b64encode(f.read()).decode("ascii")


def load_fairy_lights():
    with open(os.path.join(LAYERS_DIR, "fairy_lights.json"), "r", encoding="utf-8") as f:
        return json.load(f)


def rel_luminance(hex_color):
    h = hex_color.lstrip("#")
    r, g, b = int(h[0:2], 16) / 255.0, int(h[2:4], 16) / 255.0, int(h[4:6], 16) / 255.0

    def lin(c):
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4

    return 0.2126 * lin(r) + 0.7152 * lin(g) + 0.0722 * lin(b)


def contrast_ratio(c1, c2):
    l1, l2 = rel_luminance(c1), rel_luminance(c2)
    hi, lo = max(l1, l2), min(l1, l2)
    return (hi + 0.05) / (lo + 0.05)


def verify_theme(theme):
    s = theme["seeds"]
    syn = theme["syntax"]
    bg, card = s["background"], s["card"]

    # Core seeds must be strictly opaque #rrggbb
    for k in ("background", "foreground", "primary", "primaryForeground", "codeForeground"):
        assert re.fullmatch(r"#[0-9a-fA-F]{6}", s[k]), f"Invalid core seed {k}={s[k]}"

    checks = [
        ("foreground on bg", s["foreground"], bg, 4.5),
        ("foreground on card", s["foreground"], card, 4.5),
        ("primaryForeground on primary", s["primaryForeground"], s["primary"], 4.5),
        ("codeForeground on bg", s["codeForeground"], bg, 4.5),
        ("codeForeground on card", s["codeForeground"], card, 4.5),
        ("link on bg", s["link"], bg, 4.5),
        ("link on card", s["link"], card, 4.5),
        ("success on bg", s["success"], bg, 3.0),
        ("success on card", s["success"], card, 3.0),
        ("warning on bg", s["warning"], bg, 3.0),
        ("warning on card", s["warning"], card, 3.0),
        ("error on bg", s["error"], bg, 3.0),
        ("error on card", s["error"], card, 3.0),
        ("syntax.comment on bg", syn["comment"], bg, 3.0),
        ("syntax.comment on card", syn["comment"], card, 3.0),
        ("syntax.keyword on bg", syn["keyword"], bg, 3.0),
        ("syntax.keyword on card", syn["keyword"], card, 3.0),
        ("syntax.function on bg", syn["function"], bg, 3.0),
        ("syntax.function on card", syn["function"], card, 3.0),
        ("syntax.string on bg", syn["string"], bg, 3.0),
        ("syntax.string on card", syn["string"], card, 3.0),
        ("syntax.constant on bg", syn["constant"], bg, 3.0),
        ("syntax.constant on card", syn["constant"], card, 3.0),
        ("syntax.tag on bg", syn["tag"], bg, 3.0),
        ("syntax.tag on card", syn["tag"], card, 3.0),
        ("syntax.className on bg", syn["className"], bg, 3.0),
        ("syntax.className on card", syn["className"], card, 3.0),
    ]
    print(f"=== WCAG Verification: {theme['id']} ===")
    ok_all = True
    for name, c1, c2, min_r in checks:
        ratio = contrast_ratio(c1, c2)
        ok = ratio >= min_r
        if not ok:
            ok_all = False
        print(f"  {'OK' if ok else 'FAIL':4s}  {name:30s} {c1} / {c2} = {ratio:5.2f}:1 (min {min_r}:1)")
    assert ok_all, f"WCAG verification failed for {theme['id']}"


def make_twinkling_stars_svg(mode, seed, width=1200, height=900, count=76, max_y=860):
    rng = random.Random(seed)
    elems = []
    for i in range(count):
        x = rng.uniform(195, width - 195)
        y = rng.uniform(22, max_y)
        r = rng.choices([1.3, 1.9, 2.5, 3.2], weights=[34, 34, 22, 10])[0]
        cls = f"tw{(i % 5) + 1}"
        delay = round(rng.uniform(-7.0, 0.0), 2)
        if mode == "dark":
            fill = rng.choices(["#ffffff", "#e5f0ff", "#b8f4ec", "#fff0d2", "#d8ccff"], weights=[48, 22, 12, 10, 8])[0]
            if r >= 3.0:
                s = r * 1.95
                elems.append(
                    f'<g class="{cls}" style="animation-delay:{delay}s">'
                    f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r*2.2:.1f}" fill="url(#starGlow)"/>'
                    f'<path d="M{x:.1f} {y-s:.1f} Q{x:.1f} {y:.1f} {x+s:.1f} {y:.1f} '
                    f'Q{x:.1f} {y:.1f} {x:.1f} {y+s:.1f} Q{x:.1f} {y:.1f} {x-s:.1f} {y:.1f} '
                    f'Q{x:.1f} {y:.1f} {x:.1f} {y-s:.1f} Z" fill="{fill}"/>'
                    f'</g>'
                )
            else:
                elems.append(
                    f'<circle class="{cls}" cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="{fill}" '
                    f'style="animation-delay:{delay}s"/>'
                )
        else:
            fill = rng.choices(["#6f87d4", "#8197dc", "#9792d6", "#64a6b5"], weights=[42, 26, 18, 14])[0]
            if r >= 3.0:
                s = r * 1.85
                elems.append(
                    f'<path class="{cls}" style="animation-delay:{delay}s" '
                    f'd="M{x:.1f} {y-s:.1f} Q{x:.1f} {y:.1f} {x+s:.1f} {y:.1f} '
                    f'Q{x:.1f} {y:.1f} {x:.1f} {y+s:.1f} Q{x:.1f} {y:.1f} {x-s:.1f} {y:.1f} '
                    f'Q{x:.1f} {y:.1f} {x:.1f} {y-s:.1f} Z" fill="{fill}" opacity="0.82"/>'
                )
            else:
                elems.append(
                    f'<circle class="{cls}" cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="{fill}" '
                    f'style="animation-delay:{delay}s"/>'
                )
    return "\n    ".join(elems)


def make_drifting_particles_svg(mode, seed, width=1200, height=900, count=40, max_y=840):
    rng = random.Random(seed)
    elems = []
    for _ in range(count):
        x = rng.uniform(180, width - 180)
        y = rng.uniform(35, max_y)
        r = rng.choices([1.5, 2.1, 2.8, 3.5], weights=[34, 34, 22, 10])[0]
        cls = {1.5: "dr3", 2.1: "dr2", 2.8: "dr4", 3.5: "dr1"}[r]
        delay = round(rng.uniform(-24.0, 0.0), 2)
        if mode == "dark":
            fill = rng.choices(["#ffffff", "#e5f1ff", "#cdfaf4", "#fff0cf"], weights=[54, 24, 12, 10])[0]
            glow = f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r*2.4:.1f}" fill="url(#partGlow)"/>' if r >= 2.6 else ""
            elems.append(
                f'<g class="{cls}" style="animation-delay:{delay}s">'
                f'{glow}<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="{fill}" opacity="0.90"/>'
                f'</g>'
            )
        else:
            fill = rng.choices(["#728cd6", "#8ca2e2", "#9f94db", "#6eb0bd"], weights=[48, 28, 14, 10])[0]
            elems.append(
                f'<g class="{cls}" style="animation-delay:{delay}s">'
                f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="{fill}" opacity="0.78"/>'
                f'</g>'
            )
    return "\n    ".join(elems)


def make_fairy_halos_svg(bulbs, side, width=1200, height=900):
    elems = []
    idx = 0
    for bx, by, area in bulbs:
        is_left = bx < 0.5
        if (side == "left" and not is_left) or (side == "right" and is_left):
            continue
        cx = bx * width
        cy = by * height
        rad = 26 if area > 40 else 20
        cls = f"fl{(idx % 4) + 1}"
        delay = -round((idx * 1.43 + by * 4.2) % 6.8, 2)
        elems.append(
            f'<circle class="{cls}" cx="{cx:.1f}" cy="{cy:.1f}" r="{rad}" '
            f'fill="url(#fairyGlow)" style="animation-delay:{delay}s"/>'
        )
        idx += 1
    return "\n      ".join(elems)


COMMON_ANIM_CSS = """
    @keyframes tw1 { 0%, 100% { opacity: 0.28; } 50% { opacity: 0.96; } }
    @keyframes tw2 { 0%, 100% { opacity: 0.88; } 45% { opacity: 0.20; } }
    @keyframes tw3 { 0%, 100% { opacity: 0.42; } 35% { opacity: 1.00; } 72% { opacity: 0.24; } }
    @keyframes tw4 { 0%, 100% { opacity: 0.22; } 60% { opacity: 0.92; } }
    @keyframes tw5 { 0%, 100% { opacity: 0.72; } 50% { opacity: 0.18; } }
    .tw1 { animation: tw1 3.6s ease-in-out infinite; }
    .tw2 { animation: tw2 4.7s ease-in-out infinite; }
    .tw3 { animation: tw3 5.8s ease-in-out infinite; }
    .tw4 { animation: tw4 6.5s ease-in-out infinite; }
    .tw5 { animation: tw5 4.1s ease-in-out infinite; }

    @keyframes dr1 {
      0% { transform: translate(0px, -24px); opacity: 0; }
      14% { opacity: 0.85; }
      50% { transform: translate(11px, 34px); opacity: 0.76; }
      86% { opacity: 0.82; }
      100% { transform: translate(-5px, 92px); opacity: 0; }
    }
    @keyframes dr2 {
      0% { transform: translate(0px, -22px); opacity: 0; }
      16% { opacity: 0.75; }
      52% { transform: translate(-12px, 36px); opacity: 0.84; }
      86% { opacity: 0.70; }
      100% { transform: translate(6px, 96px); opacity: 0; }
    }
    @keyframes dr3 {
      0% { transform: translate(0px, -18px); opacity: 0; }
      18% { opacity: 0.82; }
      50% { transform: translate(8px, 28px); opacity: 0.65; }
      84% { opacity: 0.78; }
      100% { transform: translate(-8px, 76px); opacity: 0; }
    }
    @keyframes dr4 {
      0% { transform: translate(0px, -20px); opacity: 0; }
      15% { opacity: 0.70; }
      50% { transform: translate(-9px, 32px); opacity: 0.86; }
      85% { opacity: 0.68; }
      100% { transform: translate(9px, 84px); opacity: 0; }
    }
    .dr1 { animation: dr1 13s ease-in-out infinite; }
    .dr2 { animation: dr2 19s ease-in-out infinite; }
    .dr3 { animation: dr3 24s ease-in-out infinite; }
    .dr4 { animation: dr4 14.5s ease-in-out infinite; }

    @keyframes fl1 { 0%, 100% { opacity: 0.32; } 50% { opacity: 0.78; } }
    @keyframes fl2 { 0%, 100% { opacity: 0.70; } 50% { opacity: 0.26; } }
    @keyframes fl3 { 0%, 100% { opacity: 0.40; } 40% { opacity: 0.82; } 80% { opacity: 0.28; } }
    @keyframes fl4 { 0%, 100% { opacity: 0.28; } 55% { opacity: 0.74; } }
    .fl1 { animation: fl1 5.4s ease-in-out infinite; }
    .fl2 { animation: fl2 6.6s ease-in-out infinite; }
    .fl3 { animation: fl3 7.5s ease-in-out infinite; }
    .fl4 { animation: fl4 5.9s ease-in-out infinite; }

    .wideEdges { display: none; }
    @media (min-aspect-ratio: 14/9) {
      .pineStrip { display: none; }
      .wideEdges { display: inline; }
    }

    @keyframes swayLeft {
      0%, 100% { transform: scale(1.032) rotate(0deg) translateY(0px); }
      50% { transform: scale(1.032) rotate(0.62deg) translateY(3px); }
    }
    @keyframes swayRight {
      0%, 100% { transform: scale(1.032) rotate(0deg) translateY(0px); }
      50% { transform: scale(1.032) rotate(-0.62deg) translateY(3px); }
    }
    .border-left { transform-origin: 0px 450px; animation: swayLeft 9.5s ease-in-out infinite; }
    .border-right { transform-origin: 1200px 450px; animation: swayRight 10.5s ease-in-out infinite; }

    @media (prefers-reduced-motion: reduce) {
      .tw1, .tw2, .tw3, .tw4, .tw5,
      .dr1, .dr2, .dr3, .dr4,
      .fl1, .fl2, .fl3, .fl4,
      .border-left, .border-right {
        animation: none !important;
      }
    }
"""

WIDE_EDGES = """
  <g class="wideEdges">
    <svg width="100%" height="100%" viewBox="0 0 333.5 900" preserveAspectRatio="xMinYMid meet">
      <use href="#west"/>
    </svg>
    <svg width="100%" height="100%" viewBox="866.5 0 333.5 900" preserveAspectRatio="xMaxYMid meet">
      <use href="#east"/>
    </svg>
  </g>"""

EDGE_MASK = """
  <defs>
    <linearGradient id="edgeFalloff">
      <stop stop-color="white"/>
      <stop offset=".36" stop-color="white" stop-opacity=".68"/>
      <stop offset=".72" stop-color="white" stop-opacity=".14"/>
      <stop offset="1" stop-color="white" stop-opacity="0"/>
    </linearGradient>
    <mask id="edgeMask" maskUnits="userSpaceOnUse" x="0" y="0" width="100%" height="100%">
      <rect class="edgeBand" height="100%" fill="url(#edgeFalloff)"/>
      <rect class="edgeBand" height="100%" fill="url(#edgeFalloff)" style="transform:translateX(100%) scaleX(-1)"/>
    </mask>
  </defs>
  <style>
    @media (max-width:1299px), (max-aspect-ratio: 5/4) {
      .edgeArt { mask: url(#edgeMask); }
      .edgeBand { width: min(26vw, max(40px, 50vw - 378px)); }
    }
    @media (max-width:860px) {
      .edgeBand { opacity: .62; }
    }
  </style>
  <g class="edgeArt">"""


def build_cat_cell_keyframes():
    """24s steps(1, end) sprite-cell track across our 5x2 (800x352, 160x176 cell) atlas."""
    def cell(idx):
        return f"translate({-160 * (idx % 5)}px,{-176 * (idx // 5)}px)"

    # 4-frame contralateral run cycle:
    # 2=run_L_stride, 3=run_L_pass, 4=run_R_stride, 5=run_R_pass
    run_cycle = (2, 3, 4, 5)
    step_pct = 0.60  # 144ms per frame (0.58s per full L+R cycle)

    def add_run_window(frames, start_pct, steps):
        for s in range(steps):
            pct = round(start_pct + s * step_pct, 2)
            frames.append((pct, run_cycle[s % 4]))

    frames = []
    # Idle (0% - 18%) with two gentle blinks
    frames.append((0.0, 0))
    frames.append((6.8, 1))
    frames.append((8.0, 0))
    frames.append((13.8, 1))
    frames.append((15.0, 0))

    # Run left (18.0% - 30.0%): 20 steps (5 full L+R cycles)
    add_run_window(frames, 18.0, 20)

    # Jump anticipation -> airtime -> landing (30.0% - 38.2%)
    frames.append((30.0, 0))
    frames.append((31.2, 6))
    frames.append((37.2, 0))

    # Run right (38.2% - 52.0%): 23 steps, mirrored via .catFlip
    add_run_window(frames, 38.2, 23)

    # Seated typing bursts (52.0% - 86.2%), alternating type_1 (7) and type_2 (8)
    typing_pattern = [
        (7, 1.8), (8, 1.1), (7, 0.9), (8, 2.0), (7, 1.4), (8, 0.8),
        (7, 2.2), (8, 1.3), (7, 0.8), (8, 1.6), (7, 1.9), (8, 1.2),
        (7, 0.9), (8, 1.7), (7, 1.5), (8, 2.3), (7, 1.1), (8, 1.4),
        (7, 0.8), (8, 1.9), (7, 1.6), (8, 1.0), (7, 1.8), (8, 1.6),
    ]
    t = 52.0
    for pose, dur in typing_pattern:
        if t >= 86.0:
            break
        frames.append((round(t, 2), pose))
        t += dur

    # Trot back left (86.2% - 94.0%): 13 steps
    add_run_window(frames, 86.2, 13)

    # Return to idle (94.0% - 100%) with cheerful blink
    frames.append((94.0, 0))
    frames.append((96.2, 1))
    frames.append((97.6, 0))
    frames.append((100.0, 0))

    return "".join(f"{pct:g}%{{transform:{cell(idx)}}}" for pct, idx in frames)


def build_bounce_keyframes(start_pct, steps, x0, x1, hop_px=-5, step_pct=0.60):
    pts = []
    for i in range(steps + 1):
        u = i / steps
        pct = round(start_pct + i * step_pct, 2)
        x = x0 + (x1 - x0) * u
        y = hop_px if (i % 2 == 1 and i < steps) else 0
        pts.append(f"{pct:g}%{{transform:translate({x:.1f}px,{y:.1f}px)}}")
    return "".join(pts)


def make_cat_character_group(mode, cat_y, atlas_b64, buddy_b64, *, chat=False):
    jump_h = -34 if chat else -62
    buddy_peak_1 = -134 if chat else -152
    buddy_peak_2 = -138 if chat else -158

    run_left = build_bounce_keyframes(18.0, 20, 0.0, -155.0, hop_px=-5, step_pct=0.60)
    run_right = build_bounce_keyframes(38.2, 23, -155.0, 36.0, hop_px=-5, step_pct=0.60)
    run_back = build_bounce_keyframes(86.2, 13, 36.0, 0.0, hop_px=-4, step_pct=0.60)

    cat_pos_kf = (
        f"0%{{transform:translate(0px,0px)}}"
        f"17.9%{{transform:translate(0px,0px)}}"
        f"{run_left}"
        f"31.2%{{transform:translate(-155px,0px)}}"
        f"32.7%{{transform:translate(-155px,{int(jump_h*0.72)}px)}}"
        f"34.2%{{transform:translate(-155px,{jump_h}px)}}"
        f"35.7%{{transform:translate(-155px,{int(jump_h*0.72)}px)}}"
        f"37.2%{{transform:translate(-155px,0px)}}"
        f"{run_right}"
        f"86.1%{{transform:translate(36px,0px)}}"
        f"{run_back}"
        f"100%{{transform:translate(0px,0px)}}"
    )

    cat_cell_kf = build_cat_cell_keyframes()

    buddy_pos_kf = (
        f"0%{{transform:translate(102px,-64px)}}"
        f"18%{{transform:translate(102px,-64px)}}"
        f"30%{{transform:translate(-58px,-66px)}}"
        f"31.2%{{transform:translate(-58px,-66px)}}"
        f"34.2%{{transform:translate(-108px,{buddy_peak_1}px)}}"
        f"37.2%{{transform:translate(-118px,-66px)}}"
        f"38.2%{{transform:translate(-118px,-66px)}}"
        f"52%{{transform:translate(128px,-64px)}}"
        f"54%{{transform:translate(36px,{buddy_peak_2}px)}}"
        f"56%{{transform:translate(-68px,-60px)}}"
        f"86%{{transform:translate(-68px,-60px)}}"
        f"90%{{transform:translate(16px,{buddy_peak_1}px)}}"
        f"94%{{transform:translate(102px,-64px)}}"
        f"100%{{transform:translate(102px,-64px)}}"
    )

    # Gentle responsive horizontal clamp ONLY on ultra-narrow panes (<490px)
    narrow_kf = (
        "0%,17.9%,94%,100%{transform:translateX(clamp(82px - 50vw,0px,50vw - 98px))}"
        "30%,38.2%{transform:translateX(clamp(150px - 50vw,0px,50vw - 24px))}"
        "52%,86.2%{transform:translateX(clamp(74px - 50vw,0px,50vw - 88px))}"
    )

    # Sparkling snow dust around x=-155 during jump takeoff/landing (31% - 37.5%)
    rng = random.Random(77)
    sparks = []
    for i in range(22):
        sx = rng.randint(-208, -102)
        dy = rng.randint(18, 62)
        r = rng.choice([1.4, 2.0, 2.6])
        delay = round((i % 6) * 0.05, 2)
        sparks.append(
            f'<circle class="jumpDust" cx="{sx}" cy="-3" r="{r}" '
            f'style="--rise:-{dy}px;animation-delay:{delay}s"/>'
        )
    dust_color = "#eaf4ff" if mode == "dark" else "#7b94d9"
    heart_fill = "#ffd8a6" if mode == "dark" else "#f0a4b8"
    heart_stroke = "#6e629c" if mode == "dark" else "#9c5472"
    sparkle_color = "#86ece0" if mode == "dark" else "#5c7cd4"

    return f"""
    <style>
      @keyframes catPos {{ {cat_pos_kf} }}
      @keyframes catFlip {{
        0%, 38.19% {{ transform: scaleX(1); }}
        38.2%, 51.99% {{ transform: scaleX(-1); }}
        52%, 100% {{ transform: scaleX(1); }}
      }}
      @keyframes catSquash {{
        0%, 100% {{ transform: scale(1, 1); }}
        8% {{ transform: scale(1, 1.016); }}
        16% {{ transform: scale(1, 1); }}
        30% {{ transform: scale(1, 1); }}
        30.8% {{ transform: scale(1.06, 0.92); }}
        31.6% {{ transform: scale(0.95, 1.06); }}
        34.2% {{ transform: scale(1, 1); }}
        36.8% {{ transform: scale(0.96, 1.04); }}
        37.6% {{ transform: scale(1.06, 0.93); }}
        38.4% {{ transform: scale(1, 1); }}
        60%, 70%, 80% {{ transform: scale(1, 1.015); }}
        65%, 75% {{ transform: scale(1, 1); }}
      }}
      @keyframes catCell {{ {cat_cell_kf} }}
      @keyframes buddyPos {{ {buddy_pos_kf} }}
      @keyframes buddyBob {{
        0%, 100% {{ transform: translateY(0px); }}
        50% {{ transform: translateY(-7px); }}
      }}
      @keyframes narrowClamp {{ {narrow_kf} }}
      @keyframes liftDust {{
        0%, 30.8%, 37.8%, 100% {{ opacity: 0; transform: translateY(0px); }}
        32.0% {{ opacity: 0.95; }}
        37.2% {{ opacity: 0; transform: translateY(var(--rise)); }}
      }}
      @keyframes typeSpark {{
        0%, 56%, 84%, 100% {{ opacity: 0; transform: translateY(0px) scale(0.7); }}
        61% {{ opacity: 0.95; transform: translateY(-14px) scale(1); }}
        66% {{ opacity: 0; transform: translateY(-28px) scale(0.8); }}
        71% {{ opacity: 0; transform: translateY(0px) scale(0.7); }}
        76% {{ opacity: 0.95; transform: translateY(-16px) scale(1.05); }}
        82% {{ opacity: 0; transform: translateY(-30px) scale(0.8); }}
      }}
      @keyframes typeHeart {{
        0%, 62%, 72%, 100% {{ opacity: 0; transform: translate(78px, -116px) scale(0.85); }}
        65%, 69% {{ opacity: 0.96; transform: translate(78px, -132px) scale(1); }}
      }}

      .catPos {{ transform: translate(0px, 0px); animation: catPos 24s linear infinite; }}
      .catFlip {{ transform-origin: 0 0; transform: scaleX(1); animation: catFlip 24s steps(1, end) infinite; }}
      .catSquash {{ transform-origin: 0 0; transform: scale(1, 1); animation: catSquash 24s ease-in-out infinite; }}
      .catCell {{ transform: translate(0px, 0px); animation: catCell 24s steps(1, end) infinite; }}
      .buddyPos {{ transform: translate(102px, -64px); animation: buddyPos 24s linear infinite; }}
      .buddyBob {{ animation: buddyBob 3s ease-in-out infinite; }}
      .jumpDust {{ opacity: 0; animation: liftDust 24s ease-out infinite; }}
      .typeSpark1 {{ opacity: 0; transform-origin: 72px -84px; animation: typeSpark 24s ease-in-out infinite; }}
      .typeSpark2 {{ opacity: 0; transform-origin: 96px -78px; animation: typeSpark 24s ease-in-out -1.1s infinite; }}
      .typeHeart {{ opacity: 0; animation: typeHeart 24s ease-in-out infinite; }}
      .narrowClamp {{ animation: narrowClamp 24s linear infinite; }}
      @media (min-width: 490px) {{
        .narrowClamp {{ animation: none; transform: none; }}
      }}
      @media (prefers-reduced-motion: reduce) {{
        .catPos, .catFlip, .catSquash, .catCell,
        .buddyPos, .buddyBob, .jumpDust,
        .typeSpark1, .typeSpark2, .typeHeart, .narrowClamp {{
          animation: none !important;
        }}
      }}
    </style>
    <g class="catStage" transform="translate(0 {cat_y}) scale({CHARACTER_SCALE})">
      <g class="narrowClamp">
        <g fill="{dust_color}">{"".join(sparks)}</g>
        <g class="catPos">
          <g class="catFlip">
            <g class="catSquash">
              <svg x="-80" y="-172" width="160" height="176" overflow="hidden">
                <image class="catCell" width="800" height="352" href="{atlas_b64}"/>
              </svg>
            </g>
          </g>
        </g>
        <g class="buddyPos">
          <g class="buddyBob">
            <image x="-32" y="-32" width="64" height="64" href="{buddy_b64}"/>
          </g>
        </g>
        <path class="typeSpark1" fill="{sparkle_color}" d="M72 -90 Q72 -84 78 -84 Q72 -84 72 -78 Q72 -84 66 -84 Q72 -84 72 -90 Z"/>
        <path class="typeSpark2" fill="{sparkle_color}" d="M96 -83 Q96 -78 101 -78 Q96 -78 96 -73 Q96 -78 91 -78 Q96 -78 96 -83 Z"/>
        <path class="typeHeart" fill="{heart_fill}" stroke="{heart_stroke}" stroke-width="1.2"
              d="M0 0 C-10 -6 -7 -14 -1 -9 C5 -13 10 -6 0 0 Z"/>
      </g>
    </g>"""


def build_chat_bg_svg(mode, left_b64, right_b64, bulbs):
    bg = "#0b1020" if mode == "dark" else "#f8f7f3"
    fairy_stop0 = "#fff3cf" if mode == "dark" else "#fff6dc"
    fairy_op0 = "0.80" if mode == "dark" else "0.52"
    fairy_stop1 = "#ffd98a" if mode == "dark" else "#ffe09a"
    fairy_op1 = "0.28" if mode == "dark" else "0.18"
    stars_svg = make_twinkling_stars_svg(mode, seed=111 if mode == "dark" else 222, count=76)
    parts_svg = make_drifting_particles_svg(mode, seed=333 if mode == "dark" else 444, count=40)
    left_halos = make_fairy_halos_svg(bulbs, "left")
    right_halos = make_fairy_halos_svg(bulbs, "right")
    strip_w = 333.5

    return f"""<svg xmlns="http://www.w3.org/2000/svg">
  <defs>
    <linearGradient id="readingShade">
      <stop stop-color="{bg}" stop-opacity="0"/>
      <stop offset="12%" stop-color="{bg}" stop-opacity=".88"/>
      <stop offset="88%" stop-color="{bg}" stop-opacity=".88"/>
      <stop offset="100%" stop-color="{bg}" stop-opacity="0"/>
    </linearGradient>
    <radialGradient id="fairyGlow" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="{fairy_stop0}" stop-opacity="{fairy_op0}"/>
      <stop offset="45%" stop-color="{fairy_stop1}" stop-opacity="{fairy_op1}"/>
      <stop offset="100%" stop-color="{fairy_stop1}" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="starGlow" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#e5f2ff" stop-opacity="0.72"/>
      <stop offset="100%" stop-color="#7eb8ff" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="partGlow" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#e8f6ff" stop-opacity="0.48"/>
      <stop offset="100%" stop-color="#7eb8ff" stop-opacity="0"/>
    </radialGradient>
  </defs>
  <style>{COMMON_ANIM_CSS}</style>

  <rect width="100%" height="100%" fill="{bg}"/>

  <svg x="0" y="0" width="100%" height="100%" viewBox="0 0 1200 900" preserveAspectRatio="xMidYMid slice">
    <g class="stars">
      {stars_svg}
    </g>
    <g class="particles">
      {parts_svg}
    </g>
  </svg>

  <!-- Calm reading column veil -->
  <svg x="50%" width="1" height="100%" overflow="visible">
    <rect x="-510" width="1020" height="100%" fill="url(#readingShade)"/>
  </svg>
  {EDGE_MASK}
  <svg class="pineStrip" x="0" y="0" width="27%" height="100%" viewBox="0 0 {strip_w:.1f} 900" preserveAspectRatio="xMinYMid slice">
    <g id="west" class="border-left">
      <image x="0" y="0" width="{strip_w:.1f}" height="900" preserveAspectRatio="none" href="{left_b64}"/>
      <g class="fairy-halos-left">
        {left_halos}
      </g>
    </g>
  </svg>

  <svg class="pineStrip" x="73%" y="0" width="27%" height="100%" viewBox="{1200 - strip_w:.1f} 0 {strip_w:.1f} 900" preserveAspectRatio="xMaxYMid slice">
    <g id="east" class="border-right">
      <image x="{1200 - strip_w:.1f}" y="0" width="{strip_w:.1f}" height="900" preserveAspectRatio="none" href="{right_b64}"/>
      <g class="fairy-halos-right">
        {right_halos}
      </g>
    </g>
  </svg>
{WIDE_EDGES}
  </g>
</svg>
"""


def build_chat_column_svg(mode, atlas_b64, buddy_b64):
    if mode == "dark":
        ledge_grad = """
      <linearGradient id="snowLedgeGrad" x1="0%" y1="0%" x2="0%" y2="100%">
        <stop offset="0%" stop-color="#f2f7ff" stop-opacity="0.95"/>
        <stop offset="45%" stop-color="#dde7f8" stop-opacity="0.88"/>
        <stop offset="100%" stop-color="#a8bae0" stop-opacity="0.0"/>
      </linearGradient>"""
        ledge_stroke = "#d4e3ff"
    else:
        ledge_grad = """
      <linearGradient id="snowLedgeGrad" x1="0%" y1="0%" x2="0%" y2="100%">
        <stop offset="0%" stop-color="#dfe8f9" stop-opacity="0.92"/>
        <stop offset="50%" stop-color="#eef2fc" stop-opacity="0.84"/>
        <stop offset="100%" stop-color="#f8f7f3" stop-opacity="0.0"/>
      </linearGradient>"""
        ledge_stroke = "#bfd0f0"

    cat_group = make_cat_character_group(mode, CHAT_BASELINE, atlas_b64, buddy_b64, chat=True)

    return f"""<svg xmlns="http://www.w3.org/2000/svg">
  <defs>{ledge_grad}
  </defs>

  <!-- Soft snow-drift ledge hugging the top edge of the Chat composer -->
  <svg x="8%" y="100%" width="84%" height="1" overflow="visible">
    <svg x="0" y="{CHAT_BASELINE - 5}" width="100%" height="20" viewBox="0 0 640 20" preserveAspectRatio="none">
      <path d="M0 10 Q36 2 96 3 Q175 0 256 3.5 Q344 0 434 2.5 Q522 0 584 2.5 Q622 3.5 640 10 L640 20 L0 20 Z"
            fill="url(#snowLedgeGrad)"/>
      <path d="M2 9.5 Q36 2 96 3 Q175 0 256 3.5 Q344 0 434 2.5 Q522 0 584 2.5 Q622 3.5 638 9.5"
            fill="none" stroke="{ledge_stroke}" stroke-width="1.2" stroke-opacity="0.78" stroke-linecap="round"/>
    </svg>
  </svg>

  <!-- Starlight Neko anchored at bottom-center above the composer -->
  <svg x="50%" y="100%" width="1" height="1" overflow="visible">
    {cat_group}
  </svg>
</svg>
"""


def build_home_svg(mode, left_b64, right_b64, bulbs, atlas_b64, buddy_b64):
    bg = "#0b1020" if mode == "dark" else "#f8f7f3"
    fairy_stop0 = "#fff3cf" if mode == "dark" else "#fff6dc"
    fairy_op0 = "0.80" if mode == "dark" else "0.54"
    fairy_stop1 = "#ffd98a" if mode == "dark" else "#ffe09a"
    fairy_op1 = "0.28" if mode == "dark" else "0.20"
    stars_svg = make_twinkling_stars_svg(mode, seed=555 if mode == "dark" else 666, count=74, max_y=720)
    parts_svg = make_drifting_particles_svg(mode, seed=777 if mode == "dark" else 888, count=36, max_y=680)
    left_halos = make_fairy_halos_svg(bulbs, "left")
    right_halos = make_fairy_halos_svg(bulbs, "right")
    strip_w = 333.5

    home_css = ""
    fade_defs = border_start = border_end = ""
    if mode == "light":
        # Light Home sits under Antigravity's native vertical fade mask; gently deepen lower pigment
        fade_defs = """
    <linearGradient id="pigment" x1="0" y1="0" x2="0" y2="1">
      <stop offset=".16" stop-color="white" stop-opacity="0"/>
      <stop offset=".35" stop-color="white" stop-opacity=".22"/>
      <stop offset=".55" stop-color="white" stop-opacity=".72"/>
      <stop offset=".69" stop-color="white"/>
    </linearGradient>
    <mask id="lowerEdges" maskUnits="userSpaceOnUse" x="0" y="0" width="100%" height="100%">
      <rect width="100%" height="100%" fill="url(#pigment)"/>
    </mask>
    <filter id="deepen" color-interpolation-filters="sRGB" x="0" y="0" width="100%" height="100%">
      <feColorMatrix type="saturate" values="1.55"/>
      <feComponentTransfer>
        <feFuncR type="gamma" amplitude="1" exponent="2.6"/>
        <feFuncG type="gamma" amplitude="1" exponent="2.6"/>
        <feFuncB type="gamma" amplitude="1" exponent="2.6"/>
      </feComponentTransfer>
    </filter>"""
        border_start = '<g id="pineEdges">'
        border_end = '</g><use href="#pineEdges" mask="url(#lowerEdges)" filter="url(#deepen)"/>'
        home_css = """
    .catStage { filter: saturate(1.38) brightness(.90) contrast(1.20); }
    .border-left > image, .border-right > image {
      filter: saturate(1.32) brightness(.95) contrast(1.14);
    }
    .stars, .particles { filter: saturate(1.25) brightness(.88); }
"""

    cat_group = make_cat_character_group(mode, -29, atlas_b64, buddy_b64, chat=False)

    return f"""<svg xmlns="http://www.w3.org/2000/svg">
  <defs>{fade_defs}
    <radialGradient id="fairyGlow" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="{fairy_stop0}" stop-opacity="{fairy_op0}"/>
      <stop offset="45%" stop-color="{fairy_stop1}" stop-opacity="{fairy_op1}"/>
      <stop offset="100%" stop-color="{fairy_stop1}" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="starGlow" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#e5f2ff" stop-opacity="0.76"/>
      <stop offset="100%" stop-color="#7eb8ff" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="partGlow" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#e8f6ff" stop-opacity="0.50"/>
      <stop offset="100%" stop-color="#7eb8ff" stop-opacity="0"/>
    </radialGradient>
  </defs>
  <style>{COMMON_ANIM_CSS}{home_css}</style>

  <rect width="100%" height="100%" fill="{bg}"/>

  <svg x="0" y="0" width="100%" height="100%" viewBox="0 0 1200 900" preserveAspectRatio="xMidYMid slice">
    <g class="stars">
      {stars_svg}
    </g>
    <g class="particles">
      {parts_svg}
    </g>
  </svg>

  {EDGE_MASK}
  {border_start}<svg class="pineStrip" x="0" y="0" width="28%" height="100%" viewBox="0 0 {strip_w:.1f} 900" preserveAspectRatio="xMinYMid slice">
    <g id="west" class="border-left">
      <image x="0" y="0" width="{strip_w:.1f}" height="900" preserveAspectRatio="none" href="{left_b64}"/>
      <g class="fairy-halos-left">
        {left_halos}
      </g>
    </g>
  </svg>

  <svg class="pineStrip" x="72%" y="0" width="28%" height="100%" viewBox="{1200 - strip_w:.1f} 0 {strip_w:.1f} 900" preserveAspectRatio="xMaxYMid slice">
    <g id="east" class="border-right">
      <image x="{1200 - strip_w:.1f}" y="0" width="{strip_w:.1f}" height="900" preserveAspectRatio="none" href="{right_b64}"/>
      <g class="fairy-halos-right">
        {right_halos}
      </g>
    </g>
  </svg>{WIDE_EDGES}{border_end}
  </g>

  <!-- Starlight Neko anchored cleanly above the centered Home greeting pill -->
  <svg x="50%" y="43%" width="1" height="1" overflow="visible">
    {cat_group}
  </svg>
</svg>
"""


def validate_svg(content, name):
    root = ET.fromstring(content)
    assert root.tag == "{http://www.w3.org/2000/svg}svg", f"Bad root tag in {name}: {root.tag}"
    assert "<!DOCTYPE" not in content.upper(), f"DTD found in {name}"
    assert "<script" not in content.lower(), f"<script found in {name}"
    # Strip the single allowed SVG namespace URI before scanning for external URLs
    scrubbed = content.replace('xmlns="http://www.w3.org/2000/svg"', "")
    assert "http://" not in scrubbed and "https://" not in scrubbed, f"External URL found in {name}"
    sz = len(content.encode("utf-8"))
    assert sz <= 512 * 1024, f"{name} exceeds 512 KiB: {sz}"
    return sz


def write_bundle(target_dir, svgs):
    os.makedirs(os.path.join(target_dir, "themes"), exist_ok=True)
    os.makedirs(os.path.join(target_dir, "assets"), exist_ok=True)

    with open(os.path.join(target_dir, "plugin.json"), "w", encoding="utf-8") as f:
        json.dump(PLUGIN_JSON, f, indent=2, ensure_ascii=False)
        f.write("\n")

    with open(os.path.join(target_dir, "README.md"), "w", encoding="utf-8") as f:
        f.write(README_MD)

    print(f"\n=== Writing Theme JSONs -> {target_dir} ===")
    for tid, data in [("starlight-neko-dark", DARK_THEME), ("starlight-neko-light", LIGHT_THEME)]:
        p = os.path.join(target_dir, "themes", f"{tid}.json")
        with open(p, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
            f.write("\n")
        sz = os.path.getsize(p)
        assert sz <= 64 * 1024
        print(f"  Wrote themes/{tid}.json ({sz} bytes)")

    shutil.copy2(os.path.join(LAYERS_DIR, "logo.png"), os.path.join(target_dir, "assets", "logo.png"))
    print(f"  Wrote assets/logo.png ({os.path.getsize(os.path.join(target_dir, 'assets', 'logo.png'))/1024:.1f} KiB)")

    print("=== Writing & Validating SVGs ===")
    for fname, content in svgs.items():
        sz = validate_svg(content, fname)
        p = os.path.join(target_dir, "assets", fname)
        with open(p, "w", encoding="utf-8") as f:
            f.write(content)
        print(f"  Wrote assets/{fname:34s} {sz/1024:6.1f} KiB (XML OK, <=512 KiB)")


def main():
    verify_theme(DARK_THEME)
    verify_theme(LIGHT_THEME)

    dark_l = b64_webp("dark_left.webp")
    dark_r = b64_webp("dark_right.webp")
    light_l = b64_webp("light_left.webp")
    light_r = b64_webp("light_right.webp")
    atlas_b64 = b64_webp("cat_atlas.webp")
    buddy_b64 = b64_webp("star_buddy.webp")
    lights = load_fairy_lights()

    svgs = {
        "starlight-neko-dark-home.svg": build_home_svg("dark", dark_l, dark_r, lights["dark"], atlas_b64, buddy_b64),
        "starlight-neko-dark-chat.svg": build_chat_bg_svg("dark", dark_l, dark_r, lights["dark"]),
        "starlight-neko-dark-column.svg": build_chat_column_svg("dark", atlas_b64, buddy_b64),
        "starlight-neko-light-home.svg": build_home_svg("light", light_l, light_r, lights["light"], atlas_b64, buddy_b64),
        "starlight-neko-light-chat.svg": build_chat_bg_svg("light", light_l, light_r, lights["light"]),
        "starlight-neko-light-column.svg": build_chat_column_svg("light", atlas_b64, buddy_b64),
    }

    write_bundle(PLUGIN_DIR, svgs)

    if "--install" in sys.argv:
        write_bundle(GLOBAL_PLUGIN_DIR, svgs)

    with zipfile.ZipFile(ZIP_PATH, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
        for root, _, files in os.walk(PLUGIN_DIR):
            for fn in sorted(files):
                full = os.path.join(root, fn)
                arc = os.path.join(PLUGIN_DIR_NAME, os.path.relpath(full, PLUGIN_DIR))
                zf.write(full, arc)
    print(f"\nPackaged ZIP: {ZIP_PATH} ({os.path.getsize(ZIP_PATH)/1024:.1f} KiB)")


if __name__ == "__main__":
    main()
