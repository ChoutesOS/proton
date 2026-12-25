# Credits

Choutes Proton is based on the open-source `raye-proton` project of Raye Linux:
https://github.com/Raye-Linux/raye-proton

Original work: copyright 2026 Raye Linux (techoraye and contributors).
License: GPL-3.0-or-later for the files of this repository; GE-Proton and its components keep their own licenses (see COPYRIGHT). The license texts are in `LICENSE` and `COPYRIGHT`.
The copyright lines at the top of each source file are kept as they were.

## Changes made by ChoutesOS

Modified by ChoutesOS on 25 December 2026:

- Renamed to ChoutesOS: package `choutes-proton`, the name Steam shows is "Choutes Proton".
- Packaged for ChoutesOS with `packaging/PKGBUILD` in place of the old package files; licenses installed under `/usr/share/licenses/choutes-proton`.
- Steam is looked for where the ChoutesOS Steam package keeps it (`~/.local/share/Steam`) and in the Steam Flatpak.

ChoutesOS's changes are released under the same license as the original work.
