# Choutes Proton

Runs Windows games from Steam on ChoutesOS. It is
[GE-Proton](https://github.com/GloriousEggroll/proton-ge-custom), built by
Choutes from its sources and shipped as the `choutes-proton` package.

GE-Proton itself is not changed. This repository holds what Choutes adds
around it, so it is small: the upstream code is fetched when you build.

- `ge-version.txt` the GE-Proton tag, commit and build container
- `build-ge.sh` fetches that version and builds it
- `upstream.sha512` the checksums of the build the package is made from
- `choutes/` the name Steam shows, the default choice in Steam, and the
  settings for graphics cards that Vulkan games cannot use
- `packaging/` the package (PKGBUILD)
- `tests/` the tests

## Build

GE-Proton takes hours, about 80 GB of disk, podman and a network:

    ./build-ge.sh build WORKDIR

This leaves two archives in `WORKDIR/build`. Put them in `upstream/`, then:

    cd packaging && makepkg

The package build stops if the archives are not the ones `upstream.sha512`
names. Your own build will not give the same checksums, so to package it
write its sums there first (`sha512sum`).

## Test

    python3 -m pytest tests

## License

ChoutesOS's own files are GPL-3.0-or-later (`LICENSE`). Proton is under a BSD
3-clause license, and each of its components keeps its own: Wine
LGPL-2.1+, DXVK Zlib, VKD3D-Proton LGPL-2.1+, FFmpeg LGPL-2.1+ and others.
`COPYRIGHT` lists them, and the package installs every license text.

Choutes Proton is not affiliated with Valve or with the GE-Proton project.

Credits for the original work are in `CREDITS.md`.

## Links

- Contribute: [CONTRIBUTING.md](CONTRIBUTING.md)
- Website: https://choutes.com
