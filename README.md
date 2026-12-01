# Repack Installer

Install Windows game repacks (FitGirl, DODI, etc.) & more on Linux — pick a `setup.exe`, click Install, and the game shows up ready to play in [Heroic Games Launcher](https://heroicgameslauncher.com/) or [Faugus Launcher](https://github.com/Faugus/faugus-launcher).


![Screenshot](Screenshot.png)

## Install

### Nix

On x86-64 Linux with Nix flakes enabled, run from a checkout:

```bash
nix run .
```

Or run directly from the fork once the flake is published:

```bash
nix run github:yisraeldov/Repack-installer
```

The flake uses `umu-launcher` from nixpkgs. It does not require Flatpak or
download a portable copy of UMU. UMU and Winetricks may still fetch Proton,
runtime components, and redistributables as needed. Native Heroic and Faugus
are optional and installed separately.

### Flatpak

```bash
flatpak remote-add --if-not-exists --user repack-installer https://gettuh.github.io/Repack-installer/repackinstaller.flatpakrepo
flatpak install --user repack-installer io.github.GetTuh.RepackInstaller
```

Update anytime with:

```bash
flatpak update --user
```

The Flatpak uses the host's `umu-run` if available. Otherwise it offers to
download a portable copy and checks the archive against the SHA-256 digest in
the GitHub release metadata before installing it.

### Native Linux without Nix

Install Python 3 with PyGObject, GTK 4.10 or newer, libadwaita 1.5 or newer,
and [umu-launcher](https://github.com/Open-Wine-Components/umu-launcher).
Ensure `umu-run` is on your `PATH`, then run from the checkout:

```bash
python3 repack_installer.py
```

Install `procps` if you want the app to detect and restart a running native
launcher.

## How it works

The app runs the Windows installer through UMU and Proton, using a separate
Wine prefix per game by default. It can optionally add the installed game
to [Heroic](https://heroicgameslauncher.com/) or
[Faugus](https://github.com/Faugus/faugus-launcher).

**Only run installers you trust.** A Wine prefix is not a security sandbox.
Never run the app as root; use a VM if you need isolation.

## Build from source

### Nix development

After setting up the direnv hook for your shell, review `.envrc` and run:

```bash
direnv allow
python3 repack_installer.py
```

Without direnv, use `nix develop -c python3 repack_installer.py`.
Run `nix build` to build the package and `nix flake check` to run its checks.

### Flatpak build

```bash
flatpak install --user flathub org.gnome.Platform//51 org.gnome.Sdk//51
flatpak run org.flatpak.Builder --user --install --force-clean build-dir io.github.GetTuh.RepackInstaller.yml
```
