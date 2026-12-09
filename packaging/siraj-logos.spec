Name:           siraj-logos
Version:        1.0
Release:        1%{?dist}
Summary:        Siraj Linux icons, logos, and system branding assets
License:        GPL-3.0-or-later
BuildArch:      noarch

Provides:       system-logos = %{version}-%{release}
Provides:       fedora-logos = %{version}-%{release}
Conflicts:      fedora-logos
Conflicts:      generic-logos

%description
System-wide logos, freedesktop/KDE hicolor icons, Plymouth watermark,
bootloader icons, and installer branding assets for Siraj Linux (Noor),
replacing fedora-logos while maintaining full Fedora FHS path compatibility.

%install
# 1. Master vectors (/usr/share/siraj-logos)
install -d %{buildroot}%{_datadir}/siraj-logos
install -p -m 0644 vectors/lockup/siraj-lockup-color.svg %{buildroot}%{_datadir}/siraj-logos/siraj_logo.svg
install -p -m 0644 vectors/lockup/siraj-lockup-darkbg.svg %{buildroot}%{_datadir}/siraj-logos/siraj_logo_darkbackground.svg
install -p -m 0644 vectors/lockup/siraj-lockup-lightbackground.svg %{buildroot}%{_datadir}/siraj-logos/siraj_lightbackground.svg
install -p -m 0644 vectors/lockup/siraj-lockup-darkbackground.svg %{buildroot}%{_datadir}/siraj-logos/siraj_darkbackground.svg

# 2. Pixmaps & Bootloader (/usr/share/pixmaps)
install -d %{buildroot}%{_datadir}/pixmaps/bootloader
install -p -m 0644 pixmaps/siraj-logo.png %{buildroot}%{_datadir}/pixmaps/siraj-logo.png
install -p -m 0644 pixmaps/siraj_logo_med.png %{buildroot}%{_datadir}/pixmaps/siraj_logo_med.png
install -p -m 0644 pixmaps/siraj_whitelogo_med.png %{buildroot}%{_datadir}/pixmaps/siraj_whitelogo_med.png
install -p -m 0644 pixmaps/siraj-logo-small.png %{buildroot}%{_datadir}/pixmaps/siraj-logo-small.png
install -p -m 0644 pixmaps/siraj-gdm-logo.png %{buildroot}%{_datadir}/pixmaps/siraj-gdm-logo.png
install -p -m 0644 pixmaps/siraj-logo-sprite.png %{buildroot}%{_datadir}/pixmaps/siraj-logo-sprite.png
install -p -m 0644 pixmaps/system-logo-white.png %{buildroot}%{_datadir}/pixmaps/system-logo-white.png
install -p -m 0644 pixmaps/siraj-logo.ico %{buildroot}%{_datadir}/pixmaps/siraj-logo.ico
install -p -m 0644 vectors/badge/siraj-badge-blue.svg %{buildroot}%{_datadir}/pixmaps/siraj-logo-sprite.svg
install -p -m 0644 vectors/lockup/siraj-lockup-mono-light.svg %{buildroot}%{_datadir}/pixmaps/siraj_whitelogo.svg
install -p -m 0644 pixmaps/bootloader/bootlogo_128.png %{buildroot}%{_datadir}/pixmaps/bootloader/bootlogo_128.png
install -p -m 0644 pixmaps/bootloader/bootlogo_256.png %{buildroot}%{_datadir}/pixmaps/bootloader/bootlogo_256.png

# Compatibility symlinks for Fedora-expecting tools
ln -sf siraj-logo.png %{buildroot}%{_datadir}/pixmaps/fedora-logo.png
ln -sf siraj_logo_med.png %{buildroot}%{_datadir}/pixmaps/fedora_logo_med.png
ln -sf siraj_whitelogo_med.png %{buildroot}%{_datadir}/pixmaps/fedora_whitelogo_med.png
ln -sf siraj-logo-small.png %{buildroot}%{_datadir}/pixmaps/fedora-logo-small.png
ln -sf siraj-gdm-logo.png %{buildroot}%{_datadir}/pixmaps/fedora-gdm-logo.png
ln -sf siraj-logo-sprite.png %{buildroot}%{_datadir}/pixmaps/fedora-logo-sprite.png
ln -sf siraj-logo-sprite.svg %{buildroot}%{_datadir}/pixmaps/fedora-logo-sprite.svg
ln -sf siraj_whitelogo.svg %{buildroot}%{_datadir}/pixmaps/fedora_whitelogo.svg
ln -sf siraj-logo.ico %{buildroot}%{_datadir}/pixmaps/fedora-logo.ico

# 3. Hicolor Icons & /etc/favicon.png
for sz in 16x16 22x22 24x24 32x32 36x36 48x48 64x64 96x96 128x128 256x256 512x512; do
  install -d %{buildroot}%{_datadir}/icons/hicolor/${sz}/apps
  install -d %{buildroot}%{_datadir}/icons/hicolor/${sz}/places
  install -p -m 0644 icons/hicolor/${sz}/apps/siraj-logo-icon.png %{buildroot}%{_datadir}/icons/hicolor/${sz}/apps/siraj-logo-icon.png
  ln -sf siraj-logo-icon.png %{buildroot}%{_datadir}/icons/hicolor/${sz}/apps/fedora-logo-icon.png
  install -p -m 0644 icons/hicolor/${sz}/places/start-here.png %{buildroot}%{_datadir}/icons/hicolor/${sz}/places/start-here.png
  install -p -m 0644 icons/hicolor/${sz}/places/start-here-kde.png %{buildroot}%{_datadir}/icons/hicolor/${sz}/places/start-here-kde.png
done

install -d %{buildroot}%{_datadir}/icons/hicolor/scalable/apps
install -d %{buildroot}%{_datadir}/icons/hicolor/scalable/places
install -d %{buildroot}%{_datadir}/icons/hicolor/symbolic/apps
install -d %{buildroot}%{_datadir}/icons/hicolor/symbolic/places
install -p -m 0644 icons/hicolor/scalable/apps/siraj-logo-icon.svg %{buildroot}%{_datadir}/icons/hicolor/scalable/apps/siraj-logo-icon.svg
install -p -m 0644 icons/hicolor/scalable/places/start-here.svg %{buildroot}%{_datadir}/icons/hicolor/scalable/places/start-here.svg
install -p -m 0644 icons/hicolor/scalable/places/start-here-kde.svg %{buildroot}%{_datadir}/icons/hicolor/scalable/places/start-here-kde.svg
install -p -m 0644 icons/hicolor/symbolic/apps/siraj-logo-symbolic.svg %{buildroot}%{_datadir}/icons/hicolor/symbolic/apps/siraj-logo-symbolic.svg
install -p -m 0644 icons/hicolor/symbolic/places/start-here-symbolic.svg %{buildroot}%{_datadir}/icons/hicolor/symbolic/places/start-here-symbolic.svg

install -d %{buildroot}%{_sysconfdir}
ln -sf ..%{_datadir}/icons/hicolor/16x16/apps/siraj-logo-icon.png %{buildroot}%{_sysconfdir}/favicon.png

# 4. Plymouth Spinner Watermark
install -d %{buildroot}%{_datadir}/plymouth/themes/spinner
install -p -m 0644 plymouth/watermark.png %{buildroot}%{_datadir}/plymouth/themes/spinner/watermark.png

# 5. Anaconda Installer Branding
install -d %{buildroot}%{_datadir}/anaconda/pixmaps
install -p -m 0644 installers/anaconda/anaconda_header.png %{buildroot}%{_datadir}/anaconda/pixmaps/anaconda_header.png
install -p -m 0644 installers/anaconda/sidebar-logo.png %{buildroot}%{_datadir}/anaconda/pixmaps/sidebar-logo.png
install -p -m 0644 installers/anaconda/sidebar-bg.png %{buildroot}%{_datadir}/anaconda/pixmaps/sidebar-bg.png
install -p -m 0644 installers/anaconda/topbar-bg.png %{buildroot}%{_datadir}/anaconda/pixmaps/topbar-bg.png

%files
%license LICENSE
%{_sysconfdir}/favicon.png
%{_datadir}/siraj-logos/
%{_datadir}/pixmaps/*
%{_datadir}/icons/hicolor/*
%{_datadir}/plymouth/themes/spinner/watermark.png
%{_datadir}/anaconda/pixmaps/*

%changelog
* Wed Dec 09 2026 Ayman <doctorit9> - 1.0-1
- Initial Siraj Linux branding package derived from fedora-logos layout
