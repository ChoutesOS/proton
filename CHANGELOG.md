# Changelog


## 2026.12.30

- Graphics cards that only DXVK-Sarek can drive in Choutes Wine draw Direct3D with OpenGL in Choutes Proton, as before, instead of trying DXVK and failing to start. direct3d=sarek counts the same here.

## 2026.12.25

- First ChoutesOS release of Choutes Proton.
- Renamed to ChoutesOS: package `choutes-proton`, the name Steam shows is "Choutes Proton".
- Packaged for ChoutesOS with `packaging/PKGBUILD` in place of the old package files; licenses installed under `/usr/share/licenses/choutes-proton`.
- Steam is looked for where the ChoutesOS Steam package keeps it (`~/.local/share/Steam`) and in the Steam Flatpak.
