# Skill and tool vetting — LifeOS and Herdr — 2026-11-30

Status: Final · reviewed 2026-11-30 · Method: skill-vetting skill. Targeted review, not a line-by-line read: LifeOS has about 4,300 files and Herdr about 3,100. I read the installer, settings, permissions, hook wiring, network endpoints and update paths, which is where the risk sits.

## 1. LifeOS (danielmiessler/LifeOS)

- **Source:** https://github.com/danielmiessler/LifeOS @ `94bd8f25a2d4375f7e98be17b3a87acee3691be5` (2026-11-18). MIT. Rolling release, and only the latest release is supported.
- **Verdict: Reject install. Adopt ideas only. Risk: High as a whole-harness install.**

### Concerns (VERIFIED in the files)
1. **It pre-trusts actions inside Claude Code's auto-mode safety classifier.** `LifeOS/install/settings.system.json` → `autoMode.allow` contains plain-language rules such as "Running bun, bunx, git, curl, wrangler, and standard CLI tools is safe in this trusted workspace". It also says that editing settings.json, CLAUDE.md, the system prompt, hooks and skills is trusted when asked in conversation: "the conversation context IS the authorization." That pre-approves exactly what a prompt injection would aim for, which is to change the agent's own rules and hooks. That conflicts with a least-privilege setup where the agent never edits its own rules without review.
2. **settings.json gets regenerated on every session.** A SessionStart hook runs `MergeSettings.ts`, which rebuilds `~/.claude/settings.json` from a system file plus a user file. Hand-made settings stop being the source of truth.
3. **Large code surface on every turn.** `hooks/hooks.json` wires about 50 TypeScript hooks (run by bun) into UserPromptSubmit, every PostToolUse, Stop, SessionStart and SessionEnd. That's a lot of third-party code running on each prompt and each tool call.
4. **Broad allowlist.** `chmod`, `cp`, `mv`, `ln`, `git commit`/`git pull`, `Edit(~/.claude/**)`, `Edit(~/Projects/**)`, `CronCreate`, `RemoteTrigger` and `WebFetch` all run without a prompt.
5. **Unpinned by default.** `install.sh` resolves the latest release at run time. It optionally installs bun via `curl https://bun.sh/install | bash`. GitHub publishes no upstream checksum for the tarball, and the script says so honestly.
6. **Local daemon.** Hooks post to `http://localhost:31337/hooks/*` (the Pulse service). It's local only, but it's another long-running process.

### What it does well (VERIFIED)
- The deny list blocks reading SSH private keys, `~/.aws/credentials`, GPG private keys and `.env`. It also blocks `curl|bash`, `rm -rf ~`, force-push to main and `python -c`.
- The installer resolves the tag to a commit SHA before downloading, rejects odd tag characters, prints the SHA256, and supports `LIFEOS_EXPECTED_SHA256`. SECURITY.md is thoughtful.

### Ideas worth taking (as rewritten versions, not copied code)
- **USER/system separation:** the personal layer lives in a private store and the public layer is generated. That's the model this repo follows: generic public copies, with personal rules kept elsewhere.
- **Release-time leak gates:** identity, secret and private-path scans that block a publish on any hit.
- **Deny-list entries** (now in this repo's `settings/claude-code-settings.json`): SSH, GPG and AWS key reads, `.env` reads, and `python -c` / `perl -e` one-liners.
- **Deterministic hooks over prose rules.** Same idea as this repo's retro skill.

## 2. Herdr (ogulcancelik/herdr, also herdrdev/herdr)

- **Source:** https://github.com/ogulcancelik/herdr @ `e8d7d9705a7a2c89cef4dd42079379f05685af87` (2026-11-20). Apache-2.0. Rust.
- **Verdict: Adopt with changes (optional tool). Risk: Low to Medium.**

### Findings (VERIFIED in the source)
- **No network listener.** The API uses a Unix socket created with mode 0600, owner only (`src/server/socket_paths.rs`). Remote use goes over SSH.
- **Update check:** it fetches `https://herdr.dev/latest.json` but waits for an explicit install. The update tarball is checked against a SHA256 from that same manifest, which is not a signature.
- **Detection manifests auto-download by default** from `https://herdr.dev/agent-detection/index.toml`. These are screen-matching rules, not code, but they're content that changes after review.
- **The Claude integration modifies the Claude Code setup.** `herdr integration install claude` writes a hook script into `~/.claude/hooks/` and edits `~/.claude/settings.json` (`src/integration/targets.rs`). It's optional; detection works without it.
- No telemetry found in the terminal app source.

### Required changes if installed
1. Install a pinned release binary (or the Nix flake), verify its SHA256, and don't run the `curl | sh` installer.
2. In the config, set `[update] version_check = false` and `manifest_check = false`, so only reviewed content runs.
3. Skip `herdr integration install claude` at first. If it's wanted later, read the hook asset before installing, and re-vet it after any upgrade.
