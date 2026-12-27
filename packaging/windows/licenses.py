"""
Finds which MSYS2 packages the bundled files come from, copies their licences
and writes where their exact source is.

Usage: licenses.py APPLICATION_DIRECTORY
"""
import hashlib
import os
import shutil
import subprocess
import sys
import urllib.request
from pathlib import Path

app = Path(sys.argv[1])
prefix = Path(os.environ['MINGW_PREFIX_WIN'])
target = app / 'licenses'
DATABASE = prefix.parent / 'var' / 'lib' / 'pacman' / 'local'
# Packages without a file with the licence: the same standard text of xz
STANDARD = {'fftw': 'COPYING.GPLv2', 'liblqr': 'COPYING.LGPLv2.1'}
SOURCES = 'https://repo.msys2.org/mingw/sources/'


def pacman(*args):
    return subprocess.run(['pacman', *args], check=True, text=True,
                          capture_output=True,
                          env=dict(os.environ, LC_ALL='C')).stdout


def digest(path):
    return hashlib.sha256(path.read_bytes()).digest()


owners = {}  # name of a file: packages and paths
for line in pacman('-Ql').splitlines():
    package, path = line.split(' ', 1)
    if path.startswith('/ucrt64/') and not path.endswith('/'):
        owners.setdefault(path.rsplit('/', 1)[1].lower(), []).append(
            (package, prefix / path[len('/ucrt64/'):]))

packages = {'mingw-w64-ucrt-x86_64-python', 'mingw-w64-ucrt-x86_64-pyinstaller',
            'mingw-w64-ucrt-x86_64-python-reportlab',
            'mingw-w64-ucrt-x86_64-python-pillow',
            'mingw-w64-ucrt-x86_64-python-cairo',
            'mingw-w64-ucrt-x86_64-nsis'}
unknown = []
for path in sorted(app.rglob('*')):
    if path.suffix.lower() not in ('.dll', '.pyd') or \
            'uc2' in path.relative_to(app).parts:
        continue
    found = [package for package, source in owners.get(path.name.lower(), [])
             if source.exists() and digest(source) == digest(path)]
    if found:
        packages.update(found)
    else:
        unknown.append(str(path))
if unknown:
    sys.exit('Origin is not known: %s' % ', '.join(unknown))

lines = []
missing = []
for package in sorted(packages):
    info = dict(line.split(':', 1) for line in
                pacman('-Qi', package).splitlines() if ' : ' in line)
    info = {key.strip(): value.strip() for key, value in info.items()}
    version = info['Version']
    fields = (DATABASE / ('%s-%s' % (package, version)) / 'desc').read_text(
        encoding='utf-8').split('\n')
    base = fields[fields.index('%BASE%') + 1]
    url = SOURCES + '%s-%s.src.tar.zst' % (base, version.replace(':', '~'))
    request = urllib.request.Request(url, method='HEAD')
    urllib.request.urlopen(request, timeout=60).close()  # it must exist
    lines.append('%s %s\n  Licence: %s\n  Home: %s\n  Source: %s\n' % (
        package, version, info['Licenses'], info['URL'], url))
    files = [Path(prefix, line.split(' ', 1)[1][len('/ucrt64/'):])
             for line in pacman('-Ql', package).splitlines()
             if '/share/licenses/' in line and not line.endswith('/')]
    for source in files:
        name = source.relative_to(prefix / 'share' / 'licenses')
        (target / name).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, target / name)
    if not files:
        short = package.replace('mingw-w64-ucrt-x86_64-', '')
        if short not in STANDARD:
            missing.append('%s (%s)' % (package, info['Licenses']))
            continue
        (target / short).mkdir(parents=True, exist_ok=True)
        shutil.copyfile(prefix / 'share' / 'licenses' / 'xz' / STANDARD[short],
                        target / short / STANDARD[short])
if missing:
    sys.exit('No text of the licence: %s' % ', '.join(missing))

(app / 'THIRD-PARTY.txt').write_text('''Third-party software in this program
====================================

The Windows version of UniConvertor Next contains unmodified libraries of the
MSYS2 project, listed below. Their licences are in the "licenses" directory.

"Source" is the exact source of the package with patches and build scripts,
published by MSYS2. Libraries can be replaced: they are separate DLL files.
MSYS2 names jbigkit "GPL-2.0", its source allows also any later version.

%s''' % '\n'.join(lines), encoding='utf-8', newline='\r\n')
print('%d packages' % len(packages))
