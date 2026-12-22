# 010 — Name disambiguation + "In the press" on /about/

> Status: **done**
> Branch: `moacyrricardo/spec-010-name-disambiguation-press` · No Linear ticket.

## Context

The site brands the owner as **Moacyr Ricardo** (title, H1, bylines, `Person.name`). Older
third-party sources from the QuintoAndar years cite **Moacyr Pereira**: the book *Da ideia ao
bilhão* (Daniel Bergamasco, Portfolio-Penguin, 2020, p. 30, "head de engenharia no QuintoAndar")
and the SECOMP Unicamp 2020 opening session. An AI search summary listed the two names as
possibly different people because nothing on the site connected them. Full name:
**Moacyr Ricardo Pereira Neto**.

## Decision

1. **Keep "Moacyr Ricardo" as the primary name** everywhere (brand, domain, handles).
2. **Visible statement on /about/** (EN + PT): a new "In the press" / "Na mídia" section whose
   intro gives the full name and says older sources use "Moacyr Pereira" and newer ones
   "Moacyr Ricardo".
3. **Linked mentions**, newest first, each with source, year, and the name form it cites
   (`PRESS` in `build.py`):
   - MIT Technology Review Brasil, "IAs made in Brazil" (2026-10-21), as "Moacyr Ricardo".
   - Pipeline (Valor Econômico), Strattum pre-seed (2026-06), as "Moacyr Ricardo".
   - *Da ideia ao bilhão*, p. 30 (2020-09-28), as "Moacyr Pereira".
   - SECOMP 2020 — Abertura (YouTube), as "Moacyr Pereira".
4. **Structured data:** `Person` gains `alternateName` (full name and "Moacyr Pereira"),
   `givenName`/`additionalName`/`familyName` and `alumniOf` QuintoAndar on every page. On
   /about/ only, `subjectOf` lists the `PRESS` items as `NewsArticle`/`Book`/`VideoObject`,
   generated from the same data as the visible list.

## Out of scope (owner)

- Put the full name, or "a.k.a. Moacyr Pereira", on the LinkedIn and GitHub profiles (`sameAs`)
  so all three sources agree.

## Implementation notes

- Built as decided. Tests: `tests/test_name_disambiguation.py`.
- Verified against the sources: the MIT TR quote ("o CTO Moacyr Ricardo que passou pelo
  QuintoAndar") and the book's metadata (publisher page). **Not machine-verified:**
  Pipeline Valor refuses automated fetches. The headline comes from the URL, and the date
  (June 2026) and mention come from secondary coverage of the round. The SECOMP video
  description, which names "Moacyr Pereira" as a speaker, was seen only in a search snippet.
  The owner should confirm both.
