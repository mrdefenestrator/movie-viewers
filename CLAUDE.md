# movie-viewers

A personal movie watchlist. The **Google Sheet is the source of truth** — add movies there and metadata is filled in automatically. `data.tsv` is a local snapshot.

## Google Sheet

The primary interface. To add a movie, type the title in the Name column of a new row. An Apps Script trigger fires on edit, calls the OMDB API, and fills in Year, Director, Genre, RT Critics, and Synopsis automatically. RT Audience score is not available via OMDB — fill it in manually.

## data.tsv

A local snapshot of the sheet. 8 tab-separated columns per row:

| Column | Description |
|---|---|
| Watched | `👀` if watched, empty if not |
| Name | Movie title |
| Year | Release year |
| Director | Director name |
| Genre | Genre(s), slash-separated |
| RT Critics | Rotten Tomatoes Tomatometer % |
| RT Audience | Rotten Tomatoes Audience Score % |
| Synopsis | Short plot summary (from OMDB) |

### Conventions
- Every row must have all 8 fields, even rows with unknown data (e.g. `???` as a placeholder for an unidentified movie)
- File must always end with a trailing newline

### Example row
```
👀	Gone Girl	2014	David Fincher	Psychological Thriller	88%	87%	The husband of a missing woman becomes the main suspect in her disappearance.
```

## Scripts

Run via mise (preferred) or directly with python3.

### Add a movie (local testing / one-off)
```bash
mise run add "Movie Title"
mise run add "Movie Title" 1999   # disambiguate by year
```

Fetches metadata and RT scores via the [OMDB API](https://www.omdbapi.com/) and appends a formatted row to `data.tsv`. Useful for local testing — prefer adding directly in the Google Sheet for normal use.

- API key is read from `.env` (already configured; never commit `.env`)
- RT critic score comes from OMDB; audience score is scraped from RT on a best-effort basis — fill in manually if blank
- Appends the row as unwatched (no 👀)

### Deploy Apps Script
```bash
mise run deploy
```

Pushes `script.gs` and `appsscript.json` to the Google Apps Script project. Run this after any changes to the trigger logic. Requires `client_secret.json` and `APPS_SCRIPT_ID` in `.env`. First run opens a browser for authorization.

### Validate
```bash
mise run validate
```

Checks that every row in `data.tsv` has exactly 8 fields and the file ends with a trailing newline. Exit code 0 if valid, 1 if issues are found.

## Configuration

All config lives in `.env` (never commit this file):

| Key | Description |
|---|---|
| `OMDB_API_KEY` | [OMDB API](https://www.omdbapi.com/) key for fetching movie metadata |
| `GOOGLE_SHEET_ID` | ID of the Google Sheet (from the sheet URL) |
| `APPS_SCRIPT_ID` | ID of the Apps Script project (from the script editor URL) |

The Apps Script trigger also requires `OMDB_API_KEY` set as a Script Property in the Apps Script project (Project Settings > Script Properties).
