# 010 — Name disambiguation + "Press & talks" on /about/

> Status: **done**
> Branch: `moacyrricardo/spec-010-name-disambiguation-press` · No Linear ticket.

## Context

The site brands the owner as **Moacyr Ricardo** (title, H1, bylines, `Person.name`). Older
third-party sources from the QuintoAndar years use the surname: the book *Da ideia ao bilhão*
(Daniel Bergamasco, Portfolio-Penguin, 2020, p. 30) says **Moacyr Pereira Neto** ("aluno da
Unicamp … virou head de engenharia"), and the SECOMP Unicamp 2020 opening session says
**Moacyr Pereira**. An AI search summary listed the two names as
possibly different people because nothing on the site connected them. Full name:
**Moacyr Ricardo Pereira Neto**.

## Decision

1. **Keep "Moacyr Ricardo" as the primary name** everywhere (brand, domain, handles).
2. **Mention it naturally, not as SEO bait.** The full name appears where it belongs: the
   site footer (`© iskeru · Moacyr Ricardo Pereira Neto`), the privacy page (who runs the
   site) and the profile photo's alt text. On /about/, a "Press & talks" / "Imprensa e
   palestras" section opens with one first-person line: at QuintoAndar I went by my surname
   (Moacyr Pereira, or Pereira Neto); today I go by Moacyr Ricardo.
3. **Press cards**, newest first (`PRESS` in `build.py`). Each card shows the outlet logo
   (`assets/press/<slug>.{svg,png,webp,jpg}` when present, otherwise the outlet name as a
   wordmark), the verbatim pt-BR quote where verified (the EN page adds a translation) or
   a short blurb, and the title, year and a link:
   - MIT Technology Review Brasil, "IAs made in Brazil" (2026-10-21), as "Moacyr Ricardo".
   - Pipeline (Valor Econômico), Strattum pre-seed (2026-06), as "Moacyr Ricardo".
   - *Da ideia ao bilhão*, p. 30 (2020-09-28), as "Moacyr Pereira Neto".
   - SECOMP 2020 — Abertura (YouTube), as "Moacyr Pereira".
4. **Structured data:** `Person` gains `alternateName` (full name, "Moacyr Pereira Neto", "Moacyr Pereira"),
   `givenName`/`additionalName`/`familyName` and `alumniOf` QuintoAndar on every page. On
   /about/ only, `subjectOf` lists the `PRESS` items as `NewsArticle`/`Book`/`VideoObject`,
   generated from the same data as the visible list.

## Out of scope (owner)

- Put the full name, or "a.k.a. Moacyr Pereira", on the LinkedIn and GitHub profiles (`sameAs`)
  so all three sources agree.

## Implementation notes

- Built as decided. The first pass used a plain list with a "Full name … Same person."
  intro; the owner found it machine-like, so it was reworked into cards with a natural
  intro and the full name placed in the footer and privacy page.
- **Logos not yet added:** fetching them from the outlets' sites was blocked in the
  build session. Drop files named by `slug` into `assets/press/` and they replace the
  wordmarks with no code change. Tests: `tests/test_name_disambiguation.py`.
- The book quote was transcribed from the owner's video of p. 30. It corrected an earlier
  search snippet that had abbreviated the name to "Moacyr Pereira", so "Moacyr Pereira Neto"
  is now also an `alternateName`.
- Verified against the sources: the MIT TR quote ("o CTO Moacyr Ricardo que passou pelo
  QuintoAndar") and the book's metadata (publisher page). **Not machine-verified:**
  Pipeline Valor refuses automated fetches. The headline comes from the URL, and the date
  (June 2026) and mention come from secondary coverage of the round. The SECOMP video
  description, which names "Moacyr Pereira" as a speaker, was seen only in a search snippet.
  The owner should confirm both.
