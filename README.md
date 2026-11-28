# World's Bounty

Minecraft 1.21.1 modpack using NeoForge 21.1.265. The mod list and downloadable
files are managed with packwiz. The pinned Modrinth alternatives for Diegesis,
Hands-On Vanilla, Hands-On Delight, and MezzConfig are resolved during CI by
`.github/scripts/resolve_modrinth_pins.py`.

## Working on the pack

Run packwiz commands from this directory. After adding, removing, or editing
pack files, run:

```sh
packwiz refresh
```

The folders in this repository match the contents of a Minecraft instance
(`config/`, `mods/`, and `resourcepacks/`). Do not copy downloaded `.jar` files
into the pack source. They are excluded by `.packwizignore` and are fetched by
the installer from their metadata.

## Testing in Prism Launcher

Create a Prism instance for Minecraft 1.21.1 with NeoForge 21.1.265. In the
instance's Minecraft folder, put `packwiz-installer-bootstrap.jar` from the
[official releases](https://github.com/packwiz/packwiz-installer-bootstrap/releases).
Then, from this repository, run `bash scripts/serve-local.sh` and leave it open.
This resolves the pinned Modrinth versions into local Packwiz metadata and
refreshes the index before serving. In Prism, edit the instance, open
**Settings → Custom Commands**, enable custom commands, and use this as the
pre-launch command:

```sh
"$INST_JAVA" -jar packwiz-installer-bootstrap.jar http://localhost:8080/pack.toml
```

Launch the instance while `packwiz serve` is running. The installer will fetch
the mods and pack files before Minecraft starts.

## Releasing and running the SMP

The GitHub Actions workflow validates the Packwiz index on pushes and pull
requests. Every push to `main` also publishes a refreshed `latest` snapshot
with the pinned Modrinth versions. Configure Prism and the server to use the
`latest` Packwiz URL below; launches then install the newest successful main
build automatically. To publish a numbered release, set `version` in
`pack.toml` (for example,
`0.1.1`), run `packwiz refresh`, commit the changes, then push the matching tag
(`v0.1.1`). The release build resolves pinned Modrinth versions for Diegesis,
Hands-On Vanilla, Hands-On Delight, and MezzConfig, refreshes the Packwiz index,
attaches that source archive to the GitHub release, and updates the `latest`
source tag. Prism clients and the server can both use this URL:

```text
https://raw.githubusercontent.com/ShellLearner/WorldsBounty/latest/pack.toml
```

For Prism, use this as the pre-launch command after putting
`packwiz-installer-bootstrap.jar` in the instance's Minecraft folder:

```sh
"$INST_JAVA" -jar packwiz-installer-bootstrap.jar -g -s client https://raw.githubusercontent.com/ShellLearner/WorldsBounty/latest/pack.toml
```

The included `compose.yaml` starts an itzg NeoForge server using the same
Packwiz URL. Run `docker compose up -d` from this directory. The repository must
be public for friends and an unauthenticated server to fetch its raw Packwiz
files.

The release pins Hands-On Vanilla 1.2.5 with Diegesis 1.0.0-beta.19.2; that
Hands-On Vanilla release lists beta.19.2 as its matching Diegesis dependency.
This avoids relying on the current Hands-On Vanilla 1.2.6 dependency on a
CurseForge-only NeoForge file that Packwiz cannot fetch when third-party
distribution is disabled.
