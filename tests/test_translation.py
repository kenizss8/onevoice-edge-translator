from onevoice_edge_translator.adapters.translation import RuleBasedTranslator


def test_rule_based_translator_translates_known_vi_phrase() -> None:
    translator = RuleBasedTranslator()

    result = translator.translate(
        "Xin chào, tôi muốn đặt một ly cà phê.",
        source_language="vi",
        target_language="en",
    )

    assert result.text == "Hello, I would like to order a coffee."
    assert result.confidence == 0.98
    assert result.warnings == []


def test_rule_based_translator_reports_fallback() -> None:
    translator = RuleBasedTranslator()

    result = translator.translate(
        "Một câu chưa có trong phrasebook.",
        source_language="vi",
        target_language="en",
    )

    assert result.text.startswith("[untranslated:en]")
    assert result.confidence == 0.25
    assert result.warnings

