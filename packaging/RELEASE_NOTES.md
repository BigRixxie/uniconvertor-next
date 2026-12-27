**Alpha for testing. Keep your original files.**

UniConvertor Next converts vector drawings from the command line. It is an
independent Python 3 port of
[UniConvertor 2.0](https://github.com/sk1-project/uniconvertor) by Ihor E.
Novikov and the sK1 Project, not made or supported by them.

## Which file do I need?

| System | File |
| --- | --- |
| Windows, 64 bit | `…-windows-x64-setup.exe` |
| Windows, without installation | `…-windows-x64-portable.zip` |
| Ubuntu 24.04 | `…-ubuntu24.04-amd64.deb` |
| Ubuntu 26.04 | `…-ubuntu26.04-amd64.deb` |
| Debian 13 | `…-debian13-amd64.deb` |

Linux: `sudo apt install ./FILE.deb`. Then: `uniconvertor drawing.svg drawing.pdf`.

## What works

- Reads SVG, FIG, CMX, CGM, PLT, DST, WMF, PES, SK, SK1, SK2 and common
  pictures. Writes SVG, PDF, FIG, CMX, CGM, PLT, DST, SK2 and PNG. Tests compare
  the results with files made by the original program.
- CDR of CorelDRAW X5 and X6 and XAR: partly.
- Curves stay curves, nothing is turned into a picture.
- Documents cannot run Python code any more. The original executed SK, SK1, SK2
  and SKP files.

## Known limits

- No graphical interface.
- CDR: text, polygons, gradients, lenses and rounded corners are lost. Versions
  6 to X4 are not tested with real files, X7 and newer are not supported.
- PDF, AI, EPS and EMF cannot be read. 32-bit CMX is refused.
- XPM, PSD and XCF are not tested with real files.
- The Windows installer is not signed, so Windows shows a warning. It is tested
  on Windows Server 2025, the portable version also on one Windows 11 computer.
  Windows 10 is not tested.
- macOS is not tested and has no package.

All formats: [FORMATS.md](https://github.com/BigRixxie/uniconvertor-next/blob/v2.1.0a1/docs/FORMATS.md).
All changes: [CHANGELOG.md](https://github.com/BigRixxie/uniconvertor-next/blob/v2.1.0a1/CHANGELOG.md).

## Checksums and licences

`SHA256SUMS` has checksums of all files. `windows-build-packages.txt` lists the
exact MSYS2 packages of the Windows build.

Licence: AGPL-3.0-or-later. The source is in `…-source.tar.gz`. Libraries in the
Windows version keep their own licences: see `THIRD-PARTY.txt` and `licenses` in
the program folder, with links to the source of each library.
