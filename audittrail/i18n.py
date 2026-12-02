
import json
from pathlib import Path

LOCALES_DIR = Path(__file__).resolve().parent.parent / "locales"

SUPPORTED_LANGUAGES = ("en", "hi", "gu")


def load_translations(language="en"):
    """Load translations for the selected language."""

    if language not in SUPPORTED_LANGUAGES:
        language = "en"

    file_path = LOCALES_DIR / f"{language}.json"

    if not file_path.exists():
        raise FileNotFoundError(
            f"Translation file not found: {file_path}"
        )

    with file_path.open("r", encoding="utf-8") as file:
        return json.load(file)


def message_for(key, language="en"):
    """Return a translated message."""

    translations = load_translations(language)

    if key not in translations:
        raise KeyError(f"Missing translation key: {key}")

    return translations[key]
