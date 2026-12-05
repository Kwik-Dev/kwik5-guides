---
title: "Assets: the GPU renders, the book consumes"
description: How an AI agent generates images and video on the local backend — for a Kwik book and for anything that is not a book — with the exact commands, where every file lands, and the gates that decide a take is usable
order: 11
audience: author, agent
updated: 2026-12-03
---

The generator is **Guaardvark**, and nothing about it is book-shaped: it takes a prompt and returns a
file. Kwik's scripts are a wrapper that knows what a *page* is — a 1920 × 1280 frame, a cast tag, a
chroma field, a bleed plate — and writes the result where the runtime looks for it.

So there are two ways to use one GPU, and an agent picks by what the output is for:

| what you are making | ask | the contract you get |
| --- | --- | --- |
| an asset for a Kwik book | `kwik script run …` | page geometry, cast identity, chroma, the asset tree, gates |
| an asset for anything else — a site, a deck, a game, a video | Guaardvark directly (MCP, REST, or its UI) | a prompt in, a file out; no page model, no book |

## The generator, three doors

Same machine, same GPU, same model registry. Use whichever your agent already speaks.

| door | what it is | for |
| --- | --- | --- |
| **MCP** | `python -m backend.mcp http` → `127.0.0.1:8788/mcp`, or stdio for Claude Desktop/Code, Cursor, Zed | an agent that has MCP tools; `llx mcp install` writes the client config |
| **REST** | `POST /api/batch-image/generate/prompts`, `POST /api/batch-video/generate/text`, then a status route | curl, a script, CI |
| **the UI** | the Studio in a browser (`http://localhost:5173`) | a human looking at takes |

The MCP tools that matter here, by name:

| tool | returns | use for |
| --- | --- | --- |
| `generate_image` | the image's URL, or a batch id with `wait_for_result=false` | one page plate, one illustration, one texture |
| `edit_image`, `inpaint_image`, `outpaint_image` | the edited image | change a take instead of re-rolling it |
| `remove_background` | a keyed PNG | cut-out characters, transparent assets |
| `generate_video` | a batch id immediately, by design | a clip from text, or from `first_image`/`last_image` |
| `generate_animation` | a short frame-morph loop | GIF-style loops, not video |
| `get_generation_status` | the batch, its items, their files | polling without re-submitting |
| `start_film_crew`, `generate_music_video` | a production job | multi-shot pieces, a beat-synced clip |

Two facts about the paid boundary, because they decide who you call: **local generation is free and
offline** (your GPU, your electricity), and **cloud generation is metered in credits** — 2 credits a
page image, 1 a started minute of narration, 5 a second of video, 40 for a Cast LoRA. Kwik's cloud path
is [03 — The cloud](03-cloud.md); this page is the local one.

## Ask for an image

```text
generate_image(prompt="a cottage at dusk, warm windows, wet cobbles, mist at the fence line",
               width=1280, height=768, style="artistic")
→ /api/batch-image/output/…/cottage_dusk.png
```

The same thing over REST, for anything that is not an agent framework:

```bash
curl -sS -X POST http://localhost:5000/api/batch-image/generate/prompts \
  -H 'Content-Type: application/json' -H "X-API-Key: $GUAARDVARK_API_KEY" \
  -d '{"prompts":["a cottage at dusk, warm windows, wet cobbles"],"width":1280,"height":768}'
# → {"batch_id":"…","status":"queued", …}   then poll the batch's status route for the file
```

Sizes are an enumeration, not a free number: `256 384 512 640 768 896 1024 1280 1536`. Anything else
resets both sides to 1024 unless the prompt itself states the size.

**Identity is a parameter, not a phrase.** A character that must stay the same across pages comes from
the Cast Library by numeric id — `subject_ids: [3]` — which loads its LoRA, trigger and vision bible.
Writing the name into the prompt does not load the LoRA. In a Kwik book the ids live in `book.yaml`'s
`cast:` block, so the pipeline passes them for you (`--subject-ids` overrides them for a retake).

## Ask for a clip

```text
generate_video(prompt="the cat bounds out of frame left, camera locked, green screen",
               model="wan22-14b-i2v", aspect_ratio="16:9", duration_frames=25,
               num_inference_steps=4, first_image="…/p3_bg.png")
→ {"batch_id":"…","deep_link":"/studio/…"}
```

```bash
curl -sS -X POST http://localhost:5000/api/batch-video/generate/text \
  -H 'Content-Type: application/json' -H "X-API-Key: $GUAARDVARK_API_KEY" \
  -d '{"prompts":["the cat bounds out of frame left, camera locked"],"duration_frames":25,"fps":16}'
```

Video returns a batch id **immediately, on purpose** — a 110-second render would false-timeout any tool
call that waited. Poll with `get_generation_status`, never by re-submitting.

Every knob is checked against what the chosen model declares: an aspect ratio it cannot do, a length
past its longest clip, `audio=true` on a silent family — each fails with one sentence instead of
producing a wrong clip. On Apple Silicon the local profile that works is
`wan22-14b-i2v`, 512 × 288, 25 frames, 16 fps, 4 steps, **≈110 s a clip** on an M5 Pro; the 5B family
produces black or noise under MPS. A GPU host gets a different delivery profile — do not "fix" the local
one to match it.

## Not for a book

Nothing above needs Kwik installed, a project, or a `book.yaml`. Generate, take the file, use it:

```bash
# a hero image for a site
generate_image prompt="abandoned observatory on a cliff, fog, wide establishing shot" width=1536 height=1024
# a 4-second clip for a landing page
generate_video prompt="slow push-in on the observatory dome, fog drifting" aspect_ratio="21:9" duration_s=4
```

The file paths are Guaardvark's; move or transcode them however the consuming project wants. The one
thing worth carrying across is what Kwik learned the hard way: **video with alpha does not exist**. H.264
and H.265 are `yuv420p`, Theora has no alpha plane, so a subject that must sit over a separate plate is
rendered on a flat field and keyed at runtime — `#00B140`, never white.

## Switching between local and cloud

There is no switch to flip and no `backend:` key in `book.yaml`. **The command is the choice**, one
job at a time, so a book built on Guaardvark can buy one expensive clip and go back to its own GPU for
everything else:

| what | on your machine — Guaardvark, free | in Kwik Cloud — credits |
| --- | --- | --- |
| page art | `kwik script run render_pages` | `kwik cloud render --book B --page P [--kind plate]` |
| video clip | `kwik script run render_local --page p3 [--chroma]` | the `video_clip` tool over the API or MCP — **no `kwik` verb yet** |
| narration | `kwik script run render_audio --generate` | `tts_speak`, API/MCP |
| music | the local music model, through the same envelope | `music_bed`, API/MCP |
| upscale | `kwik script run upscale_plates --engine guaardvark` | `upscale`, API/MCP |
| Cast LoRA | your own GPU, your own schedule | `cast_train`, API/MCP |

`kwik cloud render` submits **`cast_render` only** — a page image (`--kind plate`) or a flat chroma
take (`--kind flat`). Everything else in the right-hand column exists in the cloud catalogue and is
reachable over `POST /v1/jobs` or `/mcp`; it is not wired to a CLI verb yet, and saying otherwise is how
a guide sends someone looking for a flag that does not exist.

Nothing local ever consults the cloud and nothing cloud touches Guaardvark. That is D14 in code — a
job that would spend money has to be a command you typed, never a fallback:

```bash
kwik script run render_pages --all                 # free: your GPU, your electricity

kwik cloud render --book my-book --page p7 --dry-run   # the price, before anything is sent
kwik cloud render --book my-book --page p7             # {"job_id": …}, credits held
kwik cloud wait <job_id> --download out/p7             # the file lands where you say

kwik script run render_local --all-pending         # back to local; the key was never needed
```

**`--dry-run` is the bridge.** It prints the request with its `credits_estimated` and refuses (exit 3)
when the render is impossible — no project, no such page, no scene — without a network call, so checking
what a cloud take would cost costs nothing.

### What actually changes when you switch

- **Cloud side: endpoint and key are sticky state.** `kwik cloud status` prints the endpoint and a key
  fingerprint; `kwik cloud login --endpoint <url>` stores a different one (production, or
  `…-stage.kwiksher.workers.dev` for the beta), `KWIK_CLOUD_URL` overrides it for one shell, and
  `kwik cloud logout` forgets the key. A stored endpoint that no longer answers looks like this, and it
  is worth reading as "wrong endpoint", not "cloud is down":

  ```
      endpoint: http://localhost:8787
      key: key:…_key
  warn cannot reach http://localhost:8787
  ```

- **Local side: environment, not flags.** `GUAARDVARK_SERVER`, `GUAARDVARK_URL`, `GUAARDVARK_CLI`,
  `GUAARDVARK_VIDEO_DIR` (see [Running it all locally](https://kwiksher.com/cloud-sandbox/reference/oss/local/)).
  Leaving them exported costs nothing while you are buying a cloud take, and being signed in does not
  change what the scripts do.

- **Nothing to install or uninstall.** Guaardvark running does not make `kwik cloud render` use it;
  a signed-in key does not make `render_pages` reach the network.

### What does not exist, so nobody hunts for it

- **No global backend setting** — not a `kwik config`, not a per-book key. `book.yaml` describes the
  book, not where the GPU is.
- **`kwik setup --cloud-only`** is specified and **not built** (`SPEC.md` §30.4). "Cloud only" today
  means: do not export `GUAARDVARK_*`, and use `kwik cloud …`.
- **No automatic retry to the cloud** when a local render fails, and no automatic choice between them.

## For a Kwik book: three chains

Everything under `Solar2D/App/<book>/` is **generated**; the sources own the content. An agent that
edits the generated tree has broken the contract that `--check` exists to enforce.

| chain | commands | writes |
| --- | --- | --- |
| stills (the pages) | `fountain2pages` → `create_layered_psd` → `layers2lua` | `Photoshop/<book>/<page>/{page.model.md,page.layers.yaml}`, `page.psd` + `png/`, then the Lua and assets |
| plates (background art) | `render_pages` → `upscale_plates` | `art/bg.png` at page size, then the bleed plate |
| video | `video_stories` → `render_local` → `to_ogv` | `out/<slug>/{clip.mp4,clip.ogv,meta.json}`, then `assets/videos/<slug>.ogv` |

```bash
# stills: the source is a Fountain, the output is a PSD and a page tree
kwik script run fountain2pages            # book.fountain → Photoshop/<book>/<page>/page.{model.md,layers.yaml,audios.yaml}
kwik script run create_layered_psd        # page.layers.yaml → page.psd + png/  (the only PSD writer in the set)
kwik script run layers2lua                # page.psd → Solar2D/<book>/ models, components, assets
kwik script run fountain2pages --check    # write nothing; exit 1 if the tree drifted from the source

# plates: 1920 × 1280 art, then the 2776-wide bleed plate so the bleed is a crop
kwik script run render_pages --all                 # one page id, or --all for p4..p8, cover, back
kwik script run render_pages p3 --dry-run          # what it would ask for, and what it would cost (nothing, locally)
kwik script run upscale_plates --all               # --engine guaardvark for a model upscale, --check to verify only

# video: direction from book.video.yaml, takes from the GPU, Theora for the runtime
kwik script run video_stories --app                # book.video.yaml + fountain → stories.yaml, requests/*, the app tree
kwik script run render_local --list                # N/N done, per page
kwik script run render_local --page p3             # render, then encode
kwik script run render_local --page p3 --chroma    # a flat #00B140 take, for a keyed character
kwik script run render_local --all-pending         # drain the queue
kwik script run to_ogv all                         # mp4 → theora, then verify
kwik script run chroma_key probe out/p3/clip.ogv --color '#00B140'
```

**The order is enforced, not suggested.** `video_stories --app` refuses to run when `clip.ogv` is older
than `clip.mp4`, because a stale clip looks exactly like a render bug.

### Where the files land

| file | what consumes it |
| --- | --- |
| `Photoshop/<book>/<page>/page.psd` | Photoshop + Kwik Exporter — the PSD is the authoring artefact you can still open and touch |
| `Solar2D/App/<book>/models/`, `components/`, `commands/` | the runtime's page tree, emitted from the PSD |
| `Solar2D/App/<book>/assets/images/<slug>/…` | page images and video posters (`<slug>_video.png`) |
| `Solar2D/App/<book>/assets/videos/<slug>.ogv` | `plugin.movie` — the only format it decodes |
| `Solar2D/App/<book>/assets/audios/<name>.wav` | narration, one per page, stopped in `didHide` |

### The exporter is on the same path

A PSD does not become a page by itself. `create_layered_psd` writes the document;
`layers2lua` emits from the layer data. If the art was authored or refined **in Photoshop**, the panel is
what publishes it — and an agent can drive that panel without clicking:

```bash
kwik exporter status                    # is Photoshop running, is the panel there
kwik exporter export p3 --images --code # export one page
kwik exporter ping --wait 30            # wait for the panel to answer
kwik exporter run <verb> --arg k=v      # any panel verb, by name
```

So the two ends meet: a generated PSD can be opened, fixed by hand, and exported by the panel; an agent
that never opens Photoshop drives the same export over IPC.

## Before calling it done

"Generated successfully" is not evidence. A capture is.

```bash
kwik script run fountain2pages --check && kwik script run layers2lua --check   # sources and tree agree
kwik script run render_local --list                                          # N/N renders done
kwik screenshot --pages                                                      # a capture per page
kwik run                                                                     # the Simulator, with the project's log
```

A page is done when it renders in production mode, the capture shows what it is supposed to show, the
Simulator log has no Lua errors, and the gates pass. The traps that make a page look blank, stretched or
silent — scale, `imgDir`, the movie plugin's resource-relative path, narration stopping in the wrong
lifecycle hook — are collected in the project template's own `SKILL.md`, which is the skill worth
installing alongside `kwik5` (see [10 — Agents](10-agents.md)).

## The same calls on a real page

Everything above is generic — a prompt in, a file out. The manual carries the same calls worked through
on the public reference book [`Kwik-Dev/biscuit-comes-home`](https://github.com/Kwik-Dev/biscuit-comes-home),
one page per asset class, with every prompt, path, md5 and profile quoted from that repository so you can
open the file and check the claim:

| asset | worked example | what it settles |
| --- | --- | --- |
| image | [Generate: an image](https://kwiksher.com/cloud-sandbox/reference/tutorial/generate_image/) | the technical model *is* the prompt; `subject_ids: []` for a plate; why the 2776 × 1440 bleed is a crop of one enlargement |
| video | [Generate: a video clip](https://kwiksher.com/cloud-sandbox/reference/tutorial/generate_video/) | the local and delivery profiles side by side, the recorded request body, the chroma probe, the two `plugin.movie` traps |
| sound effects | [Generate: sound effects](https://kwiksher.com/cloud-sandbox/reference/tutorial/generate_sfx/) | SFX are a file you supply — the CC0 library and its `kwik setup` menu are decided, not built |
| Cast LoRA | [Generate: a Cast LoRA](https://kwiksher.com/cloud-sandbox/reference/tutorial/generate_lora/) | subject id, trigger and description are three separate things; the eight-view dataset behind an id |

The layer underneath all four — one Fountain script plus one video-direction YAML, and every model,
layers YAML, PSD, Lua file and request body derived from them — is
[One script, every asset](https://kwiksher.com/cloud-sandbox/reference/tutorial/generate_pipeline/).
That is what makes the prompts above quotable rather than invented: none of them is authored twice.

The plate, the page it becomes, a frame of the clip, and the eight views a LoRA is trained on — all from
that book, all committed:

{{< artifact src="img/biscuit/p2-art-bg.jpg" caption="**The plate** — `Photoshop/biscuit/p2/art/bg.png`, the porch with no characters in it. This is what `## Plate Prompt` and `subject_ids: []` produce: a background, not a scene. The 2776 × 1440 bleed the device sees is a crop of one enlargement of this frame, never a mirror or a repeat." >}}

{{< artifact src="img/biscuit/p2-page.jpg" caption="**The page** — the same plate with two keyed sprites and a caption layer on top. The characters were never in the render above; they arrive as cut-outs placed by `page.layers.yaml`. That split is what keeps a character consistent while the background changes." >}}

{{< artifact src="img/biscuit/bounds-out.jpg" caption="**A frame of the clip** — `out/biscuit-bounds-out/`, the puppy bounding out of the grass. Its `meta.json` records the take that was chosen, the batch it came from, and the local profile it ran on: `wan22-14b-i2v`, 512 × 288, 25 frames, 4 steps, 110.6 s." >}}

{{< artifact src="img/biscuit/cast-biscuit-views.png" caption="**The eight views** — one character's reference set (`docs/evidence/cast_biscuit.png`), the input a Cast LoRA is trained on and the thing an identity check compares a page render against. The order is fixed: face forward, body front, face three-quarter, body three-quarter, face profile, body side, body back, detail outfit." >}}
