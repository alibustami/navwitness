#!/bin/sh
# SPDX-License-Identifier: Apache-2.0
set -eu
if [ "$#" -ne 1 ]; then
    echo "Usage: sh setup-macos.sh NEW_RUNTIME_DIRECTORY" >&2
    exit 2
fi
here=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
engine=https://conda.anaconda.org/aihabitat/osx-64/habitat-sim-0.2.4-py3.9_bullet_macos_f179b584bcd713c5a2a998132211e2cae881d6d1.tar.bz2
if ! /usr/bin/arch -x86_64 /usr/bin/python3 -c 'import sys; assert sys.version_info[:2] == (3, 9)'; then
    echo 'Install Xcode Command Line Tools with x86-64 Python 3.9; Apple Silicon also needs Rosetta.' >&2
    exit 1
fi
mkdir "$1"
runtime=$(CDPATH= cd -- "$1" && pwd)
# A partial installation carries no ready marker. Only files under the requested new folder are written.
curl --fail --silent --show-error --location --retry 2 "$engine" -o "$runtime/engine.tar.bz2"
(cd "$runtime" && echo '5478ab51864b4a41882c959e23f816fcdf3151d71bcd0dd15d6ae158c74bca08  engine.tar.bz2' | shasum -a 256 -c -)
mkdir "$runtime/engine"
tar xjf "$runtime/engine.tar.bz2" -C "$runtime/engine"
/usr/bin/arch -x86_64 /usr/bin/python3 -m pip install --disable-pip-version-check --no-compile \
    --index-url https://pypi.org/simple --target "$runtime/deps" --require-hashes \
    --only-binary=:all: --no-deps -r "$here/requirements-macos.txt"
touch "$runtime/READY"
