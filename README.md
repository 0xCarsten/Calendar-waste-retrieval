# Waste Calendar

A small Python utility to fetch, parse and export municipal waste collection schedules from PDF sources into CSV and iCalendar (ICS) formats.
The default configuration is german language. Feel free to add alternatives or extend functionality

Key features

- Download waste collection PDFs from configured URLs
- Extract collection dates and types using PDF table parsing
- Export results as `pdf` and `ics`

Quick start

1. Create a virtual environment and install dependencies (see `pyproject.toml`).
2. Configure the source URL(s) in according to the Pydantic Class DataSourceUrl:
   - url
   - additional params
3. Run the script:

   ```bash
   python main.py
   ```

Files of interest

- `main.py` — entrypoint
- `src/data_retrieval.py` — downloads and parses PDFs
- `src/calendar.py` — builds iCalendar output
- `waste_collection_dates.csv` / `waste_collection.ics` — example outputs
