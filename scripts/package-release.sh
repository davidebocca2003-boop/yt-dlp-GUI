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
mkdir -p "$out"
git archive --format=zip --prefix="${package}/" \
    --output="$out/$package.zip" "$commit" \
    README.md CHANGELOG.md VERSION app.py core.py install.py update_engine.py assets

git show "${commit}:CHANGELOG.md" | awk -v heading="## $version" '
    /^## / { section = ($0 == heading); if (section) found = 1; next }
    section { print }
    END { if (!found) exit 1 }
' > "$out/release-notes.md"

(
    cd "$out"
    sha256sum "$package.zip" > SHA256SUMS
    sha256sum --check SHA256SUMS
)
