---
title: Guides
description: The short path to a running book first — setup, a Fountain script, generated images, the Simulator — with the specs behind every step after it
---

<!-- Mirrors the "Start here" section of docs/guides/README.md; keep the two in step. -->

## Start here — six shots to a running book

Everything below is reference. This is the shortest path through it, and **an agent can take all six
shots**: `kwik skill install` drops a `SKILL.md` in your agent's skill directory, so the agent already
knows the pipeline, the prices and the gates before you ask it for anything. You write one file; the
agent runs the rest and tells you what each step cost.

1. **Fetch the CLI** — the one thing you download yourself:

   ```bash
   curl -fsSL https://raw.githubusercontent.com/Kwik-Dev/kwik5-CLI/main/install.sh | sh
   ```

   → `kwik` in `/usr/local/bin`, and the script prints `kwik version` when it is done. It reads
   `uname` and pulls `kwik_<version>_<os>_<arch>.tar.gz` from GitHub Releases, so it wants
   macOS or Linux — on Windows run the Linux build in WSL. `KWIK_VERSION=0.2.5` pins a release;
   `KWIK_INSTALL_DIR=~/.local/bin` avoids `sudo` when `/usr/local/bin` is not writable.

2. **Hand the agent the contract** — `kwik skill install --for claude`, or `--for pi`, `codex`,
   `cursor`.

   → `SKILL.md` and `tools.json` in that agent's skill directory, written from the binary: no
   network, no key.

3. **Create the project** — `kwik new my-book && cd my-book`

   → the template, the Kwik plugin modules for your platform, `.kwik/project.json`.

4. **Write the source** — `book.fountain`, one scene per page, cast as `@tags`
   ([the format below](#4--the-fountain-scene)).

   → the **only** file a human edits. Everything else is generated from it.

5. **Generate the images** — the four `kwik script run` chains, [in order](#5--the-four-chains-in-this-order).

   → `page.psd` per page, art at 1920 × 1280, and the whole `Solar2D/App/<book>/` tree.

6. **Run it** — `kwik asset check && kwik run`

   → the book, open in the Solar2D Simulator.

### 4 — the Fountain scene

```fountain
INT. COTTAGE - NIGHT

@ellie sets the lantern on the sill and looks out at @meadow.
```

`@ellie` and `@meadow` are the cast. A tag must resolve to a cast member's `subject_id` — that is what
loads the character's LoRA — and a render **refuses** a tag it cannot resolve rather than inventing a
character, because that refusal is free and a wrong picture is not.

### 5 — the four chains, in this order

```bash
kwik script run fountain2pages      # book.fountain → Photoshop/<book>/<page>/page.{model.md,layers.yaml,audios.yaml}
kwik script run create_layered_psd  # → page.psd + png/          (the only PSD writer in the set)
kwik script run layers2lua          # → Solar2D/<book>/ models, components, assets
kwik script run render_pages --all  # → the art, 1920 × 1280, on the local GPU (free) or the cloud (2 cr/page)
```

`render_pages` is the only step that can cost money, and it prints the price and asks before it spends.
No GPU of your own? `--dry-run` shows exactly what it would ask for and charges nothing.

After editing the Fountain, re-run `kwik script run fountain2pages --check`: it writes nothing and exits
1 when the generated tree no longer matches the source, which is how you notice drift before it ships.

### Then the reference pages

| you are | read |
| a person doing one page by hand, with the price of every step | [02 — Your first page](02-first-book.md) |
| an agent generating art and video | [11 — Assets](11-assets.md) |
| setting an agent up | [10 — Agents](10-agents.md) |
| making a project or a page another way | [09 — New project, new page](09-new-project-and-pages.md) |
