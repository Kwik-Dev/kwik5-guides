---
title: The cloud
description: Credits, keys, what a refusal means, and the agent surface
order: 3
audience: author, agent
status: partly available — two tools are decided, not built
updated: 2026-11-13
---

# The cloud

The cloud does one thing the local install cannot guarantee: it always has a big GPU and it needs
nothing installed. Everything else — creating a project, writing pages, building the PSD, checking
assets, running the Simulator — is free and local (D2).

## Credits and keys

| | |
| --- | --- |
| 1 credit | **$0.10** |
| free tier | **30 credits, once per customer** (D16) — production only; the beta below has none |
| top-up | production: the credits page, once it is published. **Today the cloud is in beta** — see below |
| identity | your **licence key**, issued by Polar when you buy credits. There is no account and no password: the key bought the credits, so the key is the identity. You never need a Polar account, and you never log into this site to render |

### The cloud is in beta, and a key comes from a person

There is no public checkout open today. A key is issued when an operator admits you, so the first step
is asking for a **seat**:

- **Ask** at the [beta access page](https://kwiksher.com/cloud-sandbox/beta-signup/) — it explains the
  one step, which is an issue in the CLI's repository (`Beta access`), answered by hand.
- An invitation arrives with **its own endpoint**. The beta runs against a separate Worker and the
  Polar *sandbox*, so its key is not a production key and the two never validate each other.
- A beta seat is **100 credits, once**, bought with the Polar test card `4242 4242 4242 4242`. Nothing
  is charged, and nothing you make there exists in production.

Once you have a key, log in against the endpoint your invitation quotes:

```bash
kwik cloud login --endpoint https://kwik5-cloud-api-stage.kwiksher.workers.dev
```

That flag is not optional on the beta. Without it the client talks to the production Worker, which does
not know the sandbox organisation and answers `401 that key is not a licence key` — about a perfectly
good key. Setting `KWIK_CLOUD_URL` does the same thing for a whole shell, and `kwik cloud login`
without `--endpoint` keeps whatever endpoint is already stored.

### Putting the key in

You get the key with the credits you were granted or bought. It is one line of characters, and it is
the account — there is nothing else to register.

**Interactive, the normal case.** The prompt does not echo, so the key never appears on screen or in
your shell history:

```bash
kwik cloud login
# Licence key:            ← paste, then Enter. Nothing is displayed while you paste.
```

**From a file, or from the clipboard.** `--key-stdin` reads the key from stdin, which is what you want
in a script or when the key is already saved somewhere:

```bash
kwik cloud login --key-stdin < ~/Documents/kwik-licence-key.txt
pbpaste | kwik cloud login --key-stdin            # macOS: straight from the clipboard
```

**Then check it took.**

```bash
kwik cloud status         # endpoint, key fingerprint, last job — exit 3 if not signed in
kwik cloud credits        # balance and the price list
kwik doctor               # signed in? which endpoint? (offline — it reads the stored config only)
```

What is printed back is a **fingerprint**, never the key. That is why there is no
`kwik cloud login <key>` form: an argument lands in your shell history and in every process list on the
machine, and a key in either of those is a key to rotate.

### Where it is stored

One file, `cloud.json`, outside every project, mode **0600** — the file, not the directory:
`kwik` makes that directory with an ordinary `mkdir -p`, so the key is protected by its own mode only.

| OS | path |
| --- | --- |
| macOS | `~/Library/Application Support/kwik/cloud.json` |
| Linux | `~/.config/kwik/cloud.json` (or `$XDG_CONFIG_HOME/kwik/cloud.json`) |
| Windows | `~/.config/kwik/cloud.json` — the same rule; there is no `%AppData%` branch |

`KWIK_HOME` overrides that directory outright, which is what a CI job or a second profile wants.
`kwik cloud login` prints the path it wrote; `kwik cloud status` prints the endpoint and the key's
fingerprint, so a "which key is this machine using?" question is answered by the machine rather than
by memory.

It deliberately does **not** live in `.kwik/` inside a project: that directory is tracked
(`.kwik/project.json`) and a credential must never be one `git add -f` away from a repository.

### Replacing it, and signing out

```bash
kwik cloud login                 # writes the new key over the old one — atomic, old key not kept
kwik cloud status                # the fingerprint changes; that is how you confirm the swap
```

`kwik cloud logout` forgets it — the file is emptied and removed — or delete it by hand; either way
`kwik cloud status` then exits **3**.

```bash
kwik cloud logout                # the normal way
rm ~/.config/kwik/cloud.json     # the same thing by hand (Linux; see the table above)
```

### Keeping it safe

- **Treat it like an SSH private key.** It buys credits. Anyone holding it can spend them.
- **Never paste it into an issue, a chat, a log or a screenshot.** `kwik` prints a fingerprint
  precisely so that this is never necessary.
- **Exclude the file from backups and dotfile repositories** — Time Machine, `chezmoi`, `stow`,
  a synced Documents folder. A credential in a backup is a credential in someone else's backup.
- **One key per machine is not required, and one key per person is.** Logging in on a second machine
  with the same key is normal; sharing a key with a colleague is not.
- **If it leaks:** assume the credits are gone, re-issue the key from
  [the credits page](https://kwiksher.com/cloud/credits/), run `kwik cloud login` with the new one,
  and only then look at `kwik cloud credits` for the damage. Rotating first is what stops the drain.
- **Check the mode if you ever copy the file by hand:** `ls -l` must show `-rw-------`. A key in a
  world-readable file is already compromised; `chmod 600` it and rotate.

## Prices

The one table of features, local-vs-cloud and prices, is
[07 — What runs where](07-what-runs-where.md). The
cloud-specific rules are:

| | |
| --- | --- |
| unit | always the *tool's* unit, never GPU-seconds: images, started minutes, seconds of output, LoRAs |
| rounding | **always up** — a partial unit is a full unit, which is how every metered service works and what the CLI prints in advance |
| free tier | 30 credits once per customer (D16), not monthly and not per key |
| failure | a failed job releases the hold: you are not charged for an artifact you did not receive |
| settlement | the actual units × price, **clamped to the hold** — a worker reporting more than the estimate is an estimate bug, not a charge |

## What a refusal looks like

A refusal is a **decision, not an error to retry**:

```json
{ "error": "insufficient_credits",
  "message": "This job needs 2 credits; 0 available.",
  "credits_available": 0, "estimated_cost": 2,
  "top_up_url": "https://kwiksher.com/cloud/credits/", "retry_after": 0 }
```

HTTP `402`. Never `403`, never `500`. Over MCP the same body arrives as a **tool result** with
`isError: true` and HTTP 200, because that is where MCP puts "the tool ran and refused".

| status | meaning | what to do |
| --- | --- | --- |
| `400` | bad request — missing `Idempotency-Key`, unknown tool, bad unit, over a duration cap | fix the request; nothing was charged |
| `401` | missing or invalid licence key | `kwik cloud login` |
| `402` | not enough credits | read `estimated_cost` and `top_up_url`; do not loop |
| `404` | unknown job (or a job that belongs to another customer) | check the id |
| `409` | same `Idempotency-Key`, different body | use a new key for different work |
| `503` | no GPU capacity, or that tool has no worker yet | retry after `retry_after`; **the hold is already released** |

## Idempotency

Every submit needs an `Idempotency-Key`. The same key with the same body returns **the same job and
charges nothing** — that is what makes a retry safe. The same key with a *different* body is `409`,
not a silent replay, because those are different pieces of work.

Over MCP you never type a key: it is derived as `mcp:<sha256(name + arguments)>`, so a retried identical
call replays the same job instead of paying twice.

## Job states

```
reserved ──► queued ──► running ──► settled
    │           │           │
    └───────────┴───────────┴────► failed   (hold released, nothing charged)
```

A hold is real credits. It is released when the enqueue fails, when the job fails, and by the
reconciler when the API dies mid-flight — a cron pass every ten minutes that also cancels jobs still
queued after 20 minutes. **A job the runner reports as running is never cancelled by that timeout**:
the runner's own execution limit owns it.

## Agents: MCP and the skill file

| | |
| --- | --- |
| endpoint | `POST https://kwik5-cloud-api.kwiksher.workers.dev/mcp` (JSON-RPC: `initialize`, `tools/list`, `tools/call`) — the Worker's own hostname; there is no `api.kwiksher.com` record |
| auth | the same licence key as a bearer token |
| discovery | `GET /v1/tools.json` — machine-readable; `GET /v1/skill` — the Markdown an agent reads |
| local facade | **decided, not built** — `kwik mcp` over stdio would list the cloud tools and proxy them, so an agent sees one toolbox and does not need to know which tool is paid. There is no `mcp` command in the CLI today: [10 — Agents](10-agents.md) has the status, and the `kwik skill` file that exists instead |

Both discovery documents are **generated from one catalogue**, so neither can describe a tool that no
longer exists. A tool with no worker deployed must answer `tool_unavailable` with the hold released,
not a `500` — that is the current known defect: nothing throws it yet, so today an unsupported tool
would be enqueued to the render endpoint.

## What the cloud never receives

Only the scene, the cast registry, a size, and an output key or a pre-signed destination. Never your
manuscript, never the book tree, never a customer key. Logs carry `job_id`, units, timings and hashes —
**no prompt, no caption, no OCR text** (plan §6). Objects expire at 30 days; uploaded sources at 24
hours; your Cast LoRAs stay while the account is active and are deleted on request within 24 hours.
Your art is never used to train anything.
