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

No usage, performance or ranking data of any kind; no build dates. Records are in id / URL
order, so the order means nothing.

## Security model

- This repo holds only the public catalog, the site builder and the skill. The data is
  exported field by field from an explicit list; nothing else is copied.
- `check.py` allows only the keys it lists, at every level, links only to Wix's public
  hosts, and no e-mail addresses or decimal numbers. Anything else fails. Run it before
  every commit and in CI. `build.py` runs it first and scans the site it writes the same way.

## Not decided yet

- License (needs Wix legal).
- Whether to show templates in a "most successful first" order. Today: no.

## Inspirarium skill

`skills/inspirarium/SKILL.md` is a skill for Claude (copy the folder to `~/.claude/skills/` or a project's
`.claude/skills/`). `integrations/cursor-inspirarium.mdc` goes in `.cursor/rules/`; the Codex text in
`integrations/codex-AGENTS-snippet.md` goes in `AGENTS.md`. All three carry the same steps. `data/index.json`
is rebuilt by `build.py` (one row per template).
