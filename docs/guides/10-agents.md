---
title: "Agents: the skill file, and no MCP"
description: What an AI agent gets from kwik today — a bundled SKILL.md and JSON output, no MCP server — shown with pi as the worked example, plus what the toolchain asks that an agent must never answer
order: 10
audience: agent, author
updated: 2026-12-03
---

An agent drives `kwik` the same way you do: it runs the binary. There is no daemon, no socket, no
plugin API. What it gets beyond a terminal is a **skill file**, **`--json`** on most commands, and
**exit codes that mean one thing each** — and what it does *not* get is an MCP server, which is worth
saying plainly because "Kwik Cloud has an MCP endpoint" is true and "`kwik` is an MCP server" is not.

| what | status |
| --- | --- |
| `kwik skill print` / `install` / `update` | **Available** — run against the CLI's own binary to write this page |
| the project template's own skill, `kwik-book-builder` | **Available** — `kwik new` clones it with the project; putting it where an agent looks is one `cp` |
| `kwik mcp` — a stdio facade over the cloud tools | **Decided, not built** — there is no `mcp` command in the CLI |
| `POST /mcp` on the cloud Worker | the API's own endpoint ([03 — The cloud](03-cloud.md)), not `kwik`'s; nothing in the CLI proxies it |
| an MCP server for the local backend | **Available, and it is Guaardvark's** — `python -m backend.mcp http` on `127.0.0.1:8788/mcp`, not a `kwik` command |

## `kwik skill` — three subcommands

```
kwik skill print                       # the bundled SKILL.md, to stdout
kwik skill install [--for AGENT] [--dir PATH] [--json]
kwik skill update  [--force] [--json]  # compare with GET /v1/skill, then write
```

| `--for` | the directory it writes |
| --- | --- |
| `claude` (default) | `~/.claude/skills/kwik5/` |
| `codex` | `~/.codex/skills/kwik5/` |
| `pi` | `~/.pi/agent/skills/kwik5/` |
| `cursor` | `~/.cursor/rules/kwik5/` |

`--dir PATH` overrides the table outright, which is what a project-local skills directory or a test
wants. `install` writes **two** files, not one:

| file | what it is |
| --- | --- |
| `SKILL.md` | the Markdown an agent reads: what costs money, the job shape, what a refusal means, an end-to-end example, and the rules |
| `tools.json` | the same cloud catalogue, machine-readable — so an agent that wants to price or diff a call does not parse prose |

Both come **bundled inside the binary**, so `install` works with no network and no key. `update` is the
other direction: it fetches `GET /v1/skill` from the endpoint you are configured against (an
unauthenticated read is allowed — the document is public) and compares. It will not clobber edits:

| exit | meaning |
| --- | --- |
| **0** | written, or already identical |
| **3** | the installed copy differs from the service's and carries local edits — review it, then `--force` |
| **4** | could not reach the endpoint; the bundled copy still works |
| **5** | `GET /v1/skill` returned a non-200 |
| **10** | the bundled resource is missing from the binary — a build problem, not a machine problem |

The two copies are kept deliberately: the bundled one matches *your binary's* version and the served
one matches *the deployed API*, and `--json` reports both comparisons without writing anything.

## pi: one command, then ask in English

```bash
kwik skill install --for pi --json
# {"dir":"/Users/you/.pi/agent/skills/kwik5",
#  "installed":"/Users/you/.pi/agent/skills/kwik5/SKILL.md","source":"bundled"}
```

pi scans its skill directories at startup — `~/.pi/agent/skills/`, `~/.agents/skills/`, and a project's
`.agents/skills/` — and tells the model each skill's name and description. The body is read only when a
task matches that description, so there is nothing to switch on: **restart the session** and the next
request about a render, credits or a video clip arrives with the contract already in hand.

```text
> what will a page render cost, and can I retry it if the network drops?
  → 2 credits for cast_render; the submit needs an Idempotency-Key, and a retry
    with the same key returns the same job and costs nothing.
```

```text
> render page p3 of my-book — Ellie in the meadow
  kwik book set my-book p3 --tags ellie,meadow --action "@ellie walks through @meadow."
  kwik cloud render --scene .kwik/scenes/my-book/p3.json --book my-book --page p3
  kwik cloud wait <job_id> --download .kwik/out
```

That second one is the whole loop, and the skill is why the agent prices before it spends and stops at
a 402 instead of retrying it.

**Per project instead of per user:** `kwik skill install --for pi --dir .agents/skills/kwik5` — pi reads
a project's `.agents/skills/` too, so the skill travels with the repository and nobody has to install it
twice.

## Claude Code: the same file, its own directory

```bash
kwik skill install --for claude --json
# {"dir":"/Users/you/.claude/skills/kwik5",
#  "installed":"/Users/you/.claude/skills/kwik5/SKILL.md","source":"bundled"}
```

Claude Code reads personal skills from `~/.claude/skills/` and project skills from `.claude/skills/`,
which is the only difference from the pi install — both get `SKILL.md` and `tools.json`, and both are
routed by the same description. For a project-local copy:

```bash
cd my-book
kwik skill install --for claude --dir .claude/skills/kwik5
claude
> narrate page p3 from its caption, and tell me the cost before you start
```

The two flags that matter when this goes wrong: `--dir PATH` overrides the table outright, and
`kwik skill install` is safe to re-run — it overwrites `SKILL.md` and `tools.json` and touches nothing
else in that directory.

## The template ships a skill too

`kwik new` clones `kwik5-project-template`, which carries its own `SKILL.md` at the project root —
`kwik-book-builder`, and it is about building rather than billing: the four book variants, the page
contracts (1920 × 1280 pages, 1280 × 720 video, chroma `#00B140`), the `kwik script run` pipeline, the
traps that cost hours, and what "done" means. An agent does not scan a repository root, so put it where
yours looks:

```bash
mkdir -p .agents/skills/kwik5-book-builder
cp SKILL.md .agents/skills/kwik5-book-builder/          # pi; use .claude/skills/… for Claude Code
```

Two skills, two jobs: `kwik5` answers "what will this cost and how do I not waste a credit";
`kwik5-book-builder` answers "which variant is this page, and why is it blank".

## What the skill actually tells an agent

Not a command reference — the four things an agent gets wrong without them:

- **What costs money**, per tool, and that local work is free. `cast_render` 2 credits an image,
  `tts_speak` and `music_bed` 1 a started minute, `video_clip` 5 a second, `cast_train` 40; a ten-page
  book is about 290.
- **`Idempotency-Key` is required on a submit** — a retry with the same key returns the same job and
  costs nothing. That sentence is why an agent can safely retry a network failure.
- **A 402 is a decision, not an error**: read `credits_available` and `top_up_url` and stop. Over MCP
  the same body arrives as a tool result with `isError: true` and HTTP 200, so an agent that only
  reads status codes would loop.
- **The loop itself** — `kwik new`, `kwik book set`, `kwik cloud render`, `kwik cloud wait --download`,
  `kwik asset check`, `kwik run` — plus the rule that a licence key never goes on a command line; `kwik
  cloud login` prompts and stores it `0600`.

## The toolchain is the one place an agent must not answer for you

Every other `kwik` command takes flags and returns. `kwik setup` **asks questions**, and its answers
can install software into a venv or run a package manager. An agent should never sit in that menu:

| the agent should | not |
| --- | --- |
| `kwik setup --tools=print` — every install command, nothing run | pipe answers into the menu |
| `kwik setup --json` — the same decisions as a document | guess that `--native` does the backend (it is ignored today) |
| `KWIK_NO_DOWNLOADS=1` (or `--tools=skip`) on a locked-down machine — means skip | run a root-needing block it printed (`apt`, `dnf`, `pacman`) |
| `kwik doctor --json` → `tools[]` for what is actually on the machine | treat a present-but-wrong tool as present (a theora-less ffmpeg is `wrong`) |
| hand the printed block to the human | retry an install that failed with exit 8 |

`stdin` at EOF skips rather than hanging, so a headless `kwik setup` fails safe — but the printed block
is the interface: an agent that reports "run this, then `kwik doctor` will see it" is doing the job
correctly. The probes, plans and exit codes are written down in the reference manual's
[The toolchain kwik setup asks about](https://kwiksher.com/cloud-sandbox/reference/oss/toolchain/).

## Where the MCP story actually lives

Three surfaces, none of them a `kwik` command:

| surface | what it serves | how an agent reaches it |
| --- | --- | --- |
| the cloud Worker | the four paid tools, over JSON-RPC (`initialize`, `tools/list`, `tools/call`) | `POST https://kwik5-cloud-api.kwiksher.workers.dev/mcp`, licence key as bearer — see [03 — The cloud](03-cloud.md) |
| the cloud Worker, discovery | the catalogue and the skill as documents | `GET /v1/tools.json`, `GET /v1/skill` — diff these against the bundled copies instead of parsing Markdown |
| Guaardvark | the local backend: generation jobs, models, the media pipeline | its own server, `python -m backend.mcp http` → `127.0.0.1:8788/mcp`, documented by the project |

What the local MCP actually produces — images and clips, and where they land — is
[11 — Assets](11-assets.md).

`kwik mcp` is designed (one stdio toolbox over the cloud tools, so an agent does not need to know which
tool is paid) and **not built**. Until it is, an agent that wants the cloud calls connects to the Worker
directly with the licence key, and an agent that wants local generation connects to Guaardvark's MCP —
`kwik` is the pipeline in between, driven by bash.
