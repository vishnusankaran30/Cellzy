# Cellzy

*Cell + cozy: friendly data cleaning, one cell at a time.*

Upload a CSV or Excel file, see its data problems, fix them, and download a clean copy.

![Cellzy screenshot](screenshot.png)

**Live demo:** add your Streamlit link here

## Features

- 3D board: each cell is a tile. An empty slot is a missing value, a red tile is an invalid value
- Finds duplicate rows, missing values, invalid emails, invalid Indian mobile numbers and extra spaces
- Health score: the percentage of rows that have no issue
- Statistics for each column
- Fixes: trim spaces, remove duplicates, change dates to `YYYY-MM-DD`, remove incomplete rows
- Shows the score before and after the fixes
- English and Tamil
- Sample data, so you can try it without a file

## Run it

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Test it

```bash
pip install pytest
pytest
```

## Design decisions

- **All values are read as text.** Otherwise pandas turns an ID such as `007` into `7`.
- **Checks are separate from the UI.** `checks.py` has no Streamlit code, so it can be tested alone.
- **File text is escaped before it goes into the 3D board.** A cell that contains HTML or script cannot run.
- **Invalid emails and phones are reported, not changed.** The app cannot know the correct value.

## Limits

- The 3D board shows the first 12 rows and 8 columns. The checks use the whole file.
- Email, phone and date columns are found by their column names.
- Dates such as `03/04/2026` are read day first.

## Fonts

Outfit and Noto Sans Tamil, under the SIL Open Font License (see `static`).

## Built with

Python, pandas, Streamlit, Three.js
