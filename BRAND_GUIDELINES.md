# Siraj OS Brand Guidelines & Visual Asset System

> **Inspired by the Fedora Project Brand Guidelines & `fedora-logos` asset architecture**  
> **Release Identity:** Siraj Linux 1.0 (*Noor*) · Fedora-based KDE Plasma Distribution

---

## 1. Brand Symbolism & Anatomy

The Siraj OS emblem combines four deliberate visual elements inside a unified architectural silhouette:

1. **The Pointed Arch (Mihrab / Gateway):** Represents craftsmanship, cultural heritage, and an open portal into computing.
2. **The Winding Path (`S`):** Curves forward through the arch toward the horizon, forming an organic **"S"** for **Siraj** — signifying clarity of direction and steady progression.
3. **The Crescent Moon:** Echoes *Siraj* (the luminous night/sky beacon) and pairs naturally with the **Blue Moon** Plasma Look-and-Feel.
4. **The Four-Pointed Star (*Noor*):** Positioned at the focal apex beneath the arch, symbolizing guidance, light (*Siraj* / *Noor*), and precision.

### Structural Formats
- **Open Emblem (`vectors/mark/`):** Standalone transparent arch, path, crescent, and star. Normalized to a `256×256` viewBox (`216px` artwork width centered with `20px` breathing margin).
- **Fedora-Style Leaf-Squircle Badge (`vectors/badge/`):** Three rounded corners (`r = 60` on `240×240`) and one anchored bottom-left corner (`r = 18`). Directly inspired by Fedora's signature asymmetric container (`fedora-logo-sprite.svg`), guaranteeing crisp legibility for small UI sizes (`16px–48px`), taskbar launchers, bootloaders, and favicons.
- **Wordmark Lockups (`vectors/lockup/`):** Pairs the emblem with lowercase **`siraj`** (in **Comfortaa Bold**), optional **`OS`** pill badge (**Open Sans Bold**), or bilingual **`سراج`** (**Noto Sans Arabic Bold**). All SVG lockups convert text to pure vector `<path>` outlines so they render identically even in minimal environments (Plymouth, GRUB, installers) without font dependencies.

---

## 2. Color System

Derived directly from [`palette.svg`](palette.svg) (`coolors.co/ee6352-59cd90-3fa7d6-fac05e-f79d84`) and extended with Fedora-inspired dark/light UI neutrals:

| Swatch | Name | Hex | RGB | Approx. CMYK | Role & Usage |
| :--- | :--- | :--- | :--- | :--- | :--- |
| Sky Blue | **Siraj Sky Blue** *(Primary)* | `#3FA7D6` | `63, 167, 214` | `71, 22, 0, 16` | Primary brand mark, default badge fill, `OS` badge, Kickoff icon, crescent accent |
| Deep Blue | **Cerulean Depth** | `#1D6FA5` | `29, 111, 165` | `82, 33, 0, 35` | Gradient end-stop, hover states, installer banners |
| Amber | **Luminous Amber** *(Noor)* | `#FAC05E` | `250, 192, 94` | `0, 23, 62, 2` | 4-pointed star (*Noor*), Arabic wordmark on dark surfaces, highlight rules |
| Emerald | **Emerald Mint** | `#59CD90` | `89, 205, 144` | `57, 0, 30, 20` | Success states, Server/Dev edition accents, nature & community collateral |
| Coral | **Flame Coral** | `#EE6352` | `238, 99, 82` | `0, 58, 66, 7` | Urgent alerts, warm theme edition, high-energy highlights |
| Peach | **Dawn Peach** | `#F79D84` | `247, 157, 132` | `0, 36, 47, 3` | Soft secondary illustrations, warm gradient highlights |
| Midnight | **Deep Midnight** | `#0F1722` | `15, 23, 34` | `56, 32, 0, 87` | Dark UI backgrounds, Blue Moon SDDM/Splash, Calamares, social cards |
| Slate Ink | **Slate Ink** | `#18222F` | `24, 34, 47` | `49, 28, 0, 82` | Primary light-background arch & Latin wordmark ink |
| Charcoal | **Mono Charcoal** | `#1A1A1A` | `26, 26, 26` | `0, 0, 0, 90` | Single-color print & light-background monochrome marks |
| White | **Pure / Off White** | `#FFFFFF` / `#FAFAFA` | `255, 255, 255` | `0, 0, 0, 0` | Reversed marks on dark backgrounds, Plymouth `watermark.png`, inner badge artwork |

### Color & Contrast Rules (Fedora-Aligned)
1. **Light Backgrounds (`#FFFFFF`, `#F6F8FA`):** Use `siraj-lockup-color.svg` (Slate Ink arch/text + Sky Blue crescent + Amber star) or `siraj-mark-blue.svg` (`#3FA7D6`).
2. **Dark Backgrounds (`#0F1722`, `#000000`, `Darkly` Plasma):** Use `siraj-lockup-darkbg.svg`, `siraj-badge-dark.svg`, or pure white `siraj-lockup-mono-light.svg`.
3. **Never place `#3FA7D6` open marks on `#59CD90` or `#0F1722` busy photos** without switching to a high-contrast monochrome (`#FFFFFF` or `#1A1A1A`) or the `siraj-badge-*` container.
4. **Print Collateral:** Convert RGB values to CMYK profiles before printing stickers, banners, or merchandise to prevent sky-blue shifting toward purple.

---

## 3. Clear Space & Minimum Sizes

### Clear Space (`1u` Rule)
- Define **`1u`** as the stroke width of the arch pillar (~`1/6` of the emblem width).
- Maintain a minimum protected buffer of **`1u`** around all four sides of the emblem or full lockup.
- No text, UI borders, window chrome, or competing graphics may enter this zone.

### Minimum Sizes
| Variant | Digital Minimum | Print Minimum | Notes |
| :--- | :--- | :--- | :--- |
| **Leaf-Squircle Badge** (`siraj-badge-*`) | `16×16 px` (OS UI) / `24×24 px` (Web) | `10 mm` | Required below `32 px` so thin arch tips remain legible |
| **Open Emblem** (`siraj-mark-*`) | `32×32 px` | `12 mm` | Avoid below `32 px` due to star & horizon taper detail |
| **Horizontal Lockup** (`siraj-lockup-*`) | `120 px` wide | `25 mm` wide | Below `120 px`, drop wordmark and use Badge only |
| **Plymouth / GDM Watermark** | `149×43 px` | — | Exact Fedora `spinner/watermark.png` & `gdm-logo` spec |

---

## 4. Logo Styles & Variants (`vectors/`)

| Folder | Style | Variants Included | Best Used For |
| :--- | :--- | :--- | :--- |
| `vectors/mark/` | **Open Emblem** (`256×256`) | `color`, `blue`, `mono-dark`, `mono-light`, `symbolic`, `watermark-light` (50%), `watermark-dark` (50%), `palette-warm`, `palette-emerald` | Large hero graphics, wallpapers, Plasma `About`, KDE Breeze symbolic tray/panel icons (`ColorScheme-Text`) |
| `vectors/badge/` | **Leaf-Squircle Tile** (`256×256`) | `blue`, `dark`, `gradient`, `emerald`, `coral`, `amber`, `mono-light` | App icons, Kickoff `start-here`, `start-here-kde`, GRUB/EFI boot icons, favicons, Calamares icon |
| `vectors/lockup/` | **Wordmark Lockups** | `color`, `darkbg`, `mono-dark`, `mono-light`, `lightbackground` (`280×80` @ 50%), `darkbackground` (`280×80`), `os-color`, `os-darkbg`, `bilingual-color`, `bilingual-darkbg`, `vertical-color`, `vertical-darkbg` | Release banners, SDDM login, Plymouth watermark, installer headers, website navbar, documentation |

---

## 5. Do's and Don'ts (Brand Integrity Rules)

- **Do** use vector `.svg` files wherever supported (Plasma, web, print, HiDPI).
- **Do** switch to `siraj-badge-*` for sizes under `32×32 px`.
- **Do** use `siraj-mark-symbolic.svg` (`currentColor` / `.ColorScheme-Text`) when integrating into monochrome KDE Plasma panels or GTK symbolic icon slots.
- **Don't** stretch, squish, rotate, or skew the arch or wordmark.
- **Don't** add heavy drop shadows, neon outer glows, bevels, or thick outlines to the emblem.
- **Don't** recolor individual paths with unapproved colors outside `palette.svg` and the neutral Ink/White set.
- **Don't** substitute another font for the `siraj` wordmark (always use the pre-outlined lockup SVGs or Comfortaa Bold).

---

## 6. Typography System

All primary typefaces are open-source and configured system-wide in [`75-siraj-fonts.conf`](../siraj-kiwi/root/etc/fonts/conf.d/75-siraj-fonts.conf):

| Role | Font Family | Package / Source | Usage |
| :--- | :--- | :--- | :--- |
| **Logotype / Display** | **Comfortaa** | `aajohan-comfortaa-fonts` | `siraj` wordmark, release headers, marketing titles *(Fedora-inspired rounded geometric headlines)* |
| **Arabic Default (Everywhere)** | **IBM Plex Sans Arabic** | `ibm-plex-sans-arabic-fonts` | System-wide default Arabic UI, web, and document font (`sans-serif:lang=ar` + Arabic monospace fallback) |
| **Latin UI & Body (Twin)** | **IBM Plex Sans** | `ibm-plex-sans-fonts` | System-wide default English/Latin UI & Plasma font — engineered as the exact geometric twin of IBM Plex Sans Arabic |
| **Serif (Latin + Arabic)** | **IBM Plex Serif** + **Amiri** | `ibm-plex-serif-fonts`, `amiri-fonts` | Editorial, Quranic/traditional Arabic (`amiri-quran-fonts`), and serif documents |
| **Monospace / Terminal / IDE** | **JetBrainsMono Nerd Font** | `jetbrains-mono-fonts` + Nerd Fonts | Default `monospace` everywhere: Konsole, KDE `fixed`, and VSCodium (`JetBrainsMono Nerd Font`) |
| **Additional Arabic Coverage** | **Noto Sans/Naskh Arabic, Vazirmatn, KACST, PakType** | Fedora repos | Full fallback coverage for websites, PDFs, Office documents, and classical scripts |

---

## 7. Desktop Theme & Default Application Stack

Stored in [`themes/Zumurrud/`](themes/Zumurrud/) and deployed via `siraj-kiwi/root/`:

- **Plasma Look-and-Feel:** **Zumurrud** (`org.kde.plasma.desktop-layout.js` + `siraj-wallpaper-greenmoon.png`)
- **Application Style & Window Decoration:** **Darkly** (`deltacopy/darkly` COPR — `widgetStyle=Darkly`, `org.kde.darkly`, `plasmarc: darkly`)
- **Icon Theme:** **Papirus** (`papirus-icon-theme`, `papirus-icon-theme-dark`, `papirus-icon-theme-light`), default `Papirus-Dark` with **Green** folders (`papirus-folders -C green`) across all three variants
- **Default Browser:** **Waterfox** (`waterfox.desktop` via `deltacopy/waterfox`)
- **Default Code Editor:** **VSCodium** (`codium`) preconfigured with **Green Night Theme** (`enBonnet.green-night-theme`), **Flow Icons** (`thang-nm.flow-icons`), and **Fluent Icons** (`miguelsolorio.fluent-icons`)
- **Default Office Suite:** **LibreOffice** (`writer`, `calc`, `impress`, `draw`, `math`, `kf6`, English + Arabic language packs)

---

## 8. Complete Distro Size & Integration Map

Every asset below is pre-generated by `scripts/generate-branding.py` in Fedora-compatible dimensions:

### A. System Icons (`icons/hicolor/`)
- **Sizes:** `16×16`, `22×22`, `24×24`, `32×32`, `36×36`, `48×48`, `64×64`, `96×96`, `128×128`, `256×256`, `512×512` + `scalable/` + `symbolic/`
- **Files per size:**
  - `apps/siraj-logo-icon.png` (and `.svg` in `scalable/apps/`) — Primary system emblem (`siraj-badge-blue`)
  - `places/start-here.png` (and `.svg`) — Generic Kickoff / menu launcher
  - `places/start-here-kde.png` (and `.svg`) — Matches `LOGO=start-here-kde` in `/etc/os-release` (`siraj-kiwi/config.sh`), using `siraj-badge-dark` for seamless integration with `Darkly` / `Blue Moon`!
  - `symbolic/apps/siraj-logo-symbolic.svg` & `symbolic/places/start-here-symbolic.svg`

### B. System Pixmaps & Bootloader (`pixmaps/`) — Matches `fedora-logos`
- `siraj-logo.png` — `521×164 px` (About / full banner, matches `fedora-logo.png`)
- `siraj_logo_med.png` — `279×80 px` (medium light-bg lockup, matches `fedora_logo_med.png`)
- `siraj_whitelogo_med.png` — `279×80 px` (medium dark-bg white lockup, matches `fedora_whitelogo_med.png`)
- `siraj-logo-small.png` — `150×47 px` (compact lockup, matches `fedora-logo-small.png`)
- `siraj-gdm-logo.png` — `149×43 px` (display manager wordmark, matches `fedora-gdm-logo.png`)
- `siraj-logo-sprite.png` — `252×252 px` (square color badge, matches `fedora-logo-sprite.png`)
- `system-logo-white.png` — `252×252 px` (white emblem, matches `system-logo-white.png`)
- `siraj-logo.ico` — Multi-resolution (`16, 32, 48, 256`) ICO (matches `fedora-logo.ico`)
- `bootloader/bootlogo_128.png` (`128×128 px`) & `bootloader/bootlogo_256.png` (`256×256 px`)

### C. Plymouth Boot Splash (`plymouth/`)
- `watermark.png` — `149×43 px` white horizontal lockup for `/usr/share/plymouth/themes/spinner/watermark.png`
- `splash-emblem-252.png` — `252×252 px` white emblem for custom Plymouth themes

### D. KDE Plasma `Blue Moon` & SDDM (`plasma-sddm/`)
- `splash-logo.svg` & `splash-logo-512.png` (`512×512 px`) — Stacked dark-bg lockup (`Siraj Linux • Noor`) for `Splash.qml`
- `sddm-logo.png` (`280×92 px`) — Dark-bg horizontal lockup for SDDM login greeter

### E. Installers (`installers/`)
- **Calamares (`distro-calamares`):**
  - `logo.png` (`128×128 px`)
  - `welcome.png` (`420×320 px` Midnight vertical welcome graphic)
  - `banner.png` (`800×140 px` Midnight bilingual header banner)
- **Anaconda (`siraj-kiwi` `anaconda-live`):**
  - `anaconda_header.png` (`119×36 px`)
  - `sidebar-logo.png` (`150×69 px`)
  - `sidebar-bg.png` (`406×767 px` Midnight-to-Blue gradient with subtle emblem watermark)
  - `topbar-bg.png` (`1040×132 px` Midnight-to-Blue gradient with `#FAC05E` gold bottom rule)

### F. Web & Social (`web/`)
- `favicon.ico` (`16, 32, 48`), `favicon-16x16.png` (also `/etc/favicon.png`), `favicon-32x32.png`
- `apple-touch-icon.png` (`180×180 px`), `android-chrome-192x192.png`, `android-chrome-512x512.png`
- `og-social-card.png` (`1200×630 px` OpenGraph social card with Coolors spectrum footer)

---

## 9. Regenerating Assets

Run [`scripts/generate-branding.py`](scripts/generate-branding.py) whenever you adjust `logo.svg` or palette colors:

```bash
python3 scripts/generate-branding.py
```
