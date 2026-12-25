<div align="center">

<img src="./docs/media/hero-banner.jpg" alt="HackLab Trainer — Nano Banana generated technical cyber-radar and circuit workstation artwork" width="100%" />

# HackLab Trainer

**Zero-to-Hero Python & Pentest-Scripting Console** — a 100% local, open-access, hermetic web workbench that teaches complete beginners Python syntax and walks them straight into writing real offensive-security tooling against a built-in loopback practice lab.

[![Verify Curriculum References](https://github.com/NullAITech/hacklab-trainer/actions/workflows/ci.yml/badge.svg)](https://github.com/NullAITech/hacklab-trainer/actions/workflows/ci.yml)
[![Modules](https://img.shields.io/badge/Curriculum-32_Modules_%C2%B7_95_Checks-b8f05e?style=flat&labelColor=101414)](#what-it-includes)
[![Live Examples](https://img.shields.io/badge/Sandbox-37_Live_Examples-67d8ef?style=flat&labelColor=101414)](#live-screenshots)
[![License: MIT](https://img.shields.io/badge/License-MIT-e8ece5?style=flat&labelColor=101414)](./LICENSE)

Zero external CDNs. Zero paywalls. Zero cloud accounts. Just `python3 trainer/server.py` and start building.

</div>

---

## Visual Walkthrough (Auto-Playing Demo)

<div align="center">

<img src="./docs/media/showcase.gif" alt="HackLab Trainer animated showcase walkthrough showing install, split workbench, live examples, Python playground, and OffSec drills" width="100%" />

<sub>Full 720p H.264 showcase video available in <a href="./docs/media/showcase.mp4"><code>docs/media/showcase.mp4</code></a></sub>

</div>

---

## 3-Step Visual Guide — What It Does · Install · Use

*Click any slide to view full resolution.*

| 01 · What It Does | 02 · Install in 30 Seconds | 03 · How To Use Daily |
|---|---|---|
| [![Slide 01 — Overview](./docs/media/slide-01-what.png)](./docs/media/slide-01-what.png) | [![Slide 02 — Install](./docs/media/slide-02-install.png)](./docs/media/slide-02-install.png) | [![Slide 03 — Workflow](./docs/media/slide-03-use.png)](./docs/media/slide-03-use.png) |

---

## Quick Start

```bash
git clone https://github.com/NullAITech/hacklab-trainer.git
cd hacklab-trainer
python3 -m pip install -r requirements.txt
python3 trainer/server.py
```

Open **`http://127.0.0.1:8199/`** in your browser.
*(Override the port anytime with `TRAINER_PORT=9000 python3 trainer/server.py`.)*

---

## Live Screenshots

| Split-Pane Guided Workbench (`py00a`) | Interactive Live Examples (`py01`) |
|---|---|
| ![Split-Pane Guided Workbench](./docs/media/screenshot-workbench.png) | ![Interactive Live Examples with inline Python execution](./docs/media/screenshot-examples.png) |
| **Learn Left, Code Right** — Mental Model diagram, 3 Key Takeaways, and line-numbered Python editor side-by-side. | **37 Live Runnable Examples** — Edit and run snippets directly inside lectures with line-by-line notes. |

| Free Python Scratchpad Playground | OffSec Drills + Built-In `/lab/` Target |
|---|---|
| ![Python Scratchpad Playground Drawer](./docs/media/screenshot-playground.png) | ![Port Scanner drill with risograph radar plate and function map](./docs/media/screenshot-drill.png) |
| **Isolated Sandbox Drawer** — Test f-strings, loops, sockets, or `requests` with presets without touching your lesson files. | **Real OffSec Drills** — Threaded port scanner, banner grabber, dir brute-forcer, XSS, and blind SQLi probes. |

<details>
<summary><strong>More Live Views — Built-In Vulnerable <code>/lab/</code> Inspector &amp; Mobile Responsive UI</strong></summary>

| Built-In Loopback Practice Target (`/lab/`) | Mobile Responsive (390px) |
|---|---|
| ![Built-in vulnerable lab target inspector](./docs/media/screenshot-lab.png) | <img src="./docs/media/screenshot-mobile.png" alt="HackLab Trainer mobile responsive layout" width="300" /> |

</details>

---

## What It Includes

- **32 Progressive Modules · 95 Automated Acceptance Checks** across 4 clear stages:
  - **Stage 01 — Python From Zero (`py00a` → `py12`, 14 modules)**: Variables & `print()`, `if/else` & 4-space indentation, `sys.argv`, `int()` math, string cleaning (`split`/`strip`/`join`), lists & loops, FizzBuzz branching, functions & scope, dicts, error/file handling, `argparse` CLIs, JSON & API parsing (`json.loads`), Regular Expressions (`re.findall`), and safe Subprocess & CLI wrapping (`subprocess.run`).
  - **Stage 02 — Pentest Bridge (`net01` → `net04`, 4 modules)**: Raw TCP `socket.connect_ex()` + `requests.get()`, URL & Query Anatomy (`urllib.parse`), Encoding & Hashing 101 (`base64` / `hashlib`), and Concurrent Workers (`ThreadPoolExecutor`).
  - **Stage 03 — OffSec Drills (`day01` → `day10`, 10 modules)**: Threaded TCP Port Scanner, Multi-Port Banner Grabber, HTTP Security Header Auditor, Threaded Directory Brute Forcer, Login Form Credential Tester, Reflected XSS Checker, Time-Based Blind SQLi Probe, CORS & HTTP Methods Auditor, JWT Token Inspector, and Security Log Triage Report.
  - **Stage 04 — AI Security / OWASP LLM (`ai01` → `ai04`, 4 modules)**: Direct Prompt Injection Probe (`OWASP LLM01`), System Prompt Leakage Audit (`OWASP LLM07`), Indirect RAG Document Injection Audit (`OWASP LLM01`), and AI Output & PII Guardrail Tester (`OWASP LLM02` & `LLM06`) — all running deterministically against built-in local `/lab/ai/*` mock endpoints with zero API keys required.
- **Learn Left, Code Right (Split-Pane Workbench)**:
  - **01 Lecture & Examples**: *Why Pentesters Care* bridge, ASCII *Mental Model · Data Flow* diagram, bite-sized lecture cards, ELI5/TECH concept toggle, and **37 live runnable mini-examples** (`POST /api/snippet`) with line-by-line annotations.
  - **02 Task & Build Guide**: Numbered acceptance targets, step-by-step build walkthrough with one-click **COPY STEP**, progressive hints, common pitfalls, and stretch goals.
  - **03 Quiz & Reference**: Interactive multiple-choice understanding checks, reference solution reveal, and a pure-JS **DIFF MY CODE VS REFERENCE** line diff viewer.
- **Line-Numbered Editor + Plain-English Beginner Coach**:
  - Automatically diagnoses beginner snags beneath terminal output: missing `f` prefix (`Hello, {name}!`), bare expressions (`sys.argv[0]`, `len(sys.argv) > 1`), `NameError`, `IndexError`, `IndentationError`, `SyntaxError`, `ValueError`, and `TypeError`.
- **Built-In Free Python Playground & Syntax Cheat Sheet**:
  - Click **PLAYGROUND** in the top bar for an isolated scratchpad with starter presets (`f-strings`, `list + loop`, `socket probe`, `requests GET`).
  - Click **CHEAT SHEET** for a slide-over Python + Pentest + OWASP LLM syntax reference.
  - Click **AUDIT ALL** to run acceptance checks across every script you have saved on disk and persist progress to `.hacklab_progress.json`.
- **Self-Contained Vulnerable Practice Lab (`/lab/`)**:
  - Built directly into `trainer/server.py` (loopback `127.0.0.1` only): `/lab/admin` (200), `/lab/robots.txt` (200), `/lab/.git` (403), `/lab/login` (`admin:letmein`), `/lab/search?q=` (reflected XSS), `/lab/echo?q=` (safe control), `/lab/item?id=` (1.5s sleep blind SQLi), `/lab/itemno?id=` (safe control), `/lab/api/cors` & `/lab/api/safe` (CORS audit), `/lab/jwt/weak` & `/lab/jwt/strong` (JWT inspection), `/lab/logs` (auth log triage), `/lab/ai/chat` & `/lab/ai/chat-safe` (direct prompt injection & prompt leakage), `/lab/ai/rag` & `/lab/ai/rag-safe` (indirect RAG injection), `/lab/ai/filter-weak` & `/lab/ai/filter-safe` (PII/secret/HTML output guardrails), plus built-in HTTP/TCP banner listeners and a silent tarpit port for timeout tests.

---

## Verify Everything (Standalone Test Suite)

Runs all 32 reference solutions against all 95 acceptance checks inside an isolated temp directory using an in-process ephemeral server:

```bash
python3 trainer/tests/verify_references.py
```

---

## Architecture

```text
hacklab-trainer/
├── docs/media/              # Nano Banana hero banner, 3-step visual slides, screenshots, GIF & MP4 showcase
├── trainer/
│   ├── server.py            # Loopback HTTP server, /lab/ & /lab/ai/ sandboxes, banner & tarpit listeners, runner + coach
│   ├── curriculum.py        # Drills day01-day05 + 4-stage curriculum assembly
│   ├── modules_python.py    # Python From Zero (py00a-py09) + Pentest Bridge (net01)
│   ├── modules_web.py       # Web exploitation drills (day06-day07)
│   ├── modules_extra.py     # Expanded Python (py10-py12), Bridge (net02-net04), Drills (day08-day10), AI Security (ai01-ai04)
│   ├── lectures.py          # Mini-lectures, ASCII mental models, runnable examples, cheat sheet (Stages 01-03 core)
│   ├── lectures_extra.py    # Mini-lectures, mental models, and runnable examples for the 13 expanded & AI modules
│   ├── guides.py            # Key takeaways, step-by-step builds, expected runs (core)
│   ├── guides_extra.py      # Key takeaways, step-by-step builds, expected runs (expanded & AI)
│   ├── enrichment.py        # Drill pitfalls, stretch goals, quizzes
│   ├── enrichment_py.py     # Python & bridge pitfalls, stretch goals, quizzes
│   ├── enrichment_extra.py  # Pitfalls, stretch goals, and quizzes for expanded & AI modules
│   ├── static/              # Hermetic vanilla HTML/CSS/JS + 16:9 risograph & motion art plates
│   ├── tests/               # Self-contained CI verification suite (32 modules, 95 checks)
│   └── tools/               # Plate & motion-plate build scripts
├── py08/demo.txt            # File-reader fixture
├── day04/wordlist.txt       # Directory brute-force fixture wordlist
└── day05/{users,passwords}.txt  # Login-form lab fixture lists
```

---

## Authorized Scope & Ethics

Every script in HackLab is strictly for educational practice against:
- `127.0.0.1` (the built-in loopback lab)
- Your own VMs / Docker labs (DVWA, OWASP Juice Shop, Metasploitable)
- Authorized CTF / training platforms (TryHackMe, Hack The Box, PortSwigger Labs)
- Targets with explicit written scope (`--allow-remote`)

---

## Support & Attribution

100% free and open-source under the MIT License.

- Engineered by **Neal Frazier Tech (@1nc0gn30) • NullAI Platform**
- Website: [nullai.tech](https://nullai.tech)
- Support development: [Buy Us a Coffee](https://buy.stripe.com/3cIfZg27PdKo2D64Ocfw40X) · Solana: `GG2eQbVh8ut1BK6j1A2tz7pSySdLpD38BgyEhGcxdXoK`
