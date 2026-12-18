"""Tamil text for the screen. File words such as row, column and CSV stay in English."""
import re

TEXT = {
    "Clean your data, cell by cell": "உன் data-வை cell cell-ஆக சுத்தம் செய்",
    "Upload a CSV or Excel file. See what is wrong with it, fix it, and download a clean copy.":
        "ஒரு CSV அல்லது Excel file-ஐ upload செய். என்ன தவறு என்று பார், சரி செய், சுத்தமான file-ஐ download செய்.",
    "Your file": "உன் file",
    "Try sample data": "Sample data-வை முயற்சி செய்",
    "Your file is processed in memory. This app does not save it.": "உன் file memory-ல் மட்டும் இருக்கும். இந்த app அதை சேமிக்காது.",
    "This file could not be read. Check that it is a valid CSV or Excel file.":
        "இந்த file-ஐ படிக்க முடியவில்லை. இது சரியான CSV அல்லது Excel file-ஆ என்று பார்.",
    "This file has no data rows.": "இந்த file-ல் data rows இல்லை.",
    "Drag to turn it. Point at a tile to read it.": "திருப்ப drag செய். முழு மதிப்பை படிக்க ஒரு tile மேல் mouse-ஐ வை.",
    "Health score": "Health score",
    "The percentage of rows that have no issue.": "பிரச்சனை இல்லாத rows-ன் சதவீதம்.",
    "Rows affected by each issue": "ஒவ்வொரு பிரச்சனையும் எத்தனை rows-ல் உள்ளது",
    "Duplicate rows": "இரட்டை rows",
    "Missing values": "காலி இடங்கள்",
    "Invalid emails": "தவறான emails",
    "Invalid phones": "தவறான phones",
    "Extra spaces": "அதிக இடைவெளி",
    "Empty slot: missing": "காலி இடம்: மதிப்பு இல்லை",
    "Invalid": "தவறு",
    "Duplicate": "இரட்டை",
    "Problem rows": "பிரச்சனை உள்ள rows",
    "Column statistics": "Column விவரங்கள்",
    "Fix and download": "சரி செய்து download",
    "Issue": "பிரச்சனை",
    "Rows": "Rows",
    "No issues found": "பிரச்சனை எதுவும் இல்லை",
    "Data row": "Row எண்",
    "Trim extra spaces": "அதிக இடைவெளியை நீக்கு",
    "Remove duplicate rows": "இரட்டை rows-ஐ நீக்கு",
    "Change dates to YYYY-MM-DD": "Dates-ஐ YYYY-MM-DD ஆக மாற்று",
    "03/04/2026 is read as 3 April 2026 (day first).": "03/04/2026 என்பது 3 April 2026 (நாள் முதலில்).",
    "Remove rows with missing values": "காலியான மதிப்பு உள்ள rows-ஐ நீக்கு",
    "Rows after fixes": "சரி செய்த பின் rows",
    "Score after fixes": "சரி செய்த பின் score",
    "Invalid emails and phones are not changed, because the app cannot know the correct value.":
        "தவறான emails, phone எண்கள் மாற்றப்படாது, ஏனெனில் சரியான மதிப்பு app-க்கு தெரியாது.",
    "Download cleaned CSV": "சுத்தமான CSV-ஐ download செய்",
    "Column": "Column", "Type": "வகை", "Missing": "காலி", "Unique": "தனித்தவை", "Min": "சிறியது", "Max": "பெரியது",
    "Average": "சராசரி", "number": "எண்", "text": "எழுத்து",
}
PATTERNS = [(re.compile(a), b) for a, b in [
    (r"^First ([\d,]+) of ([\d,]+) rows, first (\d+) of (\d+) columns\.$", r"\2 rows-ல் முதல் \1, \4 columns-ல் முதல் \3."),
    (r"^Showing the first 500 of ([\d,]+) rows\.$", r"\1 rows-ல் முதல் 500 மட்டும்."),
]]


def tr(text: str, lang: str) -> str:
    """Return the Tamil text, or the English text when there is no translation."""
    if lang != "ta" or text in TEXT:
        return TEXT[text] if lang == "ta" else text
    for pattern, new in PATTERNS:
        if pattern.match(text):
            return pattern.sub(new, text)
    return text
