#!/usr/bin/env bash
set -euo pipefail

cd "$(git rev-parse --show-toplevel)"
commit="${1:-HEAD}"
out="${2:-dist}"
version="$(git show "${commit}:VERSION")"

if [[ ! "$version" =~ ^(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)$ ]]; then
    echo "VERSION deve contenere una versione nel formato X.Y.Z." >&2
    exit 1
fi

package="scarica-video-linux-v${version}"
zip="Scarica-video-Linux.zip"
deb="Scarica-video-Linux.deb"
mkdir -p "$out"
git archive --format=zip --prefix="${package}/" \
    --output="$out/$zip" "$commit" \
    README.md CHANGELOG.md VERSION app.py core.py install.py update_engine.py assets \
    packaging/linux/yt-dlp-gui.desktop

staging="$(mktemp -d)"
trap 'rm -rf -- "$staging"' EXIT
app="$staging/usr/share/yt-dlp-gui"
applications="$staging/usr/share/applications"
mkdir -p "$app" "$applications" "$staging/DEBIAN"
git archive "$commit" VERSION app.py core.py update_engine.py assets/scarica-video.png | tar -xf - -C "$app"
git show "${commit}:packaging/linux/control" | sed "s/@VERSION@/$version/" > "$staging/DEBIAN/control"
git show "${commit}:packaging/linux/yt-dlp-gui.desktop" > "$applications/yt-dlp-gui.desktop"
chmod 0755 "$staging"
dpkg-deb --root-owner-group --build "$staging" "$out/$deb"

git show "${commit}:CHANGELOG.md" | awk -v heading="## $version" '
    /^## / { section = ($0 == heading); if (section) found = 1; next }
    section { print }
    END { if (!found) exit 1 }
' > "$out/release-notes.md"

(
    cd "$out"
    sha256sum "$deb" "$zip" > SHA256SUMS
    sha256sum --check SHA256SUMS
)
