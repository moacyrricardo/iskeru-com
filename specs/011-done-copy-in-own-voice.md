# 011 — Home and about copy in the owner's own voice

> Status: **done**
> Branch: `moacyrricardo/spec-011-copy-in-own-voice` · No Linear ticket.

## Context

The owner found several pages "generic text/editorial speaking". The headline, intro and section
subtitle lines on the home and about pages carried no facts ("Digital products that simplify
everyday life", "no noise, no clutter", "clean domains", "flexible formats"). The home page also
said "we" while saying "iskeru is me". The about page claimed "18 years", which is stale: the
first job, an internship at Dextra, was in Dec 2006.

## Decision

1. **Write in Portuguese first, in the first person**, then adapt to English rather than
   translating. Match the register of the owner's posts: direct, with "pra" in pt-BR.
2. **Use only facts the owner supplied:** his LinkedIn (roles and dates, education, the
   pre-QuintoAndar companies, the "few listings a month to thousands of visits a week" line,
   the "gets things done… then in a better way" motto) and the book's p. 30 story.
3. **Home:** new hero headline and intro, "Os produtos" / "The products", a shorter iskeru
   section and a first-person contact line.
4. **About:**
   - The intro now says "20 years" and the meta description was updated to match.
   - "Experience" opens with an intro paragraph and the motto.
   - The timeline has four entries: Advisory (2024–now); QuintoAndar with the six-role
     progression (new optional `steps` list); Before QuintoAndar (CFlex · Veridis · AsGa ·
     Dextra, newest first); Education (Unicamp · COTUCA).
   - The architecture capability and "How I can help" intro are rewritten with concrete
     content.
5. **Left out on purpose:** Lia TAX, the "Moa" nickname, the stealth co-founder and Strattum
   stints. Search-facing titles and the footer tagline are unchanged, as are the fractional CTO
   and custom development pages.

## Implementation notes

- Built as a sample and previewed locally by the owner. The owner then rewrote the "Before
  QuintoAndar" entry in their own words, describing what each job taught him, newest first.
- `timeline_item()` now accepts per-language `org` and optional `steps`. The CSS fix
  (`.tl-body` flex + `p:not(.tl-role)`) keeps the description muted and the period aligned
  when steps follow it.
- The unused `bg_*` strings are still in `T`; removing them would be separate cleanup.
