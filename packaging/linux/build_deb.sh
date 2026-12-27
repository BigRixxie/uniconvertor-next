#!/bin/bash
# Builds a .deb for the distribution on which the script runs.
# Usage: SOURCE_DATE_EPOCH=$(git log -1 --format=%ct) build_deb.sh OUTPUT_DIR
# Needs root to install build dependencies, so run it in a container.
set -euo pipefail
: "${SOURCE_DATE_EPOCH:?is required for a reproducible package}"
export SOURCE_DATE_EPOCH LC_ALL=C.UTF-8 TZ=UTC DEBIAN_FRONTEND=noninteractive
umask 022
repo=$(cd "$(dirname "$0")/../.." && pwd)
mkdir -p "$1"
out=$(cd "$1" && pwd)

apt-get -qq update
apt-get -qq install -y --no-install-recommends build-essential dpkg-dev \
    pkg-config python3-dev python3-pip python3-cairo-dev libcairo2-dev \
    libpango1.0-dev liblcms2-dev libmagickwand-dev >/dev/null

# The path gets into debug information, so it is always the same
build=/tmp/uniconvertor-build
[ ! -e "$build" ] || { echo "$build exists" >&2; exit 1; }
mkdir -p "$build/source" "$build/debian"
cd "$build/source"
cp -r "$repo"/{src,setup.py,pyproject.toml,MANIFEST.in,README.md,LICENSE} .
find . \( -name '*.so' -o -name __pycache__ -o -name '*.egg-info' \) \
    -prune -exec rm -r {} +

# Setuptools of the distributions can be too old for pyproject.toml
python3 -m pip install -q --no-deps --require-hashes --only-binary :all: \
    --target "$build/tools" -r "$repo/packaging/linux/build-requirements.txt"

root=$build/debian/uniconvertor-next
flags="-O2 -ffile-prefix-map=$build=. -Wl,-z,relro,-z,now"
PYTHONPATH=$build/tools CFLAGS=$flags python3 -m pip install -q --no-deps \
    --no-build-isolation --no-compile --no-index --root-user-action ignore \
    --prefix=/usr --root "$root" .

site=$(find "$root/usr" -type d -name uc2 -path '*packages/uc2')
mkdir -p "$root/usr/lib/python3/dist-packages"
mv "$(dirname "$site")"/* "$root/usr/lib/python3/dist-packages/"
find "$root/usr/lib" -type d -empty -delete
[ ! -d "$root/usr/local/bin" ] || mv "$root/usr/local/bin" "$root/usr/bin"
find "$root/usr" -type d -empty -delete
modules=$root/usr/lib/python3/dist-packages
rm -f "$modules"/*.dist-info/{RECORD,direct_url.json,INSTALLER,REQUESTED}
sed -i '1s|.*|#!/usr/bin/python3|' "$root"/usr/bin/*
find "$modules/uc2" \( -name '*.c' -o -name '*.h' \) -delete
find "$modules" -name '*.so' -exec strip --strip-unneeded {} +

version=$(sed -n "s/^VERSION = '\(.*\)'/\1/p" src/uc2/uc2const.py)
. /etc/os-release
# a1 is older than the final version
deb_version=$(sed -E 's/(a|b|rc)([0-9]+)$/~\1\2/' <<<"$version")-1~$ID$VERSION_ID
date=$(date -Rd "@$SOURCE_DATE_EPOCH")

docs=$root/usr/share/doc/uniconvertor-next
mkdir -p "$docs" "$root/usr/share/man/man1" "$root/DEBIAN"
cp "$repo"/{README.md,CHANGELOG.md} "$repo"/docs/{CLI,FORMATS}.md "$docs/"
sed "s/@VERSION@/$version/" "$repo/packaging/linux/uniconvertor.1" |
    gzip -9n >"$root/usr/share/man/man1/uniconvertor.1.gz"
ln -s uniconvertor.1.gz "$root/usr/share/man/man1/uc2.1.gz"
{ cat "$repo/packaging/linux/copyright"; cat LICENSE; } >"$docs/copyright"
gzip -9n >"$docs/changelog.Debian.gz" <<EOF
uniconvertor-next ($deb_version) unstable; urgency=medium

  * See CHANGELOG.md.

 -- UniConvertor Next contributors <374346341+BigRixxie@users.noreply.github.com>  $date
EOF

cd "$build"
printf 'Source: uniconvertor-next\n\nPackage: uniconvertor-next\nArchitecture: any\n' >debian/control
mapfile -t objects < <(find "$modules" -name '*.so' | sort)
libs=$(dpkg-shlibdeps -O "${objects[@]}" | sed 's/^shlibs:Depends=//')
minor=$(python3 -c 'import sys; print(sys.version_info[1])')
cat >"$root/DEBIAN/control" <<EOF
Package: uniconvertor-next
Version: $deb_version
Architecture: $(dpkg --print-architecture)
Maintainer: UniConvertor Next contributors <374346341+BigRixxie@users.noreply.github.com>
Installed-Size: $(du -sk --apparent-size "$root/usr" | cut -f1)
Depends: $libs, python3 (>= 3.$minor), python3 (<< 3.$((minor + 1))), python3-pil (>= 10.1), python3-cairo (>= 1.20), python3-reportlab (>= 4.0)
Recommends: fonts-dejavu-core
Conflicts: python-uniconvertor, python3-uniconvertor, uniconvertor
Section: graphics
Priority: optional
Homepage: https://github.com/BigRixxie/uniconvertor-next
Description: vector graphics converter (alpha)
 Converts SVG, FIG, CMX, CGM, PLT, CDR, WMF, XAR, PES and other files to PDF,
 SVG, FIG, PLT and other formats from the command line. Vector objects are not
 rasterized.
 .
 This is an independent Python 3 port of UniConvertor 2.0. It is not made or
 supported by the sK1 Project.
EOF
cat >"$root/DEBIAN/postinst" <<'EOF'
#!/bin/sh
set -e
[ "$1" != configure ] || py3compile -p uniconvertor-next
EOF
cat >"$root/DEBIAN/prerm" <<'EOF'
#!/bin/sh
set -e
py3clean -p uniconvertor-next
EOF
(cd "$root" && find usr -type f -print0 | sort -z | xargs -0 md5sum >DEBIAN/md5sums)

# modes do not depend on the checkout
find "$root" -type d -exec chmod 755 {} +
find "$root" -type f -exec chmod 644 {} +
chmod 755 "$root"/usr/bin/* "$root"/DEBIAN/{postinst,prerm}
find "$root" -newermt "@$SOURCE_DATE_EPOCH" -exec touch -hd "@$SOURCE_DATE_EPOCH" {} +
# GitHub does not keep "~" in names of files
deb=$out/uniconvertor-next-$version-$ID$VERSION_ID-$(dpkg --print-architecture).deb
dpkg-deb --root-owner-group -Zxz --build "$root" "$deb"
