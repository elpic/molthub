# molthub-status (OpenCode)

A TUI plugin that announces molthub skill use:

```text
molthub v0.10.2
Using molthub medium-post — 0 active, 3 probation · updated 2026-12-08
```

## What it does

- Listens for `session.skill.activated`.
- Treats **every** folder under `<pack>/skills` and `~/.molthub-local/skills` as a
  molthub skill. There is no hardcoded list; a new skill appears without a plugin
  change.
- Reads the rule counts and `updated` date from the store cache (gist) or the
  file store. If the cache is missing, it says `rules loaded` instead of
  guessing.
- Shows the pack version from `git describe --tags`, so an old checkout is
  visible.

## What it does not do

- It does not read the gist, write rules, or enforce the learning loop.
- It cannot prove a rule was written. It makes the loaded state visible and the
  stale date obvious; `scripts/status.py`, `molthub eval`, and the nightly behavior
  run do the checking.

## Install

The installer links this directory to
`~/.config/opencode/plugins/molthub-status` when OpenCode is enabled and the
destination is free. If a real directory already exists there, it is left alone
so a local copy is never clobbered; compare it with this directory and merge.

Reload OpenCode after installing (`opencode reload`).
