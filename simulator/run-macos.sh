#!/bin/sh
# SPDX-License-Identifier: Apache-2.0
set -eu
if [ "$#" -lt 2 ]; then
    echo "Usage: sh run-macos.sh INSTALLED_RUNTIME NEW_RESULT_DIRECTORY [--exact-rgb]" >&2
    exit 2
fi
here=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
runtime=$(CDPATH= cd -- "$1" && pwd)
test -f "$runtime/READY"
shift
site=$runtime/engine/lib/python3.9/site-packages
export PYTHONPATH="$site/habitat_sim-0.2.4-py3.9-macosx-10.9-x86_64.egg:$site:$runtime/deps"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMBA_NUM_THREADS=1
export PYTHONDONTWRITEBYTECODE=1 PYTHONNOUSERSITE=1
exec nice -n 10 /usr/bin/arch -x86_64 /usr/bin/python3 -B "$here/run.py" "$@"
