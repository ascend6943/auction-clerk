#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/../dist"
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
app="$work/AuctionClerk.AppDir"
deb="$work/deb"
mkdir -p "$app" "$deb/DEBIAN" "$deb/opt" "$deb/usr/share/applications" "$deb/usr/share/icons/hicolor/256x256/apps"
cp -a AuctionClerk "$app/usr"
cp auction-clerk.png "$app/"
cat >"$app/AppRun" <<'EOF'
#!/bin/sh
exec "$(dirname "$0")/usr/AuctionClerk" "$@"
EOF
chmod +x "$app/AppRun"
cat >"$app/auction-clerk.desktop" <<'EOF'
[Desktop Entry]
Type=Application
Name=Auction Clerk Server
Comment=Manage local auction sales and buyer checkout
Icon=auction-clerk
Exec=AuctionClerk
Categories=Office;Finance;
Terminal=false
EOF
ARCH=x86_64 "${APPIMAGETOOL:-appimagetool}" --appimage-extract-and-run "$app" AuctionClerk-x86_64.AppImage
cp -a AuctionClerk "$deb/opt/auction-clerk"
sed 's|^Exec=.*|Exec=/opt/auction-clerk/AuctionClerk|' "$app/auction-clerk.desktop" >"$deb/usr/share/applications/auction-clerk.desktop"
cp auction-clerk.png "$deb/usr/share/icons/hicolor/256x256/apps/"
cat >"$deb/DEBIAN/control" <<'EOF'
Package: auction-clerk
Version: 1.0.0
Architecture: amd64
Maintainer: ascend6943 <ascend6943@users.noreply.github.com>
Description: Auction Clerk Server with bundled offline runtime and manuals
EOF
dpkg-deb --root-owner-group --build "$deb" AuctionClerk-Server-amd64.deb
