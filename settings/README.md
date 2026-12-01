# Claude Code settings baseline

`claude-code-settings.json` is a permissions baseline for Claude Code's user settings (`~/.claude/settings.json`). It denies the agent's file tools access to common credential stores, denies the usual spellings of risky commands, and asks before the agent edits its own configuration. Every rule is best-effort: see "What it can't stop".

## How to use it

1. Read every rule below. Remove any that break your normal work, and add paths for your own credential stores (for example your password manager's local data folder).
2. If you have no `~/.claude/settings.json`, copy the file there. If you have one, merge the `permissions` arrays by hand: don't overwrite your file.
3. Start a new session and run `/permissions` (or `claude doctor`) to confirm the rules loaded without errors.

## What the rules do

Path patterns starting with `//` are absolute, so `Read(//**/.env)` covers `.env` files anywhere on the machine, not only under the current project. `~/` patterns are relative to your home folder.

**deny** (refused, best-effort):
- Reads of SSH, GPG and cloud keys and tokens (`~/.ssh`, `~/.gnupg`, `~/.aws`, `~/.azure`, gcloud, kube, docker, gh, `.netrc`, git credentials, PyPI, npm, cargo, Terraform, rclone, Vault, PostgreSQL), Claude Code's own sign-in file, desktop keyrings and browser profiles.
- Reads of `.env` and `.envrc` files, password databases (`*.kdbx`), SSH private keys stored anywhere, and private key or certificate bundles (`*.pem`, `*.key`, `*.p12`, `*.pfx`). This also blocks reading public certificates stored as `.pem`; allow a specific path if you need one.
- Inline code one-liners (`python -c`, `perl -e`, `node -e`, `bash -c`, `sh -c` and similar). These are a common way to get around command rules. Write a script file instead, so it can be reviewed.
- The usual spellings of a force-push (`--force`, `-f`, `+branch`).

**ask** (prompt every time):
- Any push, any download (`curl`, `wget`), privilege changes (`sudo`, `su`, `chmod`, `chown`), any `rm`, services and cron, and package installs across common package managers.
- Edits to the agent's own configuration: settings, `~/.claude.json`, `.mcp.json`, hooks, skills, agents, commands, plugins, `CLAUDE.md` and `AGENTS.md`. A prompt injection that rewrites these files would otherwise outlive the session.

In the default permission mode, Claude Code already prompts for most commands not on an allow list, so the ask rules matter most when you also have allow rules, or use a mode such as auto mode, where unmatched commands go to a classifier instead of to you. An explicit ask rule still forces a prompt.

**disableBypassPermissionsMode** turns off `--dangerously-skip-permissions`. It does not turn off auto mode; Claude Code has a separate `disableAutoMode` setting if you want that too. Both are strongest in managed settings, where a user or project file can't override them.

## What it can't stop

- **Read and Edit rules don't cover every shell route.** In testing (see [lab-results-2026-12-01.md](lab-results-2026-12-01.md)), Claude Code also applied Read rules to simple shell reads such as `cat .env` and `cp .env copy.txt`. That was not tested for scripts, interpreters, editors or longer pipelines, and a rule only protects the names it matches, not the data inside. Keep real secrets out of reach (a password manager, not files in your home folder).
- **Bash rules match how a command is written.** Other spellings, wrappers, aliases, variables and new tools can avoid them (for example `rm -fr`, `git -C dir push`, a different interpreter version). Pipes such as `curl ... | bash` are not matched reliably on their own, which is why downloads are in `ask`.
- **It is not a sandbox.** For autonomous or long-running agents, run them in a VM or container you can snapshot and throw away, with no access to your real credentials.

Rule syntax and matching can change between Claude Code versions; re-run the lab after major upgrades. Check the current permissions docs if a rule doesn't appear in `/permissions`.
