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
from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import (
    QColor,
    QFont,
    QFontDatabase,
    QGuiApplication,
    QImage,
    QLinearGradient,
    QPainter,
    QPainterPath,
    QPen,
    QRadialGradient,
    QTextOption,
)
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


def register_siraj_fonts() -> tuple[str, str]:
    """Load IBM Plex Sans Arabic and IBM Plex Sans if available locally."""
    font_roots = [
        Path("/usr/share/fonts"),
        ROOT.parent / "Siraj-ISO-Output-build" / "build" / "image-root" / "usr" / "share" / "fonts",
    ]
    for froot in font_roots:
        for sub in ("ibm-plex-sans-arabic-fonts", "ibm-plex-sans-fonts"):
            fdir = froot / sub
            if fdir.is_dir():
                for fp in sorted(fdir.glob("*.otf")) + sorted(fdir.glob("*.ttf")):
                    QFontDatabase.addApplicationFont(str(fp))

    families = set(QFontDatabase.families())
    ar_family = next(
        (name for name in ("IBM Plex Sans Arabic", "Cairo", "Noto Sans Arabic") if name in families),
        "IBM Plex Sans Arabic",
    )
    en_family = next(
        (name for name in ("IBM Plex Sans", "Open Sans", "Noto Sans") if name in families),
        "IBM Plex Sans",
    )
    return ar_family, en_family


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


def _draw_islamic_star(painter: QPainter, cx: float, cy: float, radius: float, color: QColor):
    """Draw a subtle 8-point Islamic geometric star ornament."""
    painter.save()
    painter.translate(cx, cy)
    pen = QPen(color)
    pen.setWidthF(2.2)
    painter.setPen(pen)
    painter.setBrush(Qt.BrushStyle.NoBrush)
    for angle in (0.0, 45.0):
        painter.save()
        painter.rotate(angle)
        half = radius * 0.72
        painter.drawRoundedRect(QRectF(-half, -half, half * 2, half * 2), 6.0, 6.0)
        painter.restore()
    painter.drawEllipse(QPointF(0, 0), radius * 0.38, radius * 0.38)
    painter.restore()


def _draw_cover_backdrop(painter: QPainter, w: int, h: int, bg_end: str, accent: str, glow_cx: float, glow_cy: float):
    """Render shared midnight gradient, soft radial glow, Islamic star lattice, and palette bar."""
    grad = QLinearGradient(0, 0, w, h)
    grad.setColorAt(0.0, QColor("#0F1722"))
    grad.setColorAt(0.55, QColor(bg_end))
    grad.setColorAt(1.0, QColor("#13283E"))
    painter.fillRect(0, 0, w, h, grad)

    glow = QRadialGradient(glow_cx, glow_cy, max(w, h) * 0.48)
    c_glow = QColor(accent)
    c_glow.setAlpha(46)
    glow.setColorAt(0.0, c_glow)
    c_clear = QColor(accent)
    c_clear.setAlpha(0)
    glow.setColorAt(1.0, c_clear)
    painter.fillRect(0, 0, w, h, glow)

    star_color = QColor("#FFFFFF")
    star_color.setAlpha(14)
    for sx, sy, sr in ((w * 0.12, h * 0.18, 95), (w * 0.88, h * 0.82, 120), (w * 0.52, h * 0.14, 70)):
        _draw_islamic_star(painter, sx, sy, sr, star_color)

    palette_bar = ("#EE6352", "#59CD90", "#3FA7D6", "#FAC05E", "#F79D84")
    seg_w = w / len(palette_bar)
    for idx, hex_c in enumerate(palette_bar):
        painter.fillRect(QRectF(idx * seg_w, h - 8, seg_w + 1, 8), QColor(hex_c))


def _draw_arabic_text(
    painter: QPainter,
    rect: QRectF,
    text: str,
    family: str,
    px: int,
    weight: QFont.Weight,
    color: str,
    align: Qt.AlignmentFlag,
    wrap: bool = True,
):
    font = QFont(family)
    font.setPixelSize(px)
    font.setWeight(weight)
    painter.setFont(font)
    painter.setPen(QColor(color))
    opt = QTextOption(align)
    opt.setTextDirection(Qt.LayoutDirection.RightToLeft)
    if wrap:
        opt.setWrapMode(QTextOption.WrapMode.WordWrap)
    painter.drawText(rect, text, opt)


def _draw_pill(painter: QPainter, x: float, y: float, text: str, family: str, bg_hex: str, fg_hex: str, border_hex: str, align_right: bool = True, center_x: bool = False) -> float:
    font = QFont(family)
    font.setPixelSize(24)
    font.setWeight(QFont.Weight.DemiBold)
    painter.setFont(font)
    fm = painter.fontMetrics()
    tw = fm.horizontalAdvance(text)
    pw = tw + 48
    ph = 48
    if center_x:
        px = x - pw / 2.0
    else:
        px = (x - pw) if align_right else x

    painter.save()
    bg = QColor(bg_hex)
    bg.setAlpha(36)
    painter.setBrush(bg)
    pen = QPen(QColor(border_hex))
    pen.setWidthF(2.0)
    painter.setPen(pen)
    painter.drawRoundedRect(QRectF(px, y, pw, ph), 24, 24)
    painter.setPen(QColor(fg_hex))
    opt = QTextOption(Qt.AlignmentFlag.AlignCenter)
    opt.setTextDirection(Qt.LayoutDirection.RightToLeft)
    painter.drawText(QRectF(px, y - 1, pw, ph), text, opt)
    painter.restore()
    return pw


def _render_emblem_pixmap(painter: QPainter, arch_d: str, crescent_d: str, star_d: str, target_rect: QRectF):
    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 256 256">'
        f'{emblem_group(arch_d, crescent_d, star_d, "#FFFFFF", "#3FA7D6", "#FAC05E", 206.0, 128.0, 128.0)}'
        f'</svg>'
    )
    renderer = QSvgRenderer(svg.encode("utf-8"))
    renderer.render(painter, target_rect)


def _save_supersampled(img: QImage, out_path: Path, out_w: int, out_h: int):
    out_path.parent.mkdir(parents=True, exist_ok=True)
    final = img.scaled(out_w, out_h, Qt.AspectRatioMode.IgnoreAspectRatio, Qt.TransformationMode.SmoothTransformation)
    final.save(str(out_path), "PNG")


def _new_canvas(w: int, h: int) -> tuple[QImage, QPainter]:
    img = QImage(w, h, QImage.Format.Format_ARGB32)
    img.fill(0)
    painter = QPainter(img)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
    painter.setRenderHint(QPainter.RenderHint.TextAntialiasing, True)
    painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform, True)
    return img, painter


def _draw_slide_cover(
    out_path: Path,
    arch_d: str,
    crescent_d: str,
    star_d: str,
    ar_family: str,
    en_family: str,
    bg_end: str,
    accent: str,
    badge: str,
    title: str,
    subtitle: str,
    pills: list[str],
    card_title: str,
    card_items: list[tuple[str, str, str]],
):
    w, h = 1600, 680  # 2x supersampled for 800x340
    img, p = _new_canvas(w, h)
    _draw_cover_backdrop(p, w, h, bg_end, accent, w * 0.25, h * 0.5)

    # Left visual showcase card
    card = QRectF(72, 76, 520, 512)
    p.save()
    p.setBrush(QColor("#142233"))
    pen = QPen(QColor(accent))
    pen.setWidthF(2.5)
    p.setPen(pen)
    p.drawRoundedRect(card, 28, 28)

    # Window titlebar dots (Darkly traffic lights)
    for idx, dot_c in enumerate(("#EE6352", "#FAC05E", "#59CD90")):
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(QColor(dot_c))
        p.drawEllipse(QPointF(112 + idx * 28, 114), 8.5, 8.5)

    _draw_arabic_text(p, QRectF(190, 92, 368, 44), card_title, ar_family, 24, QFont.Weight.DemiBold, "#94A3B8", Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter, wrap=False)
    p.fillRect(QRectF(96, 146, 472, 2), QColor("#24364B"))

    _render_emblem_pixmap(p, arch_d, crescent_d, star_d, QRectF(252, 166, 160, 160))

    y_row = 344
    for label, sub, dot_hex in card_items:
        row_rect = QRectF(104, y_row, 456, 66)
        p.setBrush(QColor("#1A2D42"))
        p.setPen(QPen(QColor("#29425E"), 1.5))
        p.drawRoundedRect(row_rect, 14, 14)
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(QColor(dot_hex))
        p.drawEllipse(QPointF(532, y_row + 33), 7, 7)
        _draw_arabic_text(p, QRectF(122, y_row + 6, 386, 30), label, ar_family, 22, QFont.Weight.Bold, "#F8FAFC", Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter, wrap=False)
        _draw_arabic_text(p, QRectF(122, y_row + 34, 386, 26), sub, ar_family, 17, QFont.Weight.Normal, "#94A3B8", Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter, wrap=False)
        y_row += 78
    p.restore()

    # Right RTL Arabic hero content
    right_x = 1528.0
    _draw_arabic_text(p, QRectF(636, 100, 380, 40), "SIRAJ OS 1.0 • NOOR", en_family, 19, QFont.Weight.DemiBold, accent, Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter, wrap=False)
    _draw_pill(p, right_x, 96, badge, ar_family, accent, accent, accent, align_right=True)
    _draw_arabic_text(p, QRectF(636, 174, 892, 148), title, ar_family, 58, QFont.Weight.Bold, "#FFFFFF", Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignTop)
    _draw_arabic_text(p, QRectF(636, 332, 892, 144), subtitle, ar_family, 30, QFont.Weight.Medium, "#CBD5E1", Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignTop)

    cursor_x = right_x
    for pill_label in pills:
        pw = _draw_pill(p, cursor_x, 514, pill_label, ar_family, "#FFFFFF", "#E2E8F0", "#334E6B", align_right=True)
        cursor_x -= pw + 18

    p.end()
    _save_supersampled(img, out_path, 800, 340)


def generate_calamares_covers(cal_dir: Path, mark_svg: Path, bilingual_svg: Path, arch_d: str, crescent_d: str, star_d: str, ar_family: str, en_family: str):
    # 1. Welcome Cover (640x320)
    w, h = 1280, 640
    img, p = _new_canvas(w, h)
    _draw_cover_backdrop(p, w, h, "#162A3E", "#59CD90", w * 0.5, h * 0.36)
    _render_emblem_pixmap(p, arch_d, crescent_d, star_d, QRectF(w / 2 - 118, 44, 236, 236))

    # Arabic + English brand title
    _draw_arabic_text(p, QRectF(120, 290, 1040, 110), "سراج   |   Siraj OS", ar_family, 72, QFont.Weight.Bold, "#FAC05E", Qt.AlignmentFlag.AlignCenter, wrap=False)
    _draw_arabic_text(p, QRectF(120, 412, 1040, 66), "النسخة الأولى ١.٠ (نور)  •  توزيعة لينكس عربية بواجهة كيدي بلازما", ar_family, 30, QFont.Weight.Medium, "#E2E8F0", Qt.AlignmentFlag.AlignCenter, wrap=False)
    _draw_pill(p, w / 2.0, 502, "خط IBM Plex Arabic  •  ثيم زمرّد  •  نواة CachyOS", ar_family, "#59CD90", "#59CD90", "#59CD90", center_x=True)
    p.end()
    _save_supersampled(img, cal_dir / "welcome.png", 640, 320)

    # 2. Banner Cover (800x160)
    bw, bh = 1600, 320
    bimg, bp = _new_canvas(bw, bh)
    _draw_cover_backdrop(bp, bw, bh, "#162A3E", "#3FA7D6", bw * 0.2, bh * 0.5)
    lock_renderer = QSvgRenderer(str(bilingual_svg))
    lock_renderer.render(bp, QRectF(84, 34, 670, 224))
    _draw_arabic_text(bp, QRectF(790, 66, 730, 92), "أهلاً بك في مُثبّت نظام سراج", ar_family, 44, QFont.Weight.Bold, "#FFFFFF", Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter, wrap=False)
    _draw_arabic_text(bp, QRectF(790, 166, 730, 74), "النسخة الأولى ١.٠ (نور)  •  أداء فائق وهوية عربية متكاملة", ar_family, 28, QFont.Weight.Medium, "#59CD90", Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter, wrap=False)
    bp.end()
    _save_supersampled(bimg, cal_dir / "banner.png", 800, 160)

    # 3. Four Calamares Slideshow Covers (800x340 each)
    slides = [
        {
            "file": "slide1.png",
            "bg_end": "#162C42",
            "accent": "#FAC05E",
            "badge": "النسخة الأولى  •  سراج ١.٠ (نور)",
            "title": "أهلاً بك في نظام سراج",
            "subtitle": "النسخة الأولى ١.٠ (نور) — توزيعة لينكس عربية تجمع بين أناقة كيدي بلازما ٦ وسرعة نواة CachyOS لتجربة سلسة من اللحظة الأولى.",
            "pills": ["واجهة زمرّد", "نواة CachyOS", "دعم عربي أصيل"],
            "card_title": "الإصدار الأول — نور",
            "card_items": [
                ("النسخة الأولى ١.٠ (نور)", "بناء مستقر على أساس فيدورا الحديث", "#3FA7D6"),
                ("نواة CachyOS المُحسّنة", "استجابة أسرع للواجهة والألعاب", "#59CD90"),
                ("لغة عربية من البداية", "تخطيط RTL وخطوط مضبوطة تلقائياً", "#FAC05E"),
            ],
        },
        {
            "file": "slide2.png",
            "bg_end": "#112D27",
            "accent": "#59CD90",
            "badge": "ثيم زمرّد  •  Zumurrud",
            "title": "تصميم عصري وخط عربي متقن",
            "subtitle": "خط IBM Plex Sans Arabic للواجهات و Amiri للمحتوى العربي و JetBrainsMono للطرفية مع نمط Darkly وأيقونات Papirus الخضراء.",
            "pills": ["IBM Plex Arabic", "Darkly UI", "Papirus Emerald"],
            "card_title": "التجربة البصرية",
            "card_items": [
                ("IBM Plex Sans Arabic", "الخط الافتراضي للواجهة والمتصفح", "#59CD90"),
                ("خطوط Amiri و JetBrainsMono", "للمستندات والأكواد البرمجية", "#FAC05E"),
                ("زوايا دائرية وألوان زمرّد", "تناسق كامل في Plasma و Qt و GTK", "#3FA7D6"),
            ],
        },
        {
            "file": "slide3.png",
            "bg_end": "#132940",
            "accent": "#3FA7D6",
            "badge": "جاهز للعمل والعبادة",
            "title": "تطبيقات يومية وإضافات إسلامية",
            "subtitle": "ودجت مواقيت الصلاة والقرآن الكريم أوفلاين، متصفح Waterfox مع إضافات الحماية، وحزمة LibreOffice بدعم العربية الكامل.",
            "pills": ["مواقيت الصلاة", "متصفح Waterfox", "LibreOffice"],
            "card_title": "التطبيقات الأساسية",
            "card_items": [
                ("ساعة الصلاة والقرآن الكريم", "ودجت مدمج يعمل بدون إنترنت", "#FAC05E"),
                ("Waterfox + إضافات الحماية", "uBlock Origin و HaramBlur و Quran Tab", "#3FA7D6"),
                ("التواصل والمكتب", "LibreOffice عربي و Telegram و ZapZap", "#59CD90"),
            ],
        },
        {
            "file": "slide4.png",
            "bg_end": "#231E30",
            "accent": "#EE6352",
            "badge": "تطوير  •  ألعاب  •  تحديثات",
            "title": "بيئة برمجة وأداء بلا حدود",
            "subtitle": "محرر VSCodium مضبوط مسبقاً، طرفية Kwi، دعم تشغيل برامج ويندوز عبر Wine و Bottles، وتحديثات تلقائية عبر Discover.",
            "pills": ["VSCodium", "Wine & Bottles", "تحديثات COPR"],
            "card_title": "أدوات القوة",
            "card_items": [
                ("VSCodium + Green Night", "خط برمجي جاهز وثيم زمرّد داكن", "#59CD90"),
                ("Wine و Bottles", "تشغيل تطبيقات وألعاب ويندوز بسهولة", "#EE6352"),
                ("تحديثات سراج المستمرة", "تصلك مباشرة عبر Discover و DNF5", "#3FA7D6"),
            ],
        },
    ]
    for s in slides:
        _draw_slide_cover(
            cal_dir / s["file"],
            arch_d, crescent_d, star_d, ar_family, en_family,
            s["bg_end"], s["accent"], s["badge"], s["title"], s["subtitle"],
            s["pills"], s["card_title"], s["card_items"],
        )


def main():
    ensure_app()
    ar_family, en_family = register_siraj_fonts()
    arch_d, crescent_d, star_d = load_source_paths()

    d_word, rect_w = text_to_path("siraj", "Comfortaa", 142, QFont.Weight.Bold, letter_spacing=-2.0)
    _, rect_xbody = text_to_path("sira", "Comfortaa", 142, QFont.Weight.Bold, letter_spacing=-2.0)
    d_os, rect_os = text_to_path("OS", en_family, 46, QFont.Weight.Bold, letter_spacing=3.0)
    d_ar, rect_ar = text_to_path("سراج", ar_family, 118, QFont.Weight.Bold)
    d_vert_word, rect_vw = text_to_path("siraj", "Comfortaa", 78, QFont.Weight.Bold, letter_spacing=-1.0)
    d_vert_sub, rect_vsub = text_to_path("LINUX  •  NOOR", en_family, 19, QFont.Weight.DemiBold, letter_spacing=3.5)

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

    # 8. Installers: Calamares (Arabic-first covers + IBM Plex Sans Arabic) + Anaconda
    cal = ROOT / "installers" / "calamares"
    render_svg_to_png(vec_badge / "siraj-badge-blue.svg", cal / "logo.png", 128, 128)
    generate_calamares_covers(cal, vec_mark / "siraj-mark-color.svg", vec_lock / "siraj-lockup-bilingual-darkbg.svg", arch_d, crescent_d, star_d, ar_family, en_family)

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
