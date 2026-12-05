---
title: New project, new page
description: Four ways to create a project and add a page — the CLI, the Photoshop exporter, the Kwik editor, or three files by hand — and which to use when
order: 9
audience: author, designer, agent
updated: 2026-12-01
---

A Kwik page is three files and one line in a list. Every way of making one ends there, and knowing
which of the four writes what is what keeps them from arguing with each other:

| approach | you have | it writes | status |
| --- | --- | --- | --- |
| **`kwik` CLI** | a terminal | the project, the book, the page skeleton | **available** |
| **Kwik exporter** (Photoshop) | a PSD per page | the page's images and Lua, into the book folder | **available** |
| **Kwik editor** (Simulator) | a running project | a new page, or a copy of one | **available** |
| **by hand** | an editor | whatever you type | never blocked |

## What a page is, before any tool

```text
Solar2D/App/<book>/<page>.lua                        the page's scene: which layers, in what order
Solar2D/App/<book>/components/<page>/layers/<l>.lua  one file per layer
Solar2D/App/<book>/index.lua                         the list that names the book's pages
```

`index.lua` is load-bearing: a page file that is not listed there does not exist as far as the book
is concerned. `kwik page` and the editor's page table both read it, and both flag a page that is on
disk but not in the list.

## 1. The `kwik` CLI — no Photoshop, no Simulator, no account

```bash
kwik new my-book                     # the project: template, modules, exporter .ccx, manifest
cd my-book
kwik book new my-book p1 p2 p3       # the book and its first pages (default layer: bg)
kwik page add my-book p4             # later pages; the book is created if it is missing
kwik book                            # what exists, and whether index.lua agrees
```

`kwik new` needs no key and installs nothing from the network except the template and the Kwik modules;
the Solar2D Simulator is a separate download (see [01 — Install](01-install.md)).

What `kwik book new my-book p1` leaves on disk, measured rather than remembered — this is the whole
of it:

```text
Solar2D/App/my-book/index.lua
Solar2D/App/my-book/p1.lua
Solar2D/App/my-book/components/p1/layers/bg.lua
Solar2D/App/my-book/assets/model.lua
```

Use it when the page is going to be authored in code or by an agent, or as the starting point before
a PSD exists. `kwik page add --layer <file> --class <name>` is the same verb with a real layer.

## 2. The Kwik exporter — a PSD is the page

With the project already made, the Photoshop side is the authoring path for anything with art:

1. **Name the PSD after the page.** `p4.psd` publishes page `p4`; the filename *is* the page name.
2. In the panel, **Solar2D Project → select `App/<book>`** — the folder the exporter writes into.
3. **Publish** with code and images ticked. The exporter writes the page's Lua, exports the PNGs into
   `assets/images/<page>/`, and rewrites `index.lua` so the page is listed.

The dialog's options are worth reading before the first click: publishing code and publishing images
are separate switches, and a Publish that only exports images leaves the Lua from the last publish in
place. If Photoshop's PNG export is broken (a known UXP bug), the code publishes and the images do
not — check one page before publishing twenty.

This is the only approach where the **layer structure comes from the PSD**: layer order, names and
positions become the page's layer table.

## 3. The Kwik editor — new page, or copy one

Inside the running Simulator, in the editor's page view (the page table with the lock / new-page /
trash icons):

- **New page** — the new-page icon above the page table, then type the name. The page is created and
  appended to `index.lua`.
- **Copy / Paste** — right-click a page → **Copy**, then right-click → **Paste**. The copy is named
  `<page>_copied`; rename it with the context menu's **Rename** before you use it. This is the fast
  path for a ten-page book where nine pages share a layout.
- **Lock** — the lock icon pins the page so a simulator reload returns to it; it is a working aid, not
  a page setting.
- **Trash** — removes the current page.

The editor writes into the same three files, so a page made here is indistinguishable from one made
by the CLI — except that the editor also creates the layer folders it needs
(`components/<page>/{audios,groups,timers,variables,...}`).

## 4. By hand — three files and a list

Nothing stops you, and for a page whose Lua you are generating (an agent, a script, a template) it is
the shortest path. Copy the shape the CLI writes:

`Solar2D/App/<book>/<page>.lua`

```lua
local sceneName = ...
--
local scene = require('controller.scene').new(sceneName, {
    components = {
      layers = { { bg={} } },
      audios = { }, groups = { }, timers = { }, variables = { }, page = { }
    },
    commands = { },
    onInit = function(scene) print("onInit") end
})
--
return scene
```

`Solar2D/App/<book>/components/<page>/layers/bg.lua` — one module per layer, returning
`M` with `M.properties` (`name`, `x`, `y`, `width`, `height`, and the asset it draws) and the
`init/create/didShow/didHide/destroy` hooks.

`Solar2D/App/<book>/index.lua` — add the page name:

```lua
local scenes = {
  "p1",
  "p2",
}
return scenes
```

Two gotchas, both measured:

- **`<page>.lua` wins.** Kwik resolves the page from `App/<book>/<page>.lua` first and only then falls
  back to the older `components/<page>/index.lua`. A page written in the legacy location works until
  the day a `<page>.lua` appears, and then the legacy file silently stops being read.
- **Quote hyphenated page names.** In a Lua table `{ ["my-page"] = ... }` needs the brackets; a bare
  `my-page` parses as a subtraction, `require()` fails, and Kwik falls back to the legacy path — which
  is how one reference book ended up loading nothing.

## Do not mix them on one page

| if you… | …then |
| --- | --- |
| publish the page from the exporter again | its Lua **replaces** whatever you hand-edited in `<page>.lua` |
| `kwik page add` the same page twice | the second call is refused — the page exists |
| edit `index.lua` by hand while the editor is open | the editor has the list in memory; reload the Simulator before trusting the page table |
| add a page in the editor and then publish from the exporter | fine — the exporter rewrites the same names, and `index.lua` is regenerated from the PSD folder |

The rule of thumb: **the exporter owns pages that have a PSD, `kwik` owns the book and page list, and
hand edits belong to pages no tool will rewrite.**

## Why any of them works in a shared repository

None of the four talks to a database, a service or a hidden store. Every one of them is a **file
writer**: it creates, reads, updates or deletes files under `Solar2D/` — `App/<book>/…` for a page,
`App/<book>/index.lua` for the list, `main.lua` for `env.book` / `env.page`, and any other Lua you point
an editor at (`config.lua`, `Solar2D/custom/**`, a class module). A Kwik project is a git repository
from the moment `kwik new` makes it — that command writes `.kwik/project.json` and the initial commit
itself.

That is the whole reason a book can live on GitHub:

- **Any approach can do the full round trip on a book, a page, or any Solar2D Lua.** Creating a page with
  `kwik page add`, publishing one from Photoshop, adding one in the editor and typing the three files by
  hand all produce the *same* tracked files. `git diff` cannot tell which tool wrote them, and does not
  need to.
- **Review what a person can read.** The Lua and the `index.lua` line are reviewable in a pull request; a
  PSD and a PNG are binaries, and a binary diff is not a review. Commit the published output
  (`components/**`, `assets/images/**`, the page `.lua`) and treat the PSD as the source it is.
- **`index.lua` is the one file every approach rewrites**, which makes it the merge-conflict magnet: two
  branches that each add a page conflict there. The resolution is trivial — keep both names — but a
  merge that drops a line is exactly how a page "disappears" while its files are still on disk.
- **Rename and delete are not symmetric with a file manager.** `kwik page rename` and `kwik book rename`
  also repoint what names them (`index.lua`, and `env.book` in `main.lua` for a book); renaming in
  Finder leaves those references dangling, and the failure surfaces as "the page is not there", not as an
  error. `kwik page remove` / `kwik book remove` delete the files *and* the list entry, where `rm` leaves
  the entry behind — the same dangling state from the other side.
- **Nothing is hidden in the tree except `.kwik/`.** `.kwik/project.json` records the pins (template
  commit, plugin tag) and is meant to be tracked; `.kwik/logs/` is added to `.gitignore` by `kwik run`, so
  running the book does not dirty `git status`. What the file holds — every field, and the v1 → v2
  migration — is in the manual: [Kwik CLI → Configuration
  files](https://kwiksher.com/cloud-sandbox/reference/kwik_cli/configuration/).
  One caveat worth knowing today: the project template's `.gitignore` ignores `.kwik/` wholesale, so a
  fresh `kwik new` does **not** commit the manifest; `git add -f .kwik/project.json` until that line is
  narrowed to the generated subdirectories.

So the practical rule for a shared book is not "pick one tool". It is: **commit after each tool run**. `git status`
right after a publish, or a `kwik page add`, lists precisely the files that changed — that diff is the
review, and the only thing a reviewer has to read twice is `index.lua`.
