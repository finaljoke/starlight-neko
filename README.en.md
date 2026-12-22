# Starlight Neko · Google Antigravity Animated Theme

Inspired by [zanedonkey/gemini-cat](https://github.com/zanedonkey/gemini-cat) (original work by [@eliza_huang](https://x.com/eliza_huang)) · **100% original artwork, palettes, and 4-frame contralateral run animation** · [中文](./README.md)

[Direct Download ZIP (v1.0.0)](https://github.com/finaljoke/starlight-neko/releases/download/v1.0.0/starlight-neko-theme-plugin.zip) · One archive includes both **Dark (Aurora Starry Night)** and **Light (First-Snow Watercolor)** themes.

![Starlight Neko dark aurora starry night and light first-snow watercolor chat preview](./starlight-neko-preview.jpg)

## Install in Three Steps

Requires the Antigravity desktop app v2.42.0 or later. Antigravity Web is not supported.

1. Download [starlight-neko-theme-plugin.zip](https://github.com/finaljoke/starlight-neko/releases/download/v1.0.0/starlight-neko-theme-plugin.zip) (under **Assets** on the release page).
2. Extract the entire `starlight-neko` folder into `~/.gemini/config/plugins/`. On Windows, paste `%USERPROFILE%\.gemini\config\plugins\` into File Explorer. Confirm `starlight-neko/plugin.json` exists directly inside the plugins folder.
3. Open **Plugins → Installed → Starlight Neko** in Antigravity (the sidebar was labeled **Customizations** in earlier versions), then click **Apply** under **Themes**. Switch between modes or revert to `Default` anytime under **Settings → Appearance → Preset**.

## Highlights

- **Paired Dark & Light Modes (WCAG AA verified, 18 Prism syntax tokens)**:
  - **Dark (Aurora Starry Night)**: Deep midnight navy (`#0b1020`), slate card (`#151d33`), starlight primary accent (`#85b8ff`), aqua inline code (`#7ee3db`), `16.29:1` body contrast.
  - **Light (First-Snow Watercolor)**: Warm ivory paper (`#f8f7f3`), frost card (`#fdfdfa`), indigo accent (`#4154c9`), teal inline code (`#1b6f78`), `13.85:1` body contrast.
- **Original Chibi Starlight Neko with 4-Frame Contralateral Run Cycle**:
  - Seamless 24-second loop: idle blinks → run left → hop with snow dust → run right → sit and type on a glowing mini laptop (with floating sparkles & heart) → trot back to idle, accompanied by a bobbing pastel star spirit.
  - Full 4-frame alternating run cycle (`run_L_stride` → `run_L_pass` → `run_R_stride` → `run_R_pass`) with opposite arm swing, tucked mid-swing passing arms, proper foreground/background leg overlap, and uniform far-leg cool depth shading while preserving her smooth starry A-line dress and flat white-cuffed boots.
- **Responsive Layered Animated SVG Wallpapers** (`home`, `chat`, `chatColumn`):
  - Multi-frequency twinkling stars, drifting snow particles, gently swaying frosted pine/blossom/berry watercolor borders, and pulsing golden fairy-light halos placed at detected bulb centroids.
  - Ultrawide aspect-ratio guard (`14/9`) prevents border zoom distortion, and narrow split panes (`max-width: 1299px` / `max-aspect-ratio: 5/4`) smoothly feather side edges into the background.
  - Full `@media (prefers-reduced-motion: reduce)` support.

## Development

Uses **Python 3 stdlib only** for building the plugin and ZIP:

```bash
# Verify WCAG AA contrast, XML validity, and size limits; rebuild plugin folder & ZIP
python3 dev/build_theme.py

# Rebuild and update ~/.gemini/config/plugins/starlight-neko/ in-place
python3 dev/build_theme.py --install

# Render Dark & Light preview banner and local QA sheets (requires ImageMagick + Pillow)
python3 dev/render_qa.py
```

Processed layers live under `dev/layers/`; build outputs are written to `starlight-neko/` and `starlight-neko-theme-plugin.zip`.
