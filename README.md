<p align="center">
  <img src="https://raw.githubusercontent.com/ChoutesOS/.profile/main/assets/banner.png" alt="ChoutesOS" width="100%">
</p>

<p align="center">
  <a href="https://choutes.com">Website</a> &nbsp;&middot;&nbsp;
  <a href="https://choutes.com/download.html">Download</a> &nbsp;&middot;&nbsp;
  <a href="https://help.choutes.com">Help Center</a> &nbsp;&middot;&nbsp;
  <a href="https://blog.choutes.com">News</a> &nbsp;&middot;&nbsp;
  <a href="https://discord.gg/nYdsKv7Fra">Discord</a> &nbsp;&middot;&nbsp;
  <a href="https://www.youtube.com/@ChoutesOS">YouTube</a> &nbsp;&middot;&nbsp;
  <a href="https://www.facebook.com/ChoutesOS">Facebook</a> &nbsp;&middot;&nbsp;
  <a href="https://www.tiktok.com/@choutesproject">TikTok</a> &nbsp;&middot;&nbsp;
  <a href="https://choutes.com/donate.html">Donate</a>
</p>

# Choutes Proton

Runs Windows games in Choutes Play and Steam on ChoutesOS. It is [GE-Proton](https://github.com/GloriousEggroll/proton-ge-custom), built from its sources and shipped as the `choutes-proton` package, the default Proton of ChoutesOS.

GE-Proton itself is not changed. This repository holds what ChoutesOS adds around it, so it stays small: the upstream code is fetched when you build.

| Path | Contents |
| --- | --- |
| `ge-version.txt` | The GE-Proton tag, commit and build container |
| `build-ge.sh` | Fetches that version and builds it |
| `upstream.sha512` | Checksums of the build the package is made from |
| `choutes/` | The name Steam shows, the default choice in Steam, and the settings for graphics cards that Vulkan games cannot use |
| `packaging/` | The package (PKGBUILD) |
| `tests/` | The tests |

## Build

GE-Proton takes hours, about 80 GB of disk, podman and a network:

```
./build-ge.sh build WORKDIR
```

This leaves two archives in `WORKDIR/build`. Put them in `upstream/`, then:

```
cd packaging && makepkg
```

The package build stops if the archives are not the ones `upstream.sha512` names. Your own build will not give the same checksums, so write its sums there first (`sha512sum`).

## Test

```
python3 -m pytest tests
```

To contribute, read [CONTRIBUTING.md](CONTRIBUTING.md).

## Help and bug reports

Ask on the [ChoutesOS Discord server](https://discord.gg/nYdsKv7Fra) or open an issue in this repository. To report a security problem, follow the [security policy](https://github.com/ChoutesOS/.profile/blob/main/SECURITY.md). You can also write to me at [admin@choutes.com](mailto:admin@choutes.com).

## License

ChoutesOS's own files are GPL-3.0-or-later ([LICENSE](LICENSE)). Proton is under a BSD 3-clause license, and each of its components keeps its own: Wine LGPL-2.1+, DXVK Zlib, VKD3D-Proton LGPL-2.1+, FFmpeg LGPL-2.1+ and others. [COPYRIGHT](COPYRIGHT) lists them, and the package installs every license text. Choutes Proton is not affiliated with Valve or with the GE-Proton project. Credits for the original work are in [CREDITS.md](CREDITS.md).

---

<sub>ChoutesOS is developed by Wafiq (Choutes Project) in Malaysia. The ChoutesOS name, logo and artwork are not covered by the license of this repository.</sub>
