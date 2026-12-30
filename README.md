<div align="center">

<img src="docs/images/banner.png" alt="OnePlus Camera for LineageOS and crDroid" width="100%">

# OnePlus Camera for LineageOS & crDroid

**The stock OnePlus 15 camera, with OnePlus's full image processing, on custom ROMs.**

[![Download](https://img.shields.io/github/v/release/nikolastama/oplus-camera-los?label=download&style=for-the-badge)](https://github.com/nikolastama/oplus-camera-los/releases/latest)
![Device](https://img.shields.io/badge/OnePlus_15-infiniti-F5010C?style=for-the-badge)
![LineageOS](https://img.shields.io/badge/LineageOS-24-167C80?style=for-the-badge)
![crDroid](https://img.shields.io/badge/crDroid-13-2A2A2A?style=for-the-badge)

</div>

A systemless KernelSU module with the camera app from ColorOS 11.C.86, the firmware both ROMs take their camera blobs from. One zip works on both. Remove the module and everything it added is gone.

- OnePlus HDR and multi-frame processing
- All rear lenses, portrait, video and front camera
- Your gallery and other camera apps keep working

## Supported ROMs

| ROM | Version | Status |
|---|---|---|
| **LineageOS** (official) | 24, builds from 23 December 2026 | v0.41 confirmed; v0.42 checked against the sources, reports welcome |
| **crDroid** | 13 (Android 17), checked with 13.2 of 28 December 2026 | opens and takes photos; portrait, video and front camera not confirmed yet |

Older LineageOS builds: [v0.39](https://github.com/nikolastama/oplus-camera-los/releases/tag/v0.39) for ColorOS 11.C.80 blobs, [v0.38](https://github.com/nikolastama/oplus-camera-los/releases/tag/v0.38) for OxygenOS blobs. Other ROMs are refused by the installer.

## Requirements

- OnePlus 15 (`infiniti`) with one of the ROMs above
- KernelSU or KernelSU-Next
- The [meta-overlayfs](https://github.com/KernelSU-Modules-Repo/meta-overlayfs/releases/tag/v1.3.1) metamodule
- About 2.2 GB free in `/data`

## Install

1. Install [**meta-overlayfs**](https://github.com/KernelSU-Modules-Repo/meta-overlayfs/releases/tag/v1.3.1) in KernelSU → Modules, then reboot.
2. Download the zip from **[Releases](https://github.com/nikolastama/oplus-camera-los/releases/latest)**, install it in KernelSU → Modules, then reboot.
3. In KernelSU → Superuser, open the ⋮ menu and turn on **Show system apps**. Open **Camera** and turn **Umount modules** off. Do the same for your launcher (Trebuchet on LineageOS, Launcher3 on crDroid) if *Umount modules by default* is on.

**Update:** install the new zip over the old one, then reboot.
**Remove:** delete the module and reboot.

> [!IMPORTANT]
> Coming from v0.41 or older? The signing key changed: remove the old module and reboot before installing. Your camera settings are reset; photos stay.

Problems? Press the module's **Action** button to save a debug bundle, then see [Troubleshooting](docs/TROUBLESHOOTING.md).

## Docs

[Install](docs/INSTALL.md) · [Troubleshooting](docs/TROUBLESHOOTING.md) · [Architecture](docs/ARCHITECTURE.md) · [Patches](docs/PATCHES.md) · [Building](docs/BUILDING.md) · [Changelog](docs/CHANGELOG.md) · [Security](SECURITY.md)

## License

Scripts, tools and docs: [Apache 2.0](LICENSE). The OnePlus camera app and libraries in the release zip belong to OnePlus/OPPO (from ColorOS `CPH2745_17.0.2.301(EX01)`, 11.C.86) and are not part of this repository.

Based on the OP15InfinityX camera port. Thanks to LineageOS, crDroid and the KernelSU developers.

Maintained by **Nikola**.
