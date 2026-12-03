---
title: Beta tester guide
description: What the sandbox is, what credits you get, and the two caps that will refuse you.
layout: page
updated: 2026-11-29
---

> **Stage page.** This describes the `cloud-sandbox` build only: the stage Worker, the Polar
> *sandbox* organisation, and stage credits. Nothing you do here exists in production, and nothing
> you buy here charges a card.

## What you are testing

The new site and the manual, running against stage. It is the same source as the production build,
published at a different path against a different Worker, so a mistake here cannot reach a customer.

- **API:** `https://kwik5-cloud-api-stage.kwiksher.workers.dev`
- **The CLI needs that endpoint spelled out.** `kwik` defaults to the production Worker, which does not
  know the sandbox organisation and answers `401 that key is not a licence key` about a good key:
  `kwik cloud login --endpoint https://kwik5-cloud-api-stage.kwiksher.workers.dev`. `kwik doctor` then
  prints the fingerprint and the endpoint it is using.
- **Payments:** Polar sandbox — test card `4242 4242 4242 4242`, any future expiry, any CVC
- **Access:** HTTP Basic auth, because this is a private beta. The username is `beta`; the password
  comes from whoever invited you, never from this page.
- **A seat:** you were invited, so nothing to do. If you found this page and want one,
  [beta access](/beta-signup/) explains the one step — a GitHub issue, answered by hand.

## Your credits

**You get 100 credits, once.** The free tier is switched off on stage and the lifetime grant ceiling
is 100, so the Starter pack *is* the beta allowance:

| | |
| --- | --- |
| Free grant on sign-up | 0 credits |
| Starter pack | 100 credits · $10 · test card |
| Lifetime ceiling per customer | **100 credits** |
| Largest single job | **75 credits** |

The Book (300) and Studio (1000) packs are production-only: they would exceed the lifetime ceiling,
so the API would take the test card and refuse to credit it. That is deliberate — one pack, one
purchase, "no more than 100" is literally true.

## What 100 credits buys

| What | Credits |
| --- | --- |
| A page plate, 24 GB pool (cloud render) | 2 |
| Narration | 1 per started minute |
| Music bed | 1 per started minute |
| Video | 5 per second of output |
| A Cast LoRA (one subject, trained once, reused) | 40 |
| A cloud upscale | 1 per image |

So: fifty page plates, or one 15-second clip (75) plus twelve plates (24), or a Cast LoRA (40) plus
thirty plates (60). A Cast LoRA **and** a 15-second clip is 115 — over the ceiling, which is the
budget question the 100-credit beta is meant to surface.

## The two caps, and how to read the refusal

Each one is a different HTTP answer because each needs a different response from you:

| Answer | Means | What to do |
| --- | --- | --- |
| **409 `beta_cap_reached`** | A grant would push you past 100 lifetime credits. Nothing was credited. | Nothing — the ceiling is the beta. It is not a payment problem. |
| **400 `job_too_large`** | One job's estimate is over 75 credits, so it is refused *before* any credits are held. | Split it, or shorten it. More credits would not help. |
| **402** | You are out of credits. | Top up at [Credits](/credits/) — in this browser, where you are signed in (see below). |

The per-job ceiling is exactly the product's largest clip: 15 seconds × 5 credits. A 60-second job
(300 credits) is refused, because it is above the ceiling and above what one tester may spend at all.

## Known friction

- **The top-up link is gated.** A 402 points at `/cloud-sandbox/credits/`, which sits behind the same
  beta gate: a naked `curl` or a scripted agent following the link gets **401**, not the page. Open it
  in the browser you are already signed in to.
- **The credits page copies the Worker's ceilings.** `data/en/packs.yaml` mirrors
  `MAX_GRANTED_CREDITS` and `MAX_JOB_CREDITS` by hand, because the page is static and the API is
  not. If you see a refusal the page said was possible, that copy has drifted — tell us.
- **Only one book's art** appears on the landing page. It is not the limit of what the toolchain
  makes — it is the limit of what has been published to the proof strip.

## Reporting

Anything that surprised you: a refusal you did not expect, a number that contradicts this page, a
page that does not answer. **support@kwiksher.com**, with the tool name and, where you can, the HTTP
status and the `error` field from the response — those two identify the failure on our side without
a screenshot.
