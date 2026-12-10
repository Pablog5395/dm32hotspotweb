#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
command -v python3 >/dev/null || { echo 'Instala Python 3.10 o posterior.' >&2; exit 1; }
python3 -m pip install --user -r requirements.txt
mkdir -p "${XDG_CONFIG_HOME:-$HOME/.config}/dm32-hotspot-web/profiles"
chmod 700 "${XDG_CONFIG_HOME:-$HOME/.config}/dm32-hotspot-web"
echo 'Dependencias instaladas. Configura el ejecutable MMDVMHost desde la aplicación.'
