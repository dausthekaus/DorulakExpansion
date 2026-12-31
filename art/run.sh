#!/bin/bash
set -eu
cd "$(dirname "$0")"
export PYTHONDONTWRITEBYTECODE=1
exec bash ../../Dorulak/src/C1/Game/run.sh "$PWD/$1" -- "${@:2}"
