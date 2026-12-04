---
title: Terms
description: The terms for buying and spending cloud credits. A review draft — published so it can be read.
layout: page
updated: 2026-12-04
---

> **Review draft — published so it can be read, not yet in force.** The cloud is in beta and the stage
> build sells with a Polar test card, so nothing here is charged to anyone yet. Everything below a line
> marked *decisions already made* is written from the project's own decision log and privacy page; every
> `TODO` block is a commitment that has not been made. When the TODOs are answered this page gets an
> effective date and stops being a draft — until then, treat it as what it says it is.

## What these terms cover

Kwik Cloud sells one thing: **GPU time, as credits**. These terms govern that service — buying credits,
spending them, and what is stored while you do.

They do not govern the software. **Kwik Exporter, the editor and the runtime are free and open source**
under their own licences (MIT), with no licence gate and no phone-home; installing and using them needs
no account and accepts nothing here. What the service collects, and for how long, is on
[Privacy](/privacy/) — that page is the authority on data, not this one.

*The rest of this page is the reviewed part. Sections marked TODO are open.*

## What a credit is — decisions already made

- **1 credit = $0.10.** Credits are prepaid GPU time. They are not money, not a currency, not
  interest-bearing, and not transferable.
- **The price list is the one the API serves.** Today: a page image 2 credits; narration and music 1
  credit per started minute; video 5 credits per second of output; a Cast LoRA 40 credits; upscale 1
  credit an image. `GET /v1/credits` returns the live list, and it is what you are charged by.
- **A job that would spend credits says so first.** The estimate is shown before submission, and a
  refused job — `402 insufficient_credits`, `beta_cap_reached`, `job_too_large` — holds nothing.
- **A retry is free.** A submit carries an `Idempotency-Key`; replaying it returns the same job rather
  than charging twice. That is why retrying a network failure is safe.
- **A failed job is not charged.** The hold is released when the enqueue fails, when the job fails, and
  by the reconciler if the API dies mid-flight.

> **TODO — decision needed: expiry.** Do credits expire? If yes: after how long, with what notice, and
> are they refundable before that? If no, say so, because "no expiry" is a selling point worth stating.
>
> **TODO — decision needed: refunds.** Beyond failed jobs (above), what is refundable, for how long, and
> by whom? Consumer law in the buyer's country may grant rights these terms cannot remove — the wording
> needs a lawyer's eye, not mine.

## The beta

While the cloud is in beta, the beta page governs and overrides anything here that differs:

- payments run on the **Polar sandbox** — test card `4242 4242 4242 4242`, **nothing is charged**;
- a seat is **100 credits, once**, with a lifetime grant ceiling of 100 and a largest-single-job cap of
  75 credits; the Book and Studio packs are production-only;
- **nothing bought or produced in the beta exists in production**, and stage data may be reset.

## Your content, and what we may do with it — decisions already made

You keep everything you make. Nothing here takes a licence to your art, your manuscript, your book or
your renders beyond what is needed to run the job you asked for.

- **What the cloud receives:** the scene, the cast registry, a size, and an output key or a pre-signed
  destination. **Never** your manuscript, never your book tree, never a customer key. Logs carry
  `job_id`, units, timings and hashes — no prompt, no caption, no OCR text.
- **Retention:** rendered objects and book bundles **30 days**; uploaded sources **24 hours**; Cast LoRAs
  **while the account is active, deleted within 24 hours of a request**; the credit ledger and job rows
  for as long as the account exists, because they are the receipts for money.
- **No training.** Your art, manuscript and renders are never used to train a model — ours or anyone
  else's. It is recorded as a decision in the project's log, not a policy that can be dropped quietly.
- **Deletion on request:** write to support@kwiksher.com; model data is deleted within 24 hours of a
  request.

> **TODO — decision needed: the licence you grant us.** Even the narrow one should be written down:
> something like "a limited licence to process, store and transmit your inputs and outputs solely to
> operate the job you requested and for the retention periods above". A lawyer should draft the sentence.

## Acceptable use

> **TODO — decision needed.** At minimum this section has to answer: what content is prohibited; what
> counts as abuse of a shared GPU (mining, resale of the service, deliberately expensive jobs); whether
> a licence key may be shared or resold; and what happens to an account that breaks the rules. Today the
> only enforcement that exists is technical — refusing a job, capping a job at 75 credits, capping a
> lifetime grant at 100 — and a terms page that promises more enforcement than the system performs is
> the kind of claim this project's own guides refuse to make.

## Suspension and termination

> **TODO — decision needed.** We can stop serving a key that is being abused; say so, say on what notice,
> and say what happens to unused credits. Also: how a customer ends the relationship, and what survives
> (the ledger, as a receipt).

## Availability

> **TODO — decision needed.** Is there an uptime commitment, or explicitly none? What is promised about
> a job that is queued and never runs? "Best effort, no SLA, and here is what happens to the hold" is
> an honest answer and a short one.

## Liability and warranty

> **TODO — decision needed.** The service is provided as-is; the question is the shape of the cap (for
> example, the amount paid in the last twelve months) and the list of things not excluded because law
> does not allow it. Not something I can draft.

## Changes to these terms

> **TODO — decision needed.** How much notice before a change takes effect, where the notice appears,
> and whether a price change applies to credits already bought (it should not). Give this page an
> effective date when `draft: true` is removed.

## Governing law

> **TODO — decision needed.** Which jurisdiction, and which courts. The business history spans Florida
> and Japan (see [About](/about/)), so this needs to be decided deliberately.

## Contact

**support@kwiksher.com** — we answer within two business days, and complete deletion requests within 24
hours for model data.
