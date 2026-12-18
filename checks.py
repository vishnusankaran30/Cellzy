"""Data quality checks and fixes. No Streamlit code here, so it is easy to test."""
import io
import re
from datetime import datetime

import pandas as pd

EMAIL_RE = re.compile(r"^[\w.+-]+@[A-Za-z0-9-]+(\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,}$")
# Indian mobile: 10 digits starting 6-9, with an optional +91 / 91 / 0 prefix
PHONE_RE = re.compile(r"^(\+?91|0)?[6-9]\d{9}$")
# Day comes before month, as written in India
DATE_FORMATS = ["%Y-%m-%d", "%d/%m/%Y", "%d-%m-%Y", "%d.%m.%Y", "%Y/%m/%d",
                "%d %b %Y", "%d %B %Y", "%d-%b-%Y"]


def load_file(name: str, data: bytes) -> pd.DataFrame:
    """Read CSV or Excel. Everything stays text, so 007 does not become 7."""
    if name.lower().endswith(".xlsx"):
        return pd.read_excel(io.BytesIO(data), dtype=str)
    try:
        return pd.read_csv(io.BytesIO(data), dtype=str, encoding="utf-8-sig")
    except UnicodeDecodeError:
        return pd.read_csv(io.BytesIO(data), dtype=str, encoding="cp1252")


def trim(df: pd.DataFrame) -> pd.DataFrame:
    """Remove outer spaces. Cells with only spaces become missing."""
    return df.apply(lambda col: col.map(
        lambda v: (v.strip() or None) if isinstance(v, str) else v))


def find_columns(df: pd.DataFrame, *words: str) -> list:
    return [c for c in df.columns if any(w in str(c).lower() for w in words)]


def email_columns(df):
    return find_columns(df, "email", "e-mail")


def phone_columns(df):
    return find_columns(df, "phone", "mobile")


def date_columns(df):
    return [c for c in df.columns
            if re.search(r"(^|[^a-z])(date|dob)([^a-z]|$)", str(c).lower())]


def valid_phone(value: str) -> bool:
    return bool(PHONE_RE.match(re.sub(r"[\s()-]", "", value)))


def to_iso_date(value):
    if not isinstance(value, str):
        return value
    for fmt in DATE_FORMATS:
        try:
            return datetime.strptime(value.strip(), fmt).strftime("%Y-%m-%d")
        except ValueError:
            continue
    return value  # unknown format: leave it alone


def _invalid(df, columns, is_valid) -> pd.Series:
    bad = pd.Series(False, index=df.index)
    for c in columns:
        bad |= df[c].map(lambda v: isinstance(v, str) and not is_valid(v)).astype(bool)
    return bad


def find_issues(df: pd.DataFrame) -> dict:
    """Return {issue name: True/False for each row}."""
    t = trim(df)
    spaces = pd.Series(False, index=df.index)
    for c in df.columns:
        spaces |= df[c].map(lambda v: isinstance(v, str) and v != v.strip()).astype(bool)
    return {
        "Duplicate rows": t.duplicated(),
        "Missing values": t.isna().any(axis=1),
        "Invalid emails": _invalid(t, email_columns(t), lambda v: bool(EMAIL_RE.match(v))),
        "Invalid phones": _invalid(t, phone_columns(t), valid_phone),
        "Extra spaces": spaces,
    }


def health_score(issues: dict) -> int:
    """Percentage of rows that have no issue at all."""
    bad = pd.DataFrame(issues).any(axis=1)
    return int((~bad).sum() * 100 // len(bad)) if len(bad) else 0


def column_stats(df: pd.DataFrame) -> pd.DataFrame:
    t = trim(df)
    rows = []
    for c in t.columns:
        values = t[c].dropna()
        numbers = pd.to_numeric(values, errors="coerce")
        numeric = len(values) > 0 and numbers.notna().all() and c not in phone_columns(t)
        rows.append({
            "Column": str(c),
            "Type": "number" if numeric else "text",
            "Missing": int(t[c].isna().sum()),
            "Unique": int(values.nunique()),
            "Min": f"{numbers.min():g}" if numeric else "-",
            "Max": f"{numbers.max():g}" if numeric else "-",
            "Average": f"{numbers.mean():.2f}" if numeric else "-",
        })
    return pd.DataFrame(rows)


def clean(df, spaces=True, duplicates=True, dates=True, drop_missing=False):
    keep = ~trim(df).duplicated() if duplicates else pd.Series(True, index=df.index)
    if drop_missing:
        keep &= trim(df).notna().all(axis=1)
    out = trim(df) if spaces else df.copy()
    if dates:
        for c in date_columns(out):
            out[c] = out[c].map(to_iso_date)
    return out[keep].reset_index(drop=True)


def cell_map(df: pd.DataFrame, max_rows: int = 12, max_cols: int = 8):
    """Return (column names, rows of [kind, text]) for the 3D board."""
    emails, phones = set(email_columns(df)), set(phone_columns(df))
    duplicate = trim(df).duplicated().tolist()
    part = df.iloc[:max_rows, :max_cols]

    def kind(col, value, is_duplicate):
        if not isinstance(value, str) or not value.strip():
            return "missing"
        text = value.strip()
        if col in emails and not EMAIL_RE.match(text):
            return "invalid"
        if col in phones and not valid_phone(text):
            return "invalid"
        if is_duplicate:
            return "duplicate"
        return "spaces" if value != text else "ok"

    rows = []
    for i, values in enumerate(part.itertuples(index=False, name=None)):
        row = []
        for col, value in zip(part.columns, values):
            k = kind(col, value, duplicate[i])
            row.append([k, "" if k == "missing" else value.strip()[:80]])
        rows.append(row)
    return [str(c) for c in part.columns], rows
