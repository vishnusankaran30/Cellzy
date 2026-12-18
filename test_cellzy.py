import pandas as pd

import board3d
import checks


def test_leading_zeros_are_kept():
    df = checks.load_file("a.csv", b"code\n007\n")
    assert df.loc[0, "code"] == "007"


def test_non_utf8_file_is_read():
    df = checks.load_file("a.csv", "name\nJos\u00e9\n".encode("cp1252"))
    assert df.loc[0, "name"] == "Jos\u00e9"


def test_duplicates_ignore_extra_spaces():
    df = pd.DataFrame({"name": ["Ravi", " Ravi "]})
    assert checks.find_issues(df)["Duplicate rows"].tolist() == [False, True]


def test_invalid_email_and_phone():
    df = pd.DataFrame({"email": ["a@b.com", "a@b", None],
                       "phone": ["+91 98765 43210", "12345", "09876543210"]})
    issues = checks.find_issues(df)
    assert issues["Invalid emails"].tolist() == [False, True, False]
    assert issues["Invalid phones"].tolist() == [False, True, False]


def test_dates_are_day_first_and_unknown_is_unchanged():
    assert checks.to_iso_date("03/04/2026") == "2026-04-03"
    assert checks.to_iso_date("2026-04-03") == "2026-04-03"
    assert checks.to_iso_date("next week") == "next week"


def test_score_is_percentage_of_clean_rows():
    df = pd.DataFrame({"name": ["A", "B", "C", None]})
    assert checks.health_score(checks.find_issues(df)) == 75


def test_clean_removes_duplicates_and_spaces():
    df = pd.DataFrame({"name": [" A", "A", "B"], "join_date": ["01/02/2026"] * 3})
    out = checks.clean(df)
    assert out["name"].tolist() == ["A", "B"]
    assert out["join_date"].tolist() == ["2026-02-01"] * 2


def test_clean_can_drop_missing():
    df = pd.DataFrame({"name": ["A", "  "]})
    assert len(checks.clean(df, drop_missing=True)) == 1


def test_cell_map_names_each_problem():
    df = pd.DataFrame({"name": ["A", " B", None, "A"],
                       "email": ["a@b.com", "bad", "c@d.com", "a@b.com"]})
    _, rows = checks.cell_map(df)
    assert [[kind for kind, _ in row] for row in rows] == [
        ["ok", "ok"], ["spaces", "invalid"], ["missing", "ok"], ["duplicate", "duplicate"]]


def test_board_escapes_html_from_the_file():
    html = board3d.build_html(["name"], [[["ok", "</script><script>alert(1)</script>"]]])
    assert "alert(1)</script>" not in html


def test_every_text_on_the_screen_has_tamil():
    import re
    from pathlib import Path

    import tamil

    source = Path(__file__).with_name("app.py").read_text(encoding="utf-8")
    used = re.findall(r"""\bt\((["'])(.+?)\1\)""", source)
    assert len(used) > 25
    assert [text for _, text in used if text not in tamil.TEXT] == []
    assert set(checks.find_issues(pd.DataFrame({"a": ["x"]}))) <= set(tamil.TEXT)


def test_tamil_font_is_added_only_when_needed():
    plain = board3d.build_html(["name"], [[["ok", "Arun"]]])
    assert len(board3d.build_html(["name"], [[["ok", "அருண்"]]])) > len(plain) + 50_000
    assert "தவறு" in board3d.build_html(["name"], [[["ok", "Arun"]]], "ta")
