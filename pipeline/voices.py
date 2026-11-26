"""Stock ElevenLabs voices auditioned for this studio's brands, with the settings each one reads at. Shared by every
brand; the active brand chooses its default in brand.json `voice.default`."""
import json
from pathlib import Path

VOICES = {
    "alejandro": {"id": "sDh3eviBhiuHKi0MjTNq", "label": "Alejandro · corporate, Mexican",
                  "settings": {"stability": 0.5, "similarity_boost": 0.8, "speed": 0.95}},
    "lumina": {"id": "x5IDPSl4ZUbhosMmVFTk", "label": "Lumina · neutral, Colombian",
               "settings": {"stability": 0.5, "similarity_boost": 0.8, "speed": 1.0}},
    "santiago": {"id": "js7Ktj7UJCd7W0StVolw", "label": "Santiago Méndez Bravo · news presenter",
                 "settings": {"stability": 0.5, "similarity_boost": 0.8, "speed": 0.95}},
    # Auditioned 2026-10-23 at the user's request against Alejandro, on Alejandro's settings.
    "faraon": {"id": "8mBRP99B2Ng2QwsJMFQl", "label": "El Faraon · deep narrator, Latin American",
               "settings": {"stability": 0.5, "similarity_boost": 0.8, "speed": 0.95}},
    # Auditioned at a brand setup (2026-11-15): Castilian and one Latin American, upbeat social-media register.
    "davidmartin": {"id": "Nh2zY9kknu6z4pZy6FhD", "label": "David Martin · confident young Castilian",
                    "settings": {"stability": 0.5, "similarity_boost": 0.8, "speed": 1.0}},
    "gabrielblanco": {"id": "RwzBDEn5f6FIgpAjH9YN", "label": "Gabriel Blanco · energetic young Castilian",
                      "settings": {"stability": 0.5, "similarity_boost": 0.8, "speed": 1.0}},
    "rafan": {"id": "iJQjCIhyynnZMKT6NN3H", "label": "Rafa N · joyful, expressive Castilian",
              "settings": {"stability": 0.5, "similarity_boost": 0.8, "speed": 1.0}},
    "samadam": {"id": "18GZPpJvaVG53Nt3H52N", "label": "Sam Adam · energetic young Latin American",
                "settings": {"stability": 0.5, "similarity_boost": 0.8, "speed": 1.0}},
}
MODEL = "eleven_v4"
# Each brand picks its narrator in brand.json `voice.default` (brand-setup step 7); "faraon" was the original studio's
# pick and stays the fallback. A video keeps the voice it was recorded with (NAR-1).
_BRAND = json.loads((Path(__file__).resolve().parents[1] / "brand" / "brand.json").read_text(encoding="utf-8"))
DEFAULT_VOICE = _BRAND.get("voice", {}).get("default") or "faraon"
