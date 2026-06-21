from __future__ import annotations


SUPPORTED_LANGUAGES = {
    "en": "English",
    "vi": "Vietnamese",
    "es": "Spanish",
    "fr": "French",
    "ja": "Japanese",
}

DEFAULT_LANGUAGE_PAIRS = [
    ("vi", "en"),
    ("en", "vi"),
    ("en", "es"),
    ("en", "fr"),
]


def language_name(code: str) -> str:
    return SUPPORTED_LANGUAGES.get(code, code)


def validate_language_pair(source: str, target: str) -> None:
    if source not in SUPPORTED_LANGUAGES:
        raise ValueError(f"Unsupported source language: {source}")
    if target not in SUPPORTED_LANGUAGES:
        raise ValueError(f"Unsupported target language: {target}")
    if source == target:
        raise ValueError("Source and target languages must be different.")

