from __future__ import annotations

import importlib.util
import re
from typing import Protocol

from onevoice_edge_translator.schemas import TranslationResult


class TranslationAdapter(Protocol):
    name: str

    def translate(self, text: str, *, source_language: str, target_language: str) -> TranslationResult:
        ...


class RuleBasedTranslator:
    """Deterministic Week 1 translation baseline.

    The real project will add Argos/Marian/NLLB adapters, but a deterministic
    adapter is valuable for tests, demos, and evaluation fixtures.
    """

    name = "rule_based_translation_baseline"

    _phrasebook = {
        ("vi", "en"): {
            "xin chào": "Hello.",
            "xin chào, tôi muốn đặt một ly cà phê": "Hello, I would like to order a coffee.",
            "tôi muốn đặt một ly cà phê": "I would like to order a coffee.",
            "tôi cần đi đến sân bay": "I need to go to the airport.",
            "cuộc họp bắt đầu lúc chín giờ": "The meeting starts at nine o'clock.",
        },
        ("en", "vi"): {
            "hello": "Xin chào.",
            "hello, i would like to order a coffee": "Xin chào, tôi muốn đặt một ly cà phê.",
            "i would like to order a coffee": "Tôi muốn đặt một ly cà phê.",
            "i need to go to the airport": "Tôi cần đi đến sân bay.",
            "the meeting starts at nine o'clock": "Cuộc họp bắt đầu lúc chín giờ.",
        },
        ("en", "es"): {
            "hello": "Hola.",
            "i would like to order a coffee": "Me gustaría pedir un café.",
            "i need to go to the airport": "Necesito ir al aeropuerto.",
        },
        ("en", "fr"): {
            "hello": "Bonjour.",
            "i would like to order a coffee": "Je voudrais commander un café.",
            "i need to go to the airport": "Je dois aller à l'aéroport.",
        },
    }

    def translate(self, text: str, *, source_language: str, target_language: str) -> TranslationResult:
        normalized = _normalize(text)
        phrasebook = self._phrasebook.get((source_language, target_language), {})
        translated = phrasebook.get(normalized)
        warnings: list[str] = []
        confidence = 0.98

        if not translated:
            translated = f"[untranslated:{target_language}] {text.strip()}"
            confidence = 0.25
            warnings.append(
                "No deterministic phrasebook match. Week 4 will add an offline neural translation adapter."
            )

        return TranslationResult(
            text=translated,
            source_language=source_language,
            target_language=target_language,
            engine=self.name,
            confidence=confidence,
            warnings=warnings,
        )


class ArgosTranslateAdapter:
    """Optional offline neural translation adapter.

    Argos packages must be installed separately for each language pair. The
    adapter reports a clear fallback-style result if the package exists but the
    requested pair is missing.
    """

    name = "argos_translate_offline"

    @staticmethod
    def is_available() -> bool:
        try:
            return importlib.util.find_spec("argostranslate.translate") is not None
        except ModuleNotFoundError:
            return False

    def __init__(self) -> None:
        if not self.is_available():
            raise RuntimeError("argostranslate is not installed.")

    def translate(self, text: str, *, source_language: str, target_language: str) -> TranslationResult:
        import argostranslate.translate

        try:
            translated = argostranslate.translate.translate(text, source_language, target_language)
        except Exception as exc:  # pragma: no cover - depends on optional model packages.
            return TranslationResult(
                text=f"[untranslated:{target_language}] {text.strip()}",
                source_language=source_language,
                target_language=target_language,
                engine=self.name,
                confidence=0.1,
                warnings=[f"Argos Translate could not translate this pair: {exc}"],
            )

        confidence = 0.85 if translated.strip() and translated.strip() != text.strip() else 0.35
        warnings = []
        if confidence < 0.5:
            warnings.append("Argos returned text similar to the source; the language pair may not be installed.")
        return TranslationResult(
            text=translated,
            source_language=source_language,
            target_language=target_language,
            engine=self.name,
            confidence=confidence,
            warnings=warnings,
        )


def _normalize(text: str) -> str:
    lowered = text.casefold().strip()
    lowered = re.sub(r"[.!?]+$", "", lowered)
    lowered = re.sub(r"\s+", " ", lowered)
    return lowered
