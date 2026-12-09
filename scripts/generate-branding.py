#!/usr/bin/env python3
"""
Siraj OS Branding Asset Generator
Reads distro-branding/logo.svg and generates normalized SVG marks, badges,
horizontal/vertical/bilingual lockups, Fedora-compatible pixmaps, hicolor
icon sizes, Plymouth, Calamares, Anaconda, Plasma/SDDM, and Web assets.
"""

import shutil
import xml.etree.ElementTree as ET
from pathlib import Path

from PIL import Image
from PySide6.QtCore import QRectF, Qt
from PySide6.QtGui import QColor, QFont, QGuiApplication, QImage, QPainter, QPainterPath
from PySide6.QtSvg import QSvgRenderer

ROOT = Path(__file__).resolve().parent.parent
SOURCE_SVG = ROOT / "logo.svg"

# User Coolors Palette + Fedora-inspired Neutrals
PALETTE = {
    "coral": "#EE6352",       # Flame Coral
    "emerald": "#59CD90",     # Emerald Mint
    "blue": "#3FA7D6",        # Primary Sky Blue (Siraj / Fedora-inspired core)
    "blue_dark": "#1D6FA5",   # Deep Cerulean (gradient / hover / contrast)
    "amber": "#FAC05E",       # Luminous Amber (Noor / Star / Lantern Glow)
    "peach": "#F79D84",       # Dawn Peach
    "midnight": "#0F1722",    # Deep Midnight (Dark UI / Splash / Plymouth)
    "slate": "#18222F",       # Slate Ink (Light-bg primary dark)
    "charcoal": "#1A1A1A",    # Pure Charcoal Mono
    "white": "#FFFFFF",       # Pure White
    "offwhite": "#FAFAFA",    # Fedora-style off-white (#fafafa)
    "breeze_text": "#232629", # KDE Breeze symbolic color
}

# Bounding box of original logo.svg paths:
# x in [154.840, 497.113] -> w = 342.273, cx = 325.9765
# y in [196.904, 470.805] -> h = 273.901, cy = 333.8545
ORIG_W = 342.273
ORIG_H = 273.901
ORIG_CX = 325.9765
ORIG_CY = 333.8545

# Fedora-inspired leaf-squircle (3 rounded corners r=60, bottom-left anchor r=18) inside 256x256 (box 8..248)
LEAF_SQUIRCLE_D = "M 68,8 H 188 A 60,60 0 0 1 248,68 V 188 A 60,60 0 0 1 188,248 H 26 A 18,18 0 0 1 8,230 V 68 A 60,60 0 0 1 68,8 Z"


def ensure_app():
    return QGuiApplication.instance() or QGuiApplication(["siraj-brand", "-platform", "offscreen"])


def load_source_paths():
    tree = ET.parse(SOURCE_SVG)
    root = tree.getroot()
    ns = {"svg": "http://www.w3.org/2000/svg"}
    paths = [p.attrib["d"].strip() for p in root.findall(".//svg:path", ns)]
    if len(paths) < 3:
        raise RuntimeError(f"Expected 3 vector paths in {SOURCE_SVG}, found {len(paths)}")
    return paths[0], paths[1], paths[2]  # arch+path, crescent, star


def qpainterpath_to_svg_d(qpath: QPainterPath) -> str:
    cmds = []
    i = 0
    n = qpath.elementCount()
    while i < n:
        el = qpath.elementAt(i)
        t = el.type
        if t == QPainterPath.ElementType.MoveToElement:
            if cmds:
                cmds.append("Z")
            cmds.append(f"M{el.x:.2f} {el.y:.2f}")
            i += 1
        elif t == QPainterPath.ElementType.LineToElement:
            cmds.append(f"L{el.x:.2f} {el.y:.2f}")
            i += 1
        elif t == QPainterPath.ElementType.CurveToElement:
            c1 = el
            c2 = qpath.elementAt(i + 1)
            end = qpath.elementAt(i + 2)
            cmds.append(f"C{c1.x:.2f} {c1.y:.2f} {c2.x:.2f} {c2.y:.2f} {end.x:.2f} {end.y:.2f}")
            i += 3
        else:
            i += 1
    if cmds:
        cmds.append("Z")
    return "".join(cmds)


def text_to_path(text: str, family: str, pixel_size: float, weight=QFont.Weight.Bold, letter_spacing: float = 0.0):
    f = QFont(family)
    f.setPixelSize(int(round(pixel_size)))
    f.setWeight(weight)
    if letter_spacing != 0.0:
        f.setLetterSpacing(QFont.SpacingType.AbsoluteSpacing, letter_spacing)
    p = QPainterPath()
    p.addText(0, 0, f, text)
    return qpainterpath_to_svg_d(p), p.boundingRect()


def write_svg(path: Path, content: str):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content.strip() + "\n", encoding="utf-8")


def render_svg_to_png(svg_path: Path, png_path: Path, width: int, height: int, bg_hex: str | None = None):
    png_path.parent.mkdir(parents=True, exist_ok=True)
    renderer = QSvgRenderer(str(svg_path))
    img = QImage(width, height, QImage.Format.Format_ARGB32)
    img.fill(0)
    painter = QPainter(img)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
    painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform, True)
    if bg_hex:
        painter.fillRect(0, 0, width, height, QColor(bg_hex))

    vb = renderer.viewBoxF()
    if vb.width() > 0 and vb.height() > 0:
        scale = min(width / vb.width(), height / vb.height())
        rw = vb.width() * scale
        rh = vb.height() * scale
        rx = (width - rw) / 2.0
        ry = (height - rh) / 2.0
        renderer.render(painter, QRectF(rx, ry, rw, rh))
    else:
        renderer.render(painter)
    painter.end()
    img.save(str(png_path), "PNG")


def emblem_group(arch_d, crescent_d, star_d, c_arch, c_crescent, c_star, target_w, cx, cy, opacity: float = 1.0):
    s = target_w / ORIG_W
    tx = cx - ORIG_CX * s
    ty = cy - ORIG_CY * s
    op_attr = f' opacity="{opacity}"' if opacity < 1.0 else ""
    return (
        f'  <g transform="translate({tx:.3f},{ty:.3f}) scale({s:.6f})"{op_attr}>\n'
        f'    <path d="{arch_d}" fill="{c_arch}"/>\n'
        f'    <path d="{crescent_d}" fill="{c_crescent}"/>\n'
        f'    <path d="{star_d}" fill="{c_star}"/>\n'
        f'  </g>'
    )


def build_mark_svg(arch_d, crescent_d, star_d, c_arch, c_crescent, c_star, opacity=1.0, size=256, padding_w=216, symbolic=False):
    if symbolic:
        s = padding_w / ORIG_W
        tx = size / 2.0 - ORIG_CX * s
        ty = size / 2.0 - ORIG_CY * s
        style = "\n  <defs><style>.ColorScheme-Text{color:#232629;}</style></defs>"
        grp = (
            f'  <g class="ColorScheme-Text" fill="currentColor" transform="translate({tx:.3f},{ty:.3f}) scale({s:.6f})">\n'
            f'    <path d="{arch_d}"/>\n'
            f'    <path d="{crescent_d}"/>\n'
            f'    <path d="{star_d}"/>\n'
            f'  </g>'
        )
    else:
        style = ""
        grp = emblem_group(arch_d, crescent_d, star_d, c_arch, c_crescent, c_star, padding_w, size / 2.0, size / 2.0, opacity)
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {size} {size}" width="{size}" height="{size}">'
        f'{style}\n{grp}\n</svg>'
    )


def build_badge_svg(arch_d, crescent_d, star_d, bg_fill, c_arch, c_crescent, c_star, defs_extra=""):
    grp = emblem_group(arch_d, crescent_d, star_d, c_arch, c_crescent, c_star, 184.0, 128.0, 129.0)
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 256 256" width="256" height="256">\n'
        f'{defs_extra}'
        f'  <path d="{LEAF_SQUIRCLE_D}" fill="{bg_fill}"/>\n'
        f'{grp}\n'
        f'</svg>'
    )


def build_lockup_svg(
    arch_d, crescent_d, star_d,
    c_arch, c_crescent, c_star, c_word,
    d_word, rect_w, d_xheight_rect,
    with_os=False, d_os="", rect_os=None, c_os_bg="#3FA7D6", c_os_fg="#FFFFFF",
    with_ar=False, d_ar="", rect_ar=None, c_ar="#3FA7D6",
    opacity=1.0,
    target_w=None, target_h=None,
):
    h = 260.0
    emblem_w = 212.0
    emblem_cx = 16.0 + emblem_w / 2.0
    emblem_cy = h / 2.0

    word_body_mid = d_xheight_rect.y() + d_xheight_rect.height() / 2.0
    wx = 16.0 + emblem_w + 34.0 - rect_w.x()
    wy = emblem_cy - word_body_mid

    right_edge = wx + rect_w.x() + rect_w.width()

    extra_elems = []
    if with_os and rect_os is not None:
        osx = right_edge + 18.0 - rect_os.x()
        osy = wy - 2.0
        pill_x = osx + rect_os.x() - 14.0
        pill_y = osy + rect_os.y() - 11.0
        pill_w = rect_os.width() + 28.0
        pill_h = rect_os.height() + 22.0
        extra_elems.append(f'  <rect x="{pill_x:.2f}" y="{pill_y:.2f}" width="{pill_w:.2f}" height="{pill_h:.2f}" rx="12" fill="{c_os_bg}"/>')
        extra_elems.append(f'  <path d="{d_os}" transform="translate({osx:.2f},{osy:.2f})" fill="{c_os_fg}"/>')
        right_edge = pill_x + pill_w

    if with_ar and rect_ar is not None:
        sep_x = right_edge + 26.0
        arx = sep_x + 26.0 - rect_ar.x()
        ary = emblem_cy - (rect_ar.y() + rect_ar.height() / 2.0) + 4.0
        extra_elems.append(f'  <rect x="{sep_x:.2f}" y="68" width="3" height="124" rx="1.5" fill="{c_ar}" opacity="0.45"/>')
        extra_elems.append(f'  <path d="{d_ar}" transform="translate({arx:.2f},{ary:.2f})" fill="{c_ar}"/>')
        right_edge = arx + rect_ar.x() + rect_ar.width()

    vb_w = int(round(right_edge + 24.0))
    out_w = target_w or vb_w
    out_h = target_h or int(h)

    op_attr = f' opacity="{opacity}"' if opacity < 1.0 else ""
    grp = emblem_group(arch_d, crescent_d, star_d, c_arch, c_crescent, c_star, emblem_w, emblem_cx, emblem_cy)
    extras = "\n".join(extra_elems)
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {vb_w} {int(h)}" width="{out_w}" height="{out_h}">\n'
        f'  <g{op_attr}>\n'
        f'{grp}\n'
        f'  <path d="{d_word}" transform="translate({wx:.2f},{wy:.2f})" fill="{c_word}"/>\n'
        f'{extras}\n'
        f'  </g>\n'
        f'</svg>'
    )


def build_vertical_lockup_svg(arch_d, crescent_d, star_d, c_arch, c_crescent, c_star, c_word, c_sub, d_word, rect_w, d_sub, rect_sub):
    w = 360.0
    grp = emblem_group(arch_d, crescent_d, star_d, c_arch, c_crescent, c_star, 210.0, w / 2.0, 128.0)
    wx = w / 2.0 - (rect_w.x() + rect_w.width() / 2.0)
    wy = 286.0
    sx = w / 2.0 - (rect_sub.x() + rect_sub.width() / 2.0)
    sy = 332.0
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 360 360" width="360" height="360">\n'
        f'{grp}\n'
        f'  <path d="{d_word}" transform="translate({wx:.2f},{wy:.2f})" fill="{c_word}"/>\n'
        f'  <path d="{d_sub}" transform="translate({sx:.2f},{sy:.2f})" fill="{c_sub}"/>\n'
        f'</svg>'
    )


def save_ico(png_source: Path, ico_path: Path, sizes=(16, 32, 48, 256)):
    ico_path.parent.mkdir(parents=True, exist_ok=True)
    base = Image.open(png_source).convert("RGBA")
    base.save(ico_path, format="ICO", sizes=[(s, s) for s in sizes])


def main():
    ensure_app()
    arch_d, crescent_d, star_d = load_source_paths()

    d_word, rect_w = text_to_path("siraj", "Comfortaa", 142, QFont.Weight.Bold, letter_spacing=-2.0)
    _, rect_xbody = text_to_path("sira", "Comfortaa", 142, QFont.Weight.Bold, letter_spacing=-2.0)
    d_os, rect_os = text_to_path("OS", "Open Sans", 46, QFont.Weight.Bold, letter_spacing=3.0)
    d_ar, rect_ar = text_to_path("سراج", "Noto Sans Arabic", 118, QFont.Weight.Bold)
    d_vert_word, rect_vw = text_to_path("siraj", "Comfortaa", 78, QFont.Weight.Bold, letter_spacing=-1.0)
    d_vert_sub, rect_vsub = text_to_path("LINUX  •  NOOR", "Open Sans", 19, QFont.Weight.DemiBold, letter_spacing=3.5)

    vec_mark = ROOT / "vectors" / "mark"
    vec_badge = ROOT / "vectors" / "badge"
    vec_lock = ROOT / "vectors" / "lockup"

    # 1. Standalone Marks
    marks = {
        "siraj-mark-color.svg": build_mark_svg(arch_d, crescent_d, star_d, PALETTE["slate"], PALETTE["blue"], PALETTE["amber"]),
        "siraj-mark-blue.svg": build_mark_svg(arch_d, crescent_d, star_d, PALETTE["blue"], PALETTE["blue"], PALETTE["blue"]),
        "siraj-mark-mono-dark.svg": build_mark_svg(arch_d, crescent_d, star_d, PALETTE["charcoal"], PALETTE["charcoal"], PALETTE["charcoal"]),
        "siraj-mark-mono-light.svg": build_mark_svg(arch_d, crescent_d, star_d, PALETTE["white"], PALETTE["white"], PALETTE["white"]),
        "siraj-mark-symbolic.svg": build_mark_svg(arch_d, crescent_d, star_d, PALETTE["breeze_text"], PALETTE["breeze_text"], PALETTE["breeze_text"], symbolic=True),
        "siraj-mark-watermark-light.svg": build_mark_svg(arch_d, crescent_d, star_d, PALETTE["blue"], PALETTE["blue"], PALETTE["blue"], opacity=0.5),
        "siraj-mark-watermark-dark.svg": build_mark_svg(arch_d, crescent_d, star_d, PALETTE["white"], PALETTE["white"], PALETTE["white"], opacity=0.5),
        "siraj-mark-palette-warm.svg": build_mark_svg(arch_d, crescent_d, star_d, PALETTE["coral"], PALETTE["peach"], PALETTE["amber"]),
        "siraj-mark-palette-emerald.svg": build_mark_svg(arch_d, crescent_d, star_d, PALETTE["slate"], PALETTE["emerald"], PALETTE["amber"]),
    }
    for fname, svg in marks.items():
        write_svg(vec_mark / fname, svg)

    # 2. Fedora-inspired Leaf-Squircle Badges
    grad_defs = (
        '  <defs>\n'
        '    <linearGradient id="sirajGrad" x1="0%" y1="0%" x2="100%" y2="100%">\n'
        '      <stop offset="0%" stop-color="#3FA7D6"/>\n'
        '      <stop offset="100%" stop-color="#1D6FA5"/>\n'
        '    </linearGradient>\n'
        '  </defs>\n'
    )
    badges = {
        "siraj-badge-blue.svg": build_badge_svg(arch_d, crescent_d, star_d, PALETTE["blue"], PALETTE["offwhite"], PALETTE["offwhite"], PALETTE["amber"]),
        "siraj-badge-dark.svg": build_badge_svg(arch_d, crescent_d, star_d, PALETTE["midnight"], PALETTE["white"], PALETTE["blue"], PALETTE["amber"]),
        "siraj-badge-gradient.svg": build_badge_svg(arch_d, crescent_d, star_d, "url(#sirajGrad)", PALETTE["offwhite"], PALETTE["offwhite"], PALETTE["amber"], defs_extra=grad_defs),
        "siraj-badge-emerald.svg": build_badge_svg(arch_d, crescent_d, star_d, PALETTE["emerald"], PALETTE["midnight"], PALETTE["midnight"], PALETTE["white"]),
        "siraj-badge-coral.svg": build_badge_svg(arch_d, crescent_d, star_d, PALETTE["coral"], PALETTE["white"], PALETTE["white"], PALETTE["amber"]),
        "siraj-badge-amber.svg": build_badge_svg(arch_d, crescent_d, star_d, PALETTE["amber"], PALETTE["midnight"], PALETTE["midnight"], PALETTE["coral"]),
        "siraj-badge-mono-light.svg": build_badge_svg(arch_d, crescent_d, star_d, PALETTE["white"], PALETTE["midnight"], PALETTE["midnight"], PALETTE["midnight"]),
    }
    for fname, svg in badges.items():
        write_svg(vec_badge / fname, svg)

    # 3. Horizontal, Bilingual, Watermark & Vertical Lockups
    lockups = {
        "siraj-lockup-color.svg": build_lockup_svg(
            arch_d, crescent_d, star_d, PALETTE["slate"], PALETTE["blue"], PALETTE["amber"], PALETTE["slate"],
            d_word, rect_w, rect_xbody
        ),
        "siraj-lockup-darkbg.svg": build_lockup_svg(
            arch_d, crescent_d, star_d, PALETTE["white"], PALETTE["blue"], PALETTE["amber"], PALETTE["white"],
            d_word, rect_w, rect_xbody
        ),
        "siraj-lockup-mono-dark.svg": build_lockup_svg(
            arch_d, crescent_d, star_d, PALETTE["charcoal"], PALETTE["charcoal"], PALETTE["charcoal"], PALETTE["charcoal"],
            d_word, rect_w, rect_xbody
        ),
        "siraj-lockup-mono-light.svg": build_lockup_svg(
            arch_d, crescent_d, star_d, PALETTE["white"], PALETTE["white"], PALETTE["white"], PALETTE["white"],
            d_word, rect_w, rect_xbody
        ),
        "siraj-lockup-lightbackground.svg": build_lockup_svg(
            arch_d, crescent_d, star_d, PALETTE["blue"], PALETTE["blue"], PALETTE["blue"], PALETTE["blue"],
            d_word, rect_w, rect_xbody, opacity=0.5, target_w=280, target_h=80
        ),
        "siraj-lockup-darkbackground.svg": build_lockup_svg(
            arch_d, crescent_d, star_d, PALETTE["white"], PALETTE["white"], PALETTE["white"], PALETTE["white"],
            d_word, rect_w, rect_xbody, target_w=280, target_h=80
        ),
        "siraj-lockup-os-color.svg": build_lockup_svg(
            arch_d, crescent_d, star_d, PALETTE["slate"], PALETTE["blue"], PALETTE["amber"], PALETTE["slate"],
            d_word, rect_w, rect_xbody, with_os=True, d_os=d_os, rect_os=rect_os, c_os_bg=PALETTE["blue"], c_os_fg=PALETTE["white"]
        ),
        "siraj-lockup-os-darkbg.svg": build_lockup_svg(
            arch_d, crescent_d, star_d, PALETTE["white"], PALETTE["blue"], PALETTE["amber"], PALETTE["white"],
            d_word, rect_w, rect_xbody, with_os=True, d_os=d_os, rect_os=rect_os, c_os_bg=PALETTE["blue"], c_os_fg=PALETTE["white"]
        ),
        "siraj-lockup-bilingual-color.svg": build_lockup_svg(
            arch_d, crescent_d, star_d, PALETTE["slate"], PALETTE["blue"], PALETTE["amber"], PALETTE["slate"],
            d_word, rect_w, rect_xbody, with_ar=True, d_ar=d_ar, rect_ar=rect_ar, c_ar=PALETTE["blue"]
        ),
        "siraj-lockup-bilingual-darkbg.svg": build_lockup_svg(
            arch_d, crescent_d, star_d, PALETTE["white"], PALETTE["blue"], PALETTE["amber"], PALETTE["white"],
            d_word, rect_w, rect_xbody, with_ar=True, d_ar=d_ar, rect_ar=rect_ar, c_ar=PALETTE["amber"]
        ),
        "siraj-lockup-vertical-color.svg": build_vertical_lockup_svg(
            arch_d, crescent_d, star_d, PALETTE["slate"], PALETTE["blue"], PALETTE["amber"], PALETTE["slate"], PALETTE["blue"],
            d_vert_word, rect_vw, d_vert_sub, rect_vsub
        ),
        "siraj-lockup-vertical-darkbg.svg": build_vertical_lockup_svg(
            arch_d, crescent_d, star_d, PALETTE["white"], PALETTE["blue"], PALETTE["amber"], PALETTE["white"], PALETTE["amber"],
            d_vert_word, rect_vw, d_vert_sub, rect_vsub
        ),
    }
    for fname, svg in lockups.items():
        write_svg(vec_lock / fname, svg)

    # 4. Fedora-compatible /usr/share/pixmaps sizes
    pix = ROOT / "pixmaps"
    render_svg_to_png(vec_lock / "siraj-lockup-os-color.svg", pix / "siraj-logo.png", 521, 164)
    render_svg_to_png(vec_lock / "siraj-lockup-color.svg", pix / "siraj_logo_med.png", 279, 80)
    render_svg_to_png(vec_lock / "siraj-lockup-mono-light.svg", pix / "siraj_whitelogo_med.png", 279, 80)
    render_svg_to_png(vec_lock / "siraj-lockup-color.svg", pix / "siraj-logo-small.png", 150, 47)
    render_svg_to_png(vec_lock / "siraj-lockup-darkbg.svg", pix / "siraj-gdm-logo.png", 149, 43)
    render_svg_to_png(vec_badge / "siraj-badge-blue.svg", pix / "siraj-logo-sprite.png", 252, 252)
    render_svg_to_png(vec_mark / "siraj-mark-mono-light.svg", pix / "system-logo-white.png", 252, 252)
    render_svg_to_png(vec_badge / "siraj-badge-blue.svg", pix / "bootloader" / "bootlogo_128.png", 128, 128)
    render_svg_to_png(vec_badge / "siraj-badge-blue.svg", pix / "bootloader" / "bootlogo_256.png", 256, 256)
    save_ico(pix / "bootloader" / "bootlogo_256.png", pix / "siraj-logo.ico")

    # 5. Freedesktop / KDE Hicolor Icon Sizes (Fedora fedora-logos + HiDPI)
    hicolor = ROOT / "icons" / "hicolor"
    icon_sizes = [16, 22, 24, 32, 36, 48, 64, 96, 128, 256, 512]
    for s in icon_sizes:
        render_svg_to_png(vec_badge / "siraj-badge-blue.svg", hicolor / f"{s}x{s}" / "apps" / "siraj-logo-icon.png", s, s)
        render_svg_to_png(vec_badge / "siraj-badge-blue.svg", hicolor / f"{s}x{s}" / "places" / "start-here.png", s, s)
        render_svg_to_png(vec_badge / "siraj-badge-dark.svg", hicolor / f"{s}x{s}" / "places" / "start-here-kde.png", s, s)

    (hicolor / "scalable" / "apps").mkdir(parents=True, exist_ok=True)
    (hicolor / "scalable" / "places").mkdir(parents=True, exist_ok=True)
    (hicolor / "symbolic" / "apps").mkdir(parents=True, exist_ok=True)
    (hicolor / "symbolic" / "places").mkdir(parents=True, exist_ok=True)
    shutil.copyfile(vec_badge / "siraj-badge-blue.svg", hicolor / "scalable" / "apps" / "siraj-logo-icon.svg")
    shutil.copyfile(vec_badge / "siraj-badge-blue.svg", hicolor / "scalable" / "places" / "start-here.svg")
    shutil.copyfile(vec_badge / "siraj-badge-dark.svg", hicolor / "scalable" / "places" / "start-here-kde.svg")
    shutil.copyfile(vec_mark / "siraj-mark-symbolic.svg", hicolor / "symbolic" / "apps" / "siraj-logo-symbolic.svg")
    shutil.copyfile(vec_mark / "siraj-mark-symbolic.svg", hicolor / "symbolic" / "places" / "start-here-symbolic.svg")

    # 6. Plymouth Boot Splash
    ply = ROOT / "plymouth"
    render_svg_to_png(vec_lock / "siraj-lockup-mono-light.svg", ply / "watermark.png", 149, 43)
    render_svg_to_png(vec_mark / "siraj-mark-mono-light.svg", ply / "splash-emblem-252.png", 252, 252)

    # 7. Plasma / SDDM LookAndFeel (Blue Moon)
    kde_dir = ROOT / "plasma-sddm"
    kde_dir.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(vec_lock / "siraj-lockup-vertical-darkbg.svg", kde_dir / "splash-logo.svg")
    render_svg_to_png(vec_lock / "siraj-lockup-vertical-darkbg.svg", kde_dir / "splash-logo-512.png", 512, 512)
    render_svg_to_png(vec_lock / "siraj-lockup-darkbg.svg", kde_dir / "sddm-logo.png", 280, 92)

    # 8. Installers: Calamares + Anaconda
    cal = ROOT / "installers" / "calamares"
    render_svg_to_png(vec_badge / "siraj-badge-blue.svg", cal / "logo.png", 128, 128)
    render_svg_to_png(vec_lock / "siraj-lockup-vertical-darkbg.svg", cal / "welcome.png", 420, 320, bg_hex=PALETTE["midnight"])
    render_svg_to_png(vec_lock / "siraj-lockup-bilingual-darkbg.svg", cal / "banner.png", 800, 140, bg_hex=PALETTE["midnight"])

    ana = ROOT / "installers" / "anaconda"
    render_svg_to_png(vec_lock / "siraj-lockup-darkbg.svg", ana / "anaconda_header.png", 119, 36)
    render_svg_to_png(vec_lock / "siraj-lockup-darkbg.svg", ana / "sidebar-logo.png", 150, 69)

    ana_sidebar_svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 406 767" width="406" height="767">
  <defs>
    <linearGradient id="anaBg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#0F1722"/>
      <stop offset="60%" stop-color="#15324D"/>
      <stop offset="100%" stop-color="#1D6FA5"/>
    </linearGradient>
  </defs>
  <rect width="406" height="767" fill="url(#anaBg)"/>
  {emblem_group(arch_d, crescent_d, star_d, "#3FA7D6", "#59CD90", "#FAC05E", 340, 203, 620, opacity=0.14)}
</svg>'''
    write_svg(ana / "sidebar-bg.svg", ana_sidebar_svg)
    render_svg_to_png(ana / "sidebar-bg.svg", ana / "sidebar-bg.png", 406, 767)

    ana_topbar_svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1040 132" width="1040" height="132">
  <defs>
    <linearGradient id="topBg" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#0F1722"/>
      <stop offset="70%" stop-color="#183D5D"/>
      <stop offset="100%" stop-color="#3FA7D6"/>
    </linearGradient>
  </defs>
  <rect width="1040" height="132" fill="url(#topBg)"/>
  <rect y="128" width="1040" height="4" fill="#FAC05E"/>
</svg>'''
    write_svg(ana / "topbar-bg.svg", ana_topbar_svg)
    render_svg_to_png(ana / "topbar-bg.svg", ana / "topbar-bg.png", 1040, 132)

    # 9. Web & Social Assets
    web = ROOT / "web"
    render_svg_to_png(vec_badge / "siraj-badge-blue.svg", web / "favicon-16x16.png", 16, 16)
    render_svg_to_png(vec_badge / "siraj-badge-blue.svg", web / "favicon-32x32.png", 32, 32)
    render_svg_to_png(vec_badge / "siraj-badge-blue.svg", web / "apple-touch-icon.png", 180, 180)
    render_svg_to_png(vec_badge / "siraj-badge-blue.svg", web / "android-chrome-192x192.png", 192, 192)
    render_svg_to_png(vec_badge / "siraj-badge-blue.svg", web / "android-chrome-512x512.png", 512, 512)
    save_ico(web / "android-chrome-512x512.png", web / "favicon.ico", sizes=(16, 32, 48))

    og_svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 630" width="1200" height="630">
  <defs>
    <linearGradient id="ogBg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#0F1722"/>
      <stop offset="100%" stop-color="#173854"/>
    </linearGradient>
  </defs>
  <rect width="1200" height="630" fill="url(#ogBg)"/>
  <rect x="0" y="618" width="240" height="12" fill="#EE6352"/>
  <rect x="240" y="618" width="240" height="12" fill="#59CD90"/>
  <rect x="480" y="618" width="240" height="12" fill="#3FA7D6"/>
  <rect x="720" y="618" width="240" height="12" fill="#FAC05E"/>
  <rect x="960" y="618" width="240" height="12" fill="#F79D84"/>
  {emblem_group(arch_d, crescent_d, star_d, "#FFFFFF", "#3FA7D6", "#FAC05E", 280, 290, 305)}
  <path d="{d_word}" transform="translate(490, 345)" fill="#FFFFFF"/>
  <path d="{d_ar}" transform="translate(860, 338)" fill="#FAC05E"/>
  <path d="{d_vert_sub}" transform="translate(495, 425)" fill="#3FA7D6"/>
</svg>'''
    write_svg(web / "og-social-card.svg", og_svg)
    render_svg_to_png(web / "og-social-card.svg", web / "og-social-card.png", 1200, 630)

    print("Successfully generated all Siraj OS branding assets!")


if __name__ == "__main__":
    main()
