# Claude Code settings baseline

`claude-code-settings.json` is a permissions baseline for Claude Code's user settings (`~/.claude/settings.json`). It blocks the agent's file tools from reading common credential stores, asks before risky commands, and stops the agent from quietly editing its own rules.

## How to use it

1. Read every rule below. Remove any that break your normal work, and add paths for your own credential stores (for example your password manager's local data folder).
2. If you have no `~/.claude/settings.json`, copy the file there. If you have one, merge the `permissions` arrays by hand: don't overwrite your file.
3. Start a new session and run `/permissions` to confirm the rules loaded.

## What the rules do

**deny** (never allowed):
- Reads of SSH, GPG and cloud keys and tokens (`~/.ssh`, `~/.gnupg`, `~/.aws`, `~/.azure`, gcloud, kube, docker, gh, `.netrc`, git credentials, PyPI and npm tokens).
- Reads of `.env` files and private key or certificate bundles (`*.pem`, `*.key`, `*.p12`, `*.pfx`). This also blocks reading public certificates stored as `.pem`; allow a specific path if you need one.
- Inline interpreter one-liners (`python -c`, `perl -e`, `ruby -e`, `node -e`). These are a common way to get around command rules. Write a script file instead, so it can be reviewed.
- Force-pushes.

**ask** (prompt every time):
- Any push, any download (`curl`, `wget`), privilege changes (`sudo`, `su`, `chmod`, `chown`), recursive deletes, services and cron, and package installs.
- Edits to the agent's own configuration: settings, hooks, skills, `CLAUDE.md` and `AGENTS.md`. A prompt injection that rewrites these files would otherwise outlive the session.

**disableBypassPermissionsMode** turns off `--dangerously-skip-permissions`, so no session can skip all prompts.

## What it can't stop

- **Read rules cover Claude Code's file tools, not every shell command.** A `cat` or a script can still read a denied path. Treat Bash rules as best-effort and keep real secrets out of reach (a password manager, not files in your home folder).
- **Bash rules match command prefixes.** Wrappers, aliases and variables can avoid them. That's why one-liners are denied and downloads are in `ask`: pipes such as `curl ... | bash` are not matched reliably on their own.
- **It is not a sandbox.** For autonomous or long-running agents, run them in a VM or container you can snapshot and throw away, with no access to your real credentials.

Rule syntax can change between Claude Code versions. Check the current permissions docs if a rule doesn't appear in `/permissions`.
