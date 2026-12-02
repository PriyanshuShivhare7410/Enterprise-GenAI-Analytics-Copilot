from src.rag import format_rag_answer


def test_latex_fraction_is_rendered_as_plain_text():
    raw = (
        r"[latex]\text{Workforce Absence Rate} = "
        r"\frac{\text{absent rows}}{\text{all attendance rows}} \times 100[/latex]"
    )
    result = format_rag_answer(raw)

    assert "Workforce Absence Rate" in result
    assert "(absent rows) / (all attendance rows)" in result
    assert "× 100" in result
    assert r"\frac" not in result
    assert "[latex]" not in result


def test_sla_comparison_symbols_are_readable():
    raw = r"An SLA breach occurs when resolution_hours \gt sla_hours."
    result = format_rag_answer(raw)
    assert "resolution_hours > sla_hours" in result


def test_plain_text_answer_is_preserved():
    raw = "Absence rate = absent attendance rows divided by all attendance rows times 100."
    assert format_rag_answer(raw) == raw
