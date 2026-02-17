# movie-viewers

A personal movie watchlist backed by a Google Sheet. Add a movie title to the sheet and an Apps Script trigger automatically fills in the year, director, genre, RT critic score, and synopsis via the OMDB API.

## How it works

1. Type a movie title in the Name column of the Google Sheet
2. An Apps Script trigger fires, calls OMDB, and fills in the remaining fields
3. If the wrong version is fetched, correct the Year cell — the trigger re-fetches using name + year as a disambiguator
4. RT audience score is filled in manually

`data.tsv` is a local snapshot of the sheet. `script.gs` contains the trigger logic and is deployed to Apps Script via `mise run deploy`.

## Setup

1. Clone the repo and install [mise](https://mise.jdx.dev/)
2. Run `mise install` to install uv and Python
3. Create a `.env` file with:
   ```
   OMDB_API_KEY=your_key        # free at omdbapi.com/apikey.aspx
   GOOGLE_SHEET_ID=your_sheet_id
   APPS_SCRIPT_ID=your_script_id
   ```
4. Set up a Google Cloud project with the Sheets API and Apps Script API enabled, and add an OAuth Desktop client — save the credentials as `client_secret.json`
5. Run `mise run deploy` to push the trigger to Apps Script (opens a browser for auth on first run)
6. In the Apps Script editor, add `OMDB_API_KEY` as a Script Property (Project Settings > Script Properties)
7. Add installable triggers for `onEdit` and `onOpen` in the Apps Script editor

## Commands

```bash
mise run add "Movie Title"   # fetch metadata and append to data.tsv (local testing)
mise run validate            # check data.tsv structure
mise run deploy              # push script.gs to Apps Script
```
