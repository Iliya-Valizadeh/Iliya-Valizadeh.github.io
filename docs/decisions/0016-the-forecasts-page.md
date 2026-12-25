# 0016: One page with every public forecast <!-- not-a-claim -->

Date: 2026-12-24. Status: accepted.

## Context

Four of my projects post a forecast before the official number comes out. Each project
keeps its own list of forecasts and misses. A reader had to open four repos to see them.

ADR 0002 says a number on the site must sit behind a placeholder and be listed in that
project's `CLAIMS.md`. A forecast list grows every month, and the daily one grows every
weekday. Copying each new row into `CLAIMS.md` by hand would be slow and easy to get wrong.

## Options

1. Add a placeholder and a `CLAIMS.md` row for every forecast.
2. Link to the four lists and show no numbers.
3. Read the forecast files straight from the repos when the site is built.

## Decision

Option 3. `scripts/forecasts.py` reads the files each project writes when it posts or
checks a forecast. It keeps a list of every number it prints.
`scripts/check_numbers.py` accepts only those numbers and the ones ADR 0002 allows, so a
typed number still fails the build. The commit of each repo goes into `sources.json`.

The page shows the first forecast posted for a month, never a later one. It shows the
simple method next to mine where the project saves it, also when the simple method did
better.

## What this costs

The site has no daily run (ADR 0014). <!-- not-a-claim --> The page is as fresh as the last deploy, so the
daily market risk part gives the date it was read. After a real number comes out, I run
the Pages workflow by hand.
