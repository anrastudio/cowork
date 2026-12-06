# Cowork — the operating surface of an architecture practice

**ANRA Architecture Studio** · Bucharest · built end to end with Claude Code

Cowork is the system our studio runs on: projects, tasks, permits, files and people, with a
layer of **deterministic checks** underneath. It is built for Romanian building law, but the
pattern is meant for any practice that works under dense, changing regulation.

> This repository is a showcase. The platform's source code is private; read access can be
> granted on request. All screenshots use a fictional dataset (Project A–D, Principal A,
> Architect C…) — no client data.

![Spatial build](docs/screenshots/02-spatial-build.jpg)

## The idea

Most tools for architects either store documents or generate images. What a practice actually
needs in between is **traceability**: which value is true, where it comes from, who confirmed
it, and what breaks when it changes.

```mermaid
flowchart LR
    S[Primary source<br/>zoning certificate, permit, law] --> F[Fact<br/>value · source · author · confirmed]
    F --> R{Deterministic rules<br/>run on every change}
    V[Design variant<br/>volumes, heights, areas] --> R
    T[Tasks · permits · deadlines] --> R
    R -->|cause present| SIG[Signal<br/>with a named owner]
    R -->|cause gone| CL[Signal closes by itself]
    F --> D[Delegate]
    DIR[Confirmed directives] --> D
    Q[Team question] --> D
    D -->|grounded| A[Answer + source]
    D -->|no confirmed position| DESK[Principal's desk]
    DESK -->|reply kept| DIR
```

- **Facts, not fields.** Every value about a project (plot area, max height, permit number)
  carries its source, its author and whether a human confirmed it. A new value supersedes the
  old one; history is kept.
- **Rules, not reminders.** Rules are plain functions of the state — same inputs, same
  result, no model in the loop. A broken rule raises a signal with an owner; when the facts
  line up again, the signal closes on its own.
- **A Delegate that knows when to stop.** The team can ask anything. The Delegate answers only
  from confirmed directives, confirmed facts and primary legal texts. When it has no grounded
  position, the question goes to the principal — and the reply can be kept as a directive, so
  the next answer is grounded.
- **Two builds, one system.** The principal works in a spatial interface (projects as matter
  in space, tools as floating windows); the rest of the team uses a calm general build that
  shows little by default and the rest on demand. UI in Romanian or English.

## Screens

| | |
|---|---|
| ![General build](docs/screenshots/03-general-build.jpg) **General build** — the studio at a glance: three numbers, the projects, what needs you. | ![Project dashboard](docs/screenshots/04-project-dashboard.jpg) **Project dashboard** — phase, signals, permits, confirmed facts, deadline. |
| ![Study desk](docs/screenshots/05-study-desk.jpg) **Study desk** — a massing variant checked live against the zoning regime on record. Here it exceeds height and floor-area ratio. | ![Console](docs/screenshots/06-console-delegate.jpg) **Console** — questions the Delegate could not ground, waiting for the principal. |
| ![Rules](docs/screenshots/07-rules.jpg) **Rules** — what the network checks, and the studio's thresholds. | ![Login](docs/screenshots/01-login.jpg) **Entry** — each person enters their own room. |

## A mirror of the engine

[`engine/trama_mini.py`](engine/trama_mini.py) is a ~150-line sketch of the core idea, written
for this page — facts with sources, a rule, self-closing signals, a Delegate that escalates.
It is not the production engine.

```bash
python3 engine/example.py
```

```
1. proposal at 21.2 m → ['Project A: proposed height exceeds the zoning limit']
2. proposal lowered to 15.8 m → no open signals (closed by itself)
3. 16.00 — source: Zoning certificate no. 000 (example), p. 2
4. No confirmed position on record. Sent to the principal.
5. Variants are presented equally, without a recommendation. (directive: variants client)
```

## Around it

Cowork is one piece of a wider set of tools built in the studio with Claude Code: a document
pipeline that produces permit memos, official letters and bills of quantities in legal register
(paired HTML + DOCX), review agents that check legal citations against primary sources,
knowledge skills for Romanian fire-safety rules and the 2026 Urbanism Code, a drawing
verification and digital-signing app, and a routine that runs on each team member's
workstation and reports to Cowork.

**Stack:** Python (Flask, SQLite), vanilla JS, Three.js, Docker on a local NAS.
**Status:** v6 in use since May 2026; v7 being rolled out to the team.

---

*RO — Cowork este platforma de lucru a studioului ANRA. Acest repo e doar o prezentare, cu date
fictive; codul sursă e privat.*

© 2026 ANRA Architecture Studio S.R.L. All rights reserved. See [LICENSE](LICENSE).
