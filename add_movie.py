#!/usr/bin/env python3
"""
Add a movie to data.tsv.

Usage: python3 add_movie.py "Movie Title" [year]

Requires OMDB_API_KEY environment variable.
Get a free key at https://www.omdbapi.com/apikey.aspx
Then: export OMDB_API_KEY=your_key
"""

import sys
import os
import json
import re
import urllib.request
import urllib.parse

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_FILE = os.path.join(SCRIPT_DIR, 'data.tsv')

# Load .env if present (stdlib only, no pip install needed)
_env_file = os.path.join(SCRIPT_DIR, '.env')
if os.path.exists(_env_file):
    with open(_env_file) as _f:
        for _line in _f:
            _line = _line.strip()
            if _line and not _line.startswith('#') and '=' in _line:
                _k, _v = _line.split('=', 1)
                os.environ.setdefault(_k.strip(), _v.strip())

OMDB_API_KEY = os.environ.get('OMDB_API_KEY', '')


def omdb_fetch(title, year=None):
    params = {'t': title, 'apikey': OMDB_API_KEY}
    if year:
        params['y'] = year
    url = 'http://www.omdbapi.com/?' + urllib.parse.urlencode(params)
    with urllib.request.urlopen(url, timeout=10) as r:
        data = json.loads(r.read())
    if data.get('Response') == 'False':
        raise SystemExit(f"Movie not found: {data.get('Error', 'Unknown error')}")
    return data


def rt_audience_score(title):
    """Best-effort RT audience score scrape. Returns '' on failure."""
    try:
        slug = re.sub(r'[^a-z0-9]+', '_', title.lower()).strip('_')
        url = f'https://www.rottentomatoes.com/m/{slug}'
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req, timeout=5) as r:
            html = r.read().decode('utf-8', errors='ignore')
        match = re.search(r'"audienceScore":\s*"(\d+)"', html)
        if not match:
            match = re.search(r'audienceScore["\s:]+(\d+)', html)
        return f'{match.group(1)}%' if match else ''
    except Exception:
        return ''


def main():
    if not OMDB_API_KEY:
        raise SystemExit(
            'Error: OMDB_API_KEY not set.\n'
            'Get a free key at https://www.omdbapi.com/apikey.aspx\n'
            'Then run: export OMDB_API_KEY=your_key'
        )

    if len(sys.argv) < 2:
        raise SystemExit(f'Usage: python3 {sys.argv[0]} "Movie Title" [year]')

    title = sys.argv[1]
    year = sys.argv[2] if len(sys.argv) > 2 else None

    print(f'Fetching data for "{title}"...')
    data = omdb_fetch(title, year)

    name = data['Title']
    year_out = data.get('Year', '').split('\u2013')[0].split('-')[0]  # trim ranges like 2010-2012
    director = data.get('Director', '').split(', ')[0]  # first director if multiple listed
    genre = data.get('Genre', '').replace(', ', '/')

    rt_critic = ''
    for rating in data.get('Ratings', []):
        if rating['Source'] == 'Rotten Tomatoes':
            rt_critic = rating['Value']

    rt_audience = rt_audience_score(name)
    synopsis = data.get('Plot', '')

    row = f'\t{name}\t{year_out}\t{director}\t{genre}\t{rt_critic}\t{rt_audience}\t{synopsis}\n'

    with open(DATA_FILE, 'a') as f:
        f.write(row)

    print(f'Added: {name} ({year_out})')
    print(f'  Director:    {director}')
    print(f'  Genre:       {genre}')
    print(f'  RT Critics:  {rt_critic or "(not found)"}')
    print(f'  RT Audience: {rt_audience or "(not found — fill in manually)"}')
    print(f'  Synopsis:    {synopsis or "(not found)"}')


if __name__ == '__main__':
    main()
