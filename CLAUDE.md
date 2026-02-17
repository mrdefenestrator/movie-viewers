# movie-viewers

A personal movie watchlist maintained as a TSV file.

## data.tsv

### Structure
8 tab-separated columns per row:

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
- When adding a new movie, look up the RT scores rather than guessing

### Example row
```
👀	Gone Girl	2014	David Fincher	Psychological Thriller	88%	87%	The husband of a missing woman becomes the main suspect in her disappearance.
```

## Scripts

Run via mise (preferred) or directly with python3.

### Add a movie
```bash
mise run add "Movie Title"
mise run add "Movie Title" 1999   # disambiguate by year
```

Fetches metadata and RT scores via the [OMDB API](https://www.omdbapi.com/) and appends a formatted row to `data.tsv`.

- API key is read from `.env` (already configured; never commit `.env`)
- RT critic score comes from OMDB; audience score is scraped from RT on a best-effort basis — fill in manually if blank
- Appends the row as unwatched (no 👀)

### Validate
```bash
mise run validate
```

Checks that every row has exactly 8 fields and the file ends with a trailing newline. Exit code 0 if valid, 1 if issues are found.
