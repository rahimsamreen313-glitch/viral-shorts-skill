#!/bin/zsh
# New film project: new_film.sh <film-slug> [parent dir]
# Creates the folders and the three HyperFrames config files; film.py writes index.html and the compositions.
set -e
slug="$1"
# Films go in [parent dir], else $VIRAL_SHORTS_DIR, else ~/viral-shorts.
default="$HOME/viral-shorts"
parent="${2:-${VIRAL_SHORTS_DIR:-$default}}"
[ -z "$slug" ] && { echo "usage: new_film.sh <film-slug> [parent dir]"; exit 1; }
d="$parent/$slug"
[ -e "$d" ] && { echo "exists already: $d (pick another name; never overwrite a film)"; exit 1; }
mkdir -p "$d"/{study,assets/parts,assets/props,assets/bg,compositions,renders,review}
cat > "$d/hyperframes.json" <<'EOF'
{
  "$schema": "https://hyperframes.heygen.com/schema/hyperframes.json",
  "registry": "https://raw.githubusercontent.com/heygen-com/hyperframes/main/registry",
  "paths": { "blocks": "compositions", "components": "compositions/components", "assets": "assets" },
  "media": { "autoProxy": true }
}
EOF
cat > "$d/package.json" <<EOF
{
  "name": "$slug",
  "private": true,
  "type": "module",
  "scripts": {
    "dev": "npx --yes hyperframes@0.7.109 preview",
    "check": "npx --yes hyperframes@0.7.109 check",
    "render": "npx --yes hyperframes@0.7.109 render"
  }
}
EOF
printf '{\n  "id": "%s",\n  "name": "%s",\n  "createdAt": "%s"\n}\n' "$slug" "$slug" "$(date -u +%Y-%m-%dT%H:%M:%SZ)" > "$d/meta.json"
printf '# %s: decision log\n\nEvery decision, in order, with the reason.\n\n' "$slug" > "$d/DECISIONS.md"
echo "$d"
