import os
import subprocess
from PIL import Image, ImageDraw

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
REPO_DIR = os.path.dirname(BASE_DIR)
PLUGIN_ASSETS = os.path.join(REPO_DIR, "starlight-neko", "assets")
QA_DIR = os.path.join(BASE_DIR, "qa")
os.makedirs(QA_DIR, exist_ok=True)


def render_svg(src_name, out_png, width, height):
    src = os.path.join(PLUGIN_ASSETS, src_name)
    with open(src, "r", encoding="utf-8") as f:
        svg = f.read()
    patched = svg.replace(
        '<svg xmlns="http://www.w3.org/2000/svg">',
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}">',
        1,
    )
    tmp_svg = os.path.join(QA_DIR, f"_tmp_{width}x{height}_{src_name}")
    with open(tmp_svg, "w", encoding="utf-8") as f:
        f.write(patched)
    subprocess.run(["magick", "-background", "none", tmp_svg, out_png], check=True)
    os.remove(tmp_svg)
    return Image.open(out_png).convert("RGBA")


def draw_mock_composer(im, mode):
    w, h = im.size
    cw = min(768, w - 40)
    ch = 92
    x0 = (w - cw) // 2
    y1 = h - 11
    y0 = y1 - ch
    overlay = Image.new("RGBA", im.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(overlay)
    if mode == "dark":
        fill = (21, 29, 51, 245)
        border = (163, 194, 247, 76)
        txt = (158, 176, 214, 210)
        btn = (133, 184, 255, 255)
    else:
        fill = (253, 253, 250, 248)
        border = (130, 158, 222, 92)
        txt = (98, 110, 140, 210)
        btn = (65, 84, 201, 255)
    d.rounded_rectangle((x0, y0, x0 + cw, y1), radius=16, fill=fill, outline=border, width=2)
    d.text((x0 + 20, y0 + 22), "Ask anything, @ to mention, / for actions", fill=txt)
    d.ellipse((x0 + cw - 48, y1 - 44, x0 + cw - 16, y1 - 12), fill=btn)
    im.alpha_composite(overlay)


def make_chat_composite(mode, width=1440, height=900):
    bg = render_svg(f"starlight-neko-{mode}-chat.svg", os.path.join(QA_DIR, f"_{mode}_bg.png"), width, height)
    col_w = min(width, 864)
    col = render_svg(f"starlight-neko-{mode}-column.svg", os.path.join(QA_DIR, f"_{mode}_col.png"), col_w, height)
    comp = bg.copy()
    draw_mock_composer(comp, mode)
    comp.alpha_composite(col, ((width - col_w) // 2, 0))
    out_path = os.path.join(QA_DIR, f"preview_{mode}_chat.png")
    comp.save(out_path)
    return comp


def main():
    dark_chat = make_chat_composite("dark")
    light_chat = make_chat_composite("light")

    # Side-by-side README preview: 1920x600 JPEG
    pw, ph = 960, 600
    combo = Image.new("RGB", (pw * 2, ph), (11, 16, 32))
    combo.paste(dark_chat.resize((pw, ph), Image.Resampling.LANCZOS).convert("RGB"), (0, 0))
    combo.paste(light_chat.resize((pw, ph), Image.Resampling.LANCZOS).convert("RGB"), (pw, 0))
    d = ImageDraw.Draw(combo)
    d.line((pw, 0, pw, ph), fill=(160, 182, 232), width=2)

    out_jpg = os.path.join(REPO_DIR, "starlight-neko-preview.jpg")
    combo.save(out_jpg, format="JPEG", quality=90, optimize=True)
    print(f"Saved preview banner: {out_jpg} ({os.path.getsize(out_jpg)/1024:.1f} KiB)")

    # Also render Home previews for local QA
    render_svg("starlight-neko-dark-home.svg", os.path.join(QA_DIR, "preview_dark_home.png"), 1440, 900)
    render_svg("starlight-neko-light-home.svg", os.path.join(QA_DIR, "preview_light_home.png"), 1440, 900)
    print("Rendered all QA previews in dev/qa/")


if __name__ == "__main__":
    main()
