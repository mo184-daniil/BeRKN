@AGENTS.md

## Claude Code only

- **Agents** in `agents/`: `rkn-auditor` (stages 0–1 and 5, read-only; writes no files — returns the report as text,
  the main session writes it: a subagent is sometimes denied writing reports), `rkn-fixer` (code for approved
  items), `rkn-docs` (document drafts; if writing is denied, returns the text). The agents are thin: role, permissions,
  model and the path to the stage skill. They do not duplicate knowledge.
- **Models:** all `inherit`. Stage 5 is the same `rkn-auditor` with `model: sonnet` at call time: only the fixed
  items are checked, using ready-made commands. The reasoning is in a comment inside each agent.
- **Plugin:** repo root = plugin root, `.claude-plugin/plugin.json` and `.claude-plugin/marketplace.json`
  (source `"./"`). The plugin command is `/berkn:berkn`; with manual install — `/berkn`.
- Claude Code substitutes `${CLAUDE_PLUGIN_ROOT}` (only in this form, in curly braces) into the text of skills and
  agents on load. The Bash environment has no such variable — commands need the already substituted path. With manual
  install it is not substituted, so everywhere there is a fallback search order (`.claude/berkn/knowledge/` etc.) and a
  Glob over the plugin cache: `<папка настроек>/plugins/cache/berkn/berkn/<версия>/`. Do not write the variable itself
  in the fallback path text: it gets substituted there too.
- Skill frontmatter has only `name` and `description` (so that Codex and Cursor read it); agents have `name`,
  `description`, `tools`, `model`, `color`.
