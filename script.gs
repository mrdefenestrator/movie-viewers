// Columns (1-indexed)
var COL_WATCHED  = 1;
var COL_NAME     = 2;
var COL_YEAR     = 3;
var COL_DIRECTOR = 4;
var COL_GENRE    = 5;
var COL_RT_CRIT  = 6;
var COL_RT_AUD   = 7;
var COL_SYNOPSIS = 8;

function onOpen() {
  SpreadsheetApp.getUi()
    .createMenu('Movies')
    .addItem('Enrich missing rows', 'enrichMissingRows')
    .addToUi();
}

function onEdit(e) {
  var range = e.range;
  var firstRow = range.getRow();
  var lastRow = range.getLastRow();
  var col = range.getColumn();

  if (lastRow <= 1) return; // skip header

  var sheet = e.source.getActiveSheet();

  if (col === COL_NAME) {
    for (var row = Math.max(firstRow, 2); row <= lastRow; row++) {
      var name = sheet.getRange(row, COL_NAME).getValue().toString().trim();
      if (!name) continue;

      // Only enrich if Year is still empty
      var year = sheet.getRange(row, COL_YEAR).getValue();
      if (year) continue;

      enrichRow(sheet, row, name, null);
    }

  } else if (col === COL_YEAR) {
    for (var row = Math.max(firstRow, 2); row <= lastRow; row++) {
      var name = sheet.getRange(row, COL_NAME).getValue().toString().trim();
      if (!name) continue;

      // Re-enrich with the updated year as disambiguator
      var year = sheet.getRange(row, COL_YEAR).getValue().toString().trim();
      if (!year) continue;

      enrichRow(sheet, row, name, year);
    }
  }
}

function enrichMissingRows() {
  var sheet = SpreadsheetApp.getActiveSpreadsheet().getActiveSheet();
  var lastRow = sheet.getLastRow();
  var enriched = 0;

  for (var row = 2; row <= lastRow; row++) {
    var name = sheet.getRange(row, COL_NAME).getValue().toString().trim();
    if (!name || name === '???') continue;

    var year = sheet.getRange(row, COL_YEAR).getValue();
    if (year) continue; // already enriched

    enrichRow(sheet, row, name, null);
    enriched++;
  }

  SpreadsheetApp.getUi().alert('Done. Enriched ' + enriched + ' row(s).');
}

function enrichRow(sheet, row, name, year) {
  var apiKey = PropertiesService.getScriptProperties().getProperty('OMDB_API_KEY');
  if (!apiKey) {
    SpreadsheetApp.getUi().alert('OMDB_API_KEY not set. Add it in Project Settings > Script Properties.');
    return;
  }

  var url = 'https://www.omdbapi.com/?t=' + encodeURIComponent(name) + '&apikey=' + apiKey;
  if (year) url += '&y=' + encodeURIComponent(year);

  var response = UrlFetchApp.fetch(url, { muteHttpExceptions: true });
  var data = JSON.parse(response.getContentText());

  if (data.Response === 'False') return;

  var yearOut  = data.Year     ? data.Year.split('\u2013')[0].split('-')[0] : '';
  var director = data.Director ? data.Director.split(', ')[0] : '';
  var genre    = data.Genre    ? data.Genre.replace(/, /g, '/') : '';
  var synopsis = data.Plot     || '';

  var rtCritic = '';
  if (data.Ratings) {
    for (var i = 0; i < data.Ratings.length; i++) {
      if (data.Ratings[i].Source === 'Rotten Tomatoes') {
        rtCritic = data.Ratings[i].Value;
        break;
      }
    }
  }

  sheet.getRange(row, COL_YEAR).setValue(yearOut);
  sheet.getRange(row, COL_DIRECTOR).setValue(director);
  sheet.getRange(row, COL_GENRE).setValue(genre);
  sheet.getRange(row, COL_RT_CRIT).setValue(rtCritic);
  sheet.getRange(row, COL_SYNOPSIS).setValue(synopsis);
}
