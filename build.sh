#!/usr/bin/env bash
set -euo pipefail
if [[ $# -eq 2 && $1 =~ ^--(station|labs)$ ]]; then
    set -- "$1" "$(realpath "$2")"
fi
cd "$(dirname "$0")"
export KENSHI_PATH="${KENSHI_PATH:-$HOME/.local/share/Steam/steamapps/common/Kenshi}"
export DOTNET_ROOT="${BUILD_DOTNET_ROOT:-/usr/lib64/dotnet}"
export DOTNET_CLI_TELEMETRY_OPTOUT=1 DOTNET_NOLOGO=1
"$DOTNET_ROOT/dotnet" build tools/Build.csproj -c Release -v:q --disable-build-servers
"$DOTNET_ROOT/dotnet" tools/bin/Release/net11.0/Build.dll "$@"
