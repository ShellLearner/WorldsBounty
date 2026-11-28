#!/usr/bin/env bash
set -euo pipefail

repo_root="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$repo_root"

python3 .github/scripts/resolve_modrinth_pins.py "$repo_root"
packwiz refresh
exec packwiz serve "$@"
