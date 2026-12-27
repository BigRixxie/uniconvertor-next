#!/bin/bash
# Builds the Windows installer and the portable archive in the UCRT64 shell of
# MSYS2. Usage: SOURCE_DATE_EPOCH=$(git log -1 --format=%ct) build.sh OUTPUT_DIR
# The Python package must be installed, OUTPUT_DIR must be empty.
set -euo pipefail
: "${SOURCE_DATE_EPOCH:?is required for a reproducible build}"
export SOURCE_DATE_EPOCH PYTHONHASHSEED=1 PYTHONDONTWRITEBYTECODE=1 TZ=UTC
export LC_ALL=C.UTF-8
MINGW_PREFIX_WIN=$(cygpath -m /ucrt64)
export MINGW_PREFIX_WIN
here=$(cd "$(dirname "$0")" && pwd)
repo=$(cd "$here/../.." && pwd)
mkdir -p "$1"
out=$(cd "$1" && pwd)
version=$(sed -n "s/^VERSION = '\(.*\)'/\1/p" "$repo/src/uc2/uc2const.py")
name=uniconvertor-next-$version-windows-x64

work=$(mktemp -d)
cd "$work"
python -m PyInstaller --noconfirm --log-level WARN \
    --distpath "$(cygpath -m "$work/dist")" \
    --workpath "$(cygpath -m "$work/build")" \
    "$(cygpath -m "$here/uniconvertor.spec")"
mv "$work/dist/uniconvertor" "$work/$name"
app=$work/$name
python "$(cygpath -m "$here/licenses.py")" "$(cygpath -m "$app")"
unix2dos -q -n "$repo/LICENSE" "$app/LICENSE.txt"
sed "s/@VERSION@/$version/" "$here/README.txt" | unix2dos >"$app/README.txt"
unix2dos -q -n "$here/prompt.cmd" "$app/prompt.cmd"
find "$app" -exec touch -d "@$SOURCE_DATE_EPOCH" {} +
find "$name" -type f | LC_ALL=C sort | zip -q -X -9 "$out/$name-portable.zip" -@

# only the installer needs this one
unix2dos -q -n "$here/path.ps1" "$app/path.ps1"
touch -d "@$SOURCE_DATE_EPOCH" "$app/path.ps1" "$app"

# The uninstaller deletes only what the installer has written
(cd "$app"
 find . -type f | sort | sed 's|^\./||; s|/|\\|g; s|.*|Delete "$INSTDIR\\&"|'
 find . -mindepth 1 -type d | sort -r |
     sed 's|^\./||; s|/|\\|g; s|.*|RMDir "$INSTDIR\\&"|') >"$work/files.nsh"
makensis -V2 -INPUTCHARSET UTF8 "-DVERSION=$version" \
    "-DAPP=$(cygpath -w "$app")" "-DFILES=$(cygpath -w "$work/files.nsh")" \
    "-DICON=$(cygpath -w "$repo/resources/icon/uc2.ico")" \
    "-DOUTPUT=$(cygpath -w "$out/$name-setup.exe")" \
    "$(cygpath -w "$here/installer.nsi")"
pacman -Q | grep ucrt >"$out/windows-build-packages.txt"
du -sh "$app"
