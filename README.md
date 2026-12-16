# Inspirations for Headless Sites

A public, read-only catalog for AI models and site builders: Wix Harmony templates and reference
websites, described by design traits only (colors, fonts, layout, mood, voice, content blocks).

`data/catalog.json` is the whole product so far. No app yet.

## What is in it

- `templates`: Wix Harmony templates. Id, name, public gallery and demo links, public thumbnail,
  business type, industries, style words, hero heading, design traits, fonts, colors.
- `benchmarks`, `cells`: always empty. Third-party websites are not part of this catalog (Wix templates only).
- `groups`: the industry grouping used to find a fit.

## What is deliberately not in it

No usage, performance, conversion, demand or ranking data of any kind; no user sites; no
internal analysis; no build dates. Records are in id / URL order, so the order means nothing.

## Security model

- This repo never holds pipeline code or internal data. `data/catalog.json` is written by an
  export that lives in the internal repo and copies an explicit list of fields, one by one.
  A new internal field is not exported until someone adds it to that list.
- The export checks the written file (unknown keys, forbidden words, e-mail addresses,
  non-public hosts, any decimal number) and refuses to write on a failure.
- `check.py` here repeats the check with no access to the internal repo. Run it before every
  commit and in CI.

## Not decided yet

- License (needs Wix legal).
- Whether to show templates in a "most successful first" order. Today: no.

## Inspirarium skill

`skills/inspirarium/SKILL.md` is a skill for Claude (copy the folder to `~/.claude/skills/` or a project's
`.claude/skills/`). `integrations/cursor-inspirarium.mdc` goes in `.cursor/rules/`; the Codex text in
`integrations/codex-AGENTS-snippet.md` goes in `AGENTS.md`. All three carry the same steps. `data/index.json`
is rebuilt by `build.py` (one row per template).
