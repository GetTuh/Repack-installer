# Repack Installer

Install Windows game repacks (FitGirl, DODI, etc.) & more on Linux — pick a `setup.exe`, click Install, and the game shows up ready to play in [Heroic Games Launcher](https://heroicgameslauncher.com/) or [Faugus Launcher](https://github.com/Faugus/faugus-launcher).


![Screenshot](Screenshot.png)

## Install

```bash
flatpak remote-add --if-not-exists --user repack-installer https://gettuh.github.io/Repack-installer/repackinstaller.flatpakrepo
flatpak install --user repack-installer io.github.GetTuh.RepackInstaller
```

Update anytime with:

```bash
flatpak update --user
```

## Requirements

- Flatpak
- [Heroic Games Launcher](https://flathub.org/apps/com.heroicgameslauncher.hgl) or [Faugus Launcher](https://flathub.org/apps/io.github.Faugus.faugus-launcher) (optional, but has nice integration)

 `umu-run` is downloaded automatically on first run if it's missing.
 
## Troubleshooting

**"SELinux is blocking Wine"** (or `winetricks exited with code 1` in older versions): the system's SELinux policy stops Wine from starting. On openSUSE Tumbleweed, run `sudo zypper install selinux-policy-targeted-gaming`. On other distros, run `sudo setsebool -P selinuxuser_execmod 1`. If an earlier attempt already failed, use a new prefix folder.

## How it works

Creates a clean Wine prefix and runs the installer through [umu-run](https://github.com/Open-Wine-Components/umu-launcher) + Proton, linking the install dir, so the other files aren't lost.

## Build from source

```bash
flatpak install --user flathub org.gnome.Platform//51 org.gnome.Sdk//51
flatpak run org.flatpak.Builder --user --install --force-clean build-dir io.github.GetTuh.RepackInstaller.yml
```
