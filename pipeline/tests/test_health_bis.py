from datetime import date

from pipeline import bis, health


def dates(policy: str, cpi: str) -> dict[str, str]:
    out = {f"policy:{c}": policy for c in bis.COUNTRIES}
    out.update({f"cpi:{c}": cpi for c in bis.COUNTRIES})
    return out


def test_month_end():
    assert health.month_end("2026-09-01") == date(2026, 9, 30)
    assert health.month_end("2028-02-01") == date(2028, 2, 29)


def test_bis_age_counts_from_end_of_reference_month():
    # Caso real de 11/12/2026: Índia com taxa básica até set/26 (72 dias desde 30/09).
    last = dates("2026-11-01", "2026-10-01")
    last["policy:IN"] = "2026-09-01"
    assert health.check_bis(last, date(2026, 12, 11)) == []


def test_bis_flags_when_past_limit():
    last = dates("2026-11-01", "2026-10-01")
    last["policy:IN"] = "2026-08-01"  # 31/08 → 11/12 = 102 dias
    problems = health.check_bis(last, date(2026, 12, 11))
    assert problems == ["BIS policy:IN: último dado em 2026-08 (102 dias desde o fim do mês; limite 100)"]


def test_bis_flags_missing_country():
    last = dates("2026-11-01", "2026-10-01")
    del last["cpi:CL"]
    assert health.check_bis(last, date(2026, 12, 11)) == ["BIS cpi:CL: sem nenhum dado"]
