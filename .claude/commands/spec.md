---
description: Show or set the active feature spec under specs/<NNN-slug>/
---

Arguments: `$ARGUMENTS`

Resolve the active spec using the order documented in CLAUDE.md under "Active Specification" (explicit override → git branch match → single-directory discovery). Behavior depends on `$ARGUMENTS`:

- **No arguments**: Determine and report the currently active spec.
  1. If `.claude/state/active-spec` exists, that is the active spec (explicit override).
  2. Otherwise, run `git branch --show-current` and check for a `specs/` directory whose name matches, or is a prefix/suffix of, the branch name.
  3. Otherwise, list directories under `specs/`. If exactly one exists, that is the active spec. If zero or multiple exist, there is no unambiguous active spec — list the candidates and ask the user to pick one or run `/spec use <name>`.
  Once resolved, print the spec directory name and, if `plan.md` exists inside it, summarize its key points relevant to ongoing work.

- **`use <name>`**: Find the directory under `specs/` whose name equals or starts with `<name>` (case-insensitive substring match is fine if there's exactly one hit). If exactly one match is found, create `.claude/state/` if needed and write the matched directory name (nothing else) to `.claude/state/active-spec`, then confirm which spec is now active. If there is no match or more than one match, list the close candidates under `specs/` and ask the user to disambiguate — do not guess.

- **`clear`**: If `.claude/state/active-spec` exists, delete it and confirm the override was cleared (resolution now falls back to git branch match / directory discovery). If it doesn't exist, say there was no override set.

After resolving or changing the active spec, if its `plan.md` exists, read it for feature-specific technologies, structure, and shell commands relevant to the current task — do not hardcode any spec name in CLAUDE.md or elsewhere; this command is the only place that should read/write `.claude/state/active-spec`.
