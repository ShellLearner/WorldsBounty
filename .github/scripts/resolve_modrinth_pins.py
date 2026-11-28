#!/usr/bin/env python3
"""Resolve pinned Modrinth files into Packwiz metadata for a release snapshot."""

import json
import sys
import urllib.error
import urllib.request
from pathlib import Path


PINS = {
    "diegesis": {
        "version": "q91zknF6",
        "name": "Diegesis",
        "side": "both",
    },
    "handson-vanilla": {
        "version": "Jolqu5p6",
        "name": "Hands-On Vanilla",
        "side": "client",
    },
    "hands-on-delight": {
        "version": "YeyKY46N",
        "name": "Hands-On Delight",
        "side": "server",
    },
    "mezzconfig": {
        "version": "V6oWFnxW",
        "name": "MezzConfig",
        "side": "both",
    },
}


def toml_string(value: str) -> str:
    return json.dumps(value, ensure_ascii=False)


def fetch_version(version_id: str) -> dict:
    request = urllib.request.Request(
        f"https://api.modrinth.com/v2/version/{version_id}",
        headers={"User-Agent": "ShellLearner/WorldsBounty-PackwizRelease/1.0"},
    )
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            return json.load(response)
    except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as error:
        raise SystemExit(f"Could not resolve Modrinth version {version_id}: {error}")


def make_empty_curseforge_urls_parseable(mods_dir: Path) -> None:
    """The installer parses download.url even when CurseForge metadata supplies it."""
    for path in mods_dir.rglob("*.pw.toml"):
        lines = path.read_text(encoding="utf-8").splitlines()
        in_download = False
        mode = None
        changed = False

        for index, line in enumerate(lines):
            stripped = line.strip()
            if stripped.startswith("[") and stripped.endswith("]"):
                in_download = stripped == "[download]"
                mode = None
                continue
            if not in_download or "=" not in line:
                continue

            key, value = (part.strip() for part in line.split("=", 1))
            value = value.strip("\"'")
            if key == "mode":
                mode = value
            elif key == "url" and mode == "metadata:curseforge" and not value:
                lines[index] = 'url = "https://www.curseforge.com/"'
                changed = True

        if changed:
            path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    pack_root = Path(sys.argv[1]).resolve()
    mods_dir = pack_root / "mods"

    for slug, pin in PINS.items():
        version = fetch_version(pin["version"])
        files = version.get("files", [])
        if not files:
            raise SystemExit(f"Modrinth version {pin['version']} has no files")
        file_info = next((item for item in files if item.get("primary")), files[0])
        hashes = file_info.get("hashes", {})
        sha512 = hashes.get("sha512")
        if not sha512 or not file_info.get("url"):
            raise SystemExit(f"Modrinth version {pin['version']} is missing URL or SHA-512")
        if version.get("id") != pin["version"]:
            raise SystemExit(f"Modrinth returned the wrong version for {pin['name']}")

        lines = [
            f"filename = {toml_string(file_info['filename'])}",
            f"name = {toml_string(pin['name'])}",
            f"side = {toml_string(pin['side'])}",
            f"x-prismlauncher-dependencies = []",
            f"x-prismlauncher-loaders = {json.dumps(version.get('loaders', []))}",
            f"x-prismlauncher-mc-versions = {json.dumps(version.get('game_versions', []))}",
            f"x-prismlauncher-release-type = {toml_string(version.get('version_type', 'release'))}",
            f"x-prismlauncher-version-number = {toml_string(version.get('name', version.get('version_number', '')))}",
            "",
            "[download]",
            f"hash = {toml_string(sha512)}",
            'hash-format = "sha512"',
            'mode = "url"',
            f"url = {toml_string(file_info['url'])}",
            "",
            "[update.modrinth]",
            f"mod-id = {toml_string(version['project_id'])}",
            f"version = {toml_string(version['id'])}",
            "",
        ]
        (mods_dir / f"{slug}.pw.toml").write_text("\n".join(lines), encoding="utf-8")

    make_empty_curseforge_urls_parseable(mods_dir)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("usage: resolve_modrinth_pins.py PACK_ROOT")
    main()
