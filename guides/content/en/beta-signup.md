---
title: Beta access
description: The stage build is a private beta with a test-card ceiling. A seat is asked for in a GitHub issue, not a form.
layout: page
updated: 2026-11-30
---

> **What you are asking for.** A seat on the stage build — the new site and the manual, running against
> the Polar *sandbox*. Nothing there charges a card, and nothing you make there exists in production.

## How to ask

The request is an issue in the CLI's repository, so it is one click and no account beyond GitHub:

1. Open **[Beta access · new issue](https://github.com/Kwik-Dev/kwik5-CLI/issues/new?template=beta_access.yml)**.
2. Fill in what you want to test — page images, narration, a clip, a Cast LoRA, the CLI's licence
   login — what you are making, and an X handle or a link to somewhere your work is visible.
3. Tick the two sandbox boxes. They are not legal boilerplate: the 100 credits really are not money,
   and the 100 is really the ceiling.
4. **Do not put your email address in the issue.** See below.
5. Mail `support@kwiksher.com` from the address you want the seat on, with the issue number in the
   subject — `beta #42`. That is the private half. There is no other step.

We answer by hand, usually within a day or two. If you would rather send one email and never touch
GitHub, do that instead: mail `support@kwiksher.com` with the same three answers (what you want to
test, what you are making, where we can see your work) and you are in the same queue.

## Why an issue and not a form

Two reasons, both about your data rather than our convenience:

- **Issues are public and permanent.** An email address typed into one is harvested forever, so the
  form has no email field and the address arrives by mail. Your GitHub login is the record; the address
  is not.
- **A seat is two things done by hand** — a customer record in the Polar sandbox, and the beta page's
  password. Neither can happen automatically: there is no account system to sign into (the licence key
  *is* the identity), and Polar exposes no endpoint that grants credits. A form would only be a queue in
  front of the same two hand steps.

The full reasoning, including what the beta gate protects and what it does not, is in the planning
repository's `docs/stage-cloud-page.md` §7–8.

## What a seat gets you

**100 credits, once.** The free tier is switched off on stage and the lifetime ceiling is 100, so the
Starter pack *is* the beta allowance — bought with test card `4242 4242 4242 4242`, any future expiry,
any CVC.

| What | Credits |
| --- | --- |
| A page plate, 24 GB pool (cloud render) | 2 |
| Narration, or a music bed | 1 per started minute |
| Video | 5 per second of output |
| A Cast LoRA, one subject, trained once | 40 |
| A cloud upscale | 1 per image |

So: fifty page plates, or a 15-second clip (75) plus twelve plates (24). A Cast LoRA *and* a 15-second
clip is 115 — over the ceiling, which is exactly the budget question the 100-credit beta is meant to
surface. The largest single job is 75 credits; anything above that is refused before a credit is held.

## What we do with what you send us

The issue is public, so write only what you are happy to have public: what you make and where to see
it. The email address from your mail to support is used to create the sandbox customer and to send the
beta page's password, and for nothing else — no mailing list, no marketing. Nothing is attached to a
credit balance, because a signup cannot grant credits.

Deleting the customer removes the whole record on our side. The issue stays on GitHub and is yours to
close or delete at any time. More in the [privacy note](/privacy/).
