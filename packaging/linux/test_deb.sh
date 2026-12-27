#!/bin/bash
# Installs, checks and removes the package. Run in a clean container as root.
# Usage: test_deb.sh PACKAGE.deb
set -euo pipefail
export DEBIAN_FRONTEND=noninteractive
repo=$(cd "$(dirname "$0")/../.." && pwd)
deb=$(realpath "$1")
apt-get -qq update
apt-get -qq install -y "$deb" >/dev/null
test "$(command -v uniconvertor)" = /usr/bin/uniconvertor
useradd -m tester
su tester -c 'cd && uniconvertor --parts >/dev/null'
python3 "$repo/packaging/check_app.py" /usr/bin/uniconvertor
files=$(dpkg -L uniconvertor-next | grep -E 'uc2|uniconvertor')
grep -qx /usr/share/man/man1/uniconvertor.1.gz <<<"$files"
grep -qx /usr/bin/uniconvertor <<<"$files"

# all tests with the installed package
apt-get -qq install -y python3-pytest python3-pytest-xdist fonts-dejavu-core >/dev/null
work=$(mktemp -d)
cp -r "$repo/tests" "$repo/pyproject.toml" "$work"
(cd "$work" && python3 -m pytest -q -n 4 -p no:cacheprovider)

apt-get -qq purge -y uniconvertor-next >/dev/null
for path in $files; do
    if [ -e "$path" ] || [ -L "$path" ]; then echo "left after removal: $path"; exit 1; fi
done
echo "Installed, tested and removed"
