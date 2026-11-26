#!/bin/zsh
# Asks for the API keys without echoing them and writes them into .env. Never prints a key.
#   zsh pipeline/set_keys.sh
cd "$(dirname "$0")/.." || exit 1
[[ -f .env ]] || cp .env.example .env
read -s "K1?Clave ElevenLabs (pega y Enter; no se verá nada): "; echo
read -s "K2?Clave fal.ai (pega y Enter; no se verá nada): "; echo
K1="${K1//[[:space:]]/}"; K2="${K2//[[:space:]]/}"
[[ -n "$K1" ]] && sed -i '' -e "s|^ELEVEN_LABS=.*|ELEVEN_LABS=${K1//|/\\|}|" .env
[[ -n "$K2" ]] && sed -i '' -e "s|^FAL_AI=.*|FAL_AI=${K2//|/\\|}|" .env
unset K1 K2
chmod 600 .env
echo "Claves guardadas en .env. Vuelve al chat y dile a Claude que las compruebe."
