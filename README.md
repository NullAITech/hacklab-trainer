# HackLab Trainer

**Zero-to-Hero Python & Pentest-Scripting Console** — a 100% local, open-access, hermetic web workbench that teaches complete beginners Python syntax and walks them straight into writing real offensive-security tooling against a built-in loopback practice lab.

Zero external CDNs. Zero paywalls. Zero cloud accounts. Just `python3 trainer/server.py` and start building.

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

## What It Includes

- **19 Progressive Modules · 61 Automated Acceptance Checks** across 3 clear stages:
  - **Stage 01 — Python From Zero (`py00a` → `py09`)**: Variables & `print()`, `if/else` & 4-space indentation, `sys.argv`, `int()` math, string cleaning (`split`/`strip`/`join`), lists & loops, FizzBuzz branching, functions & scope, dicts, error/file handling, and `argparse` CLIs.
  - **Stage 02 — Pentest Bridge (`net01`)**: Raw TCP `socket.connect_ex()` + `requests.get()` against the live local lab.
  - **Stage 03 — OffSec Drills (`day01` → `day07`)**: Threaded TCP Port Scanner, Multi-Port Banner Grabber, HTTP Security Header Auditor, Threaded Directory Brute Forcer, Login Form Credential Tester, Reflected XSS Checker, and Time-Based Blind SQLi Probe.
- **Learn Left, Code Right (Split-Pane Workbench)**:
  - **01 Lecture & Examples**: *Why Pentesters Care* bridge, ASCII *Mental Model · Data Flow* diagram, bite-sized lecture cards, ELI5/TECH concept toggle, and **24 live runnable mini-examples** (`POST /api/snippet`) with line-by-line annotations.
  - **02 Task & Build Guide**: Numbered acceptance targets, step-by-step build walkthrough with one-click **COPY STEP**, progressive hints, common pitfalls, and stretch goals.
  - **03 Quiz & Reference**: Interactive multiple-choice understanding checks, reference solution reveal, and a pure-JS **DIFF MY CODE VS REFERENCE** line diff viewer.
- **Line-Numbered Editor + Plain-English Beginner Coach**:
  - Automatically diagnoses beginner snags beneath terminal output: missing `f` prefix (`Hello, {name}!`), bare expressions (`sys.argv[0]`, `len(sys.argv) > 1`), `NameError`, `IndexError`, `IndentationError`, `SyntaxError`, `ValueError`, and `TypeError`.
- **Built-In Free Python Playground & Syntax Cheat Sheet**:
  - Click **PLAYGROUND** in the top bar for an isolated scratchpad with starter presets (`f-strings`, `list + loop`, `socket probe`, `requests GET`).
  - Click **CHEAT SHEET** for a slide-over Python + Pentest syntax reference.
  - Click **AUDIT ALL** to run acceptance checks across every script you have saved on disk and persist progress to `.hacklab_progress.json`.
- **Self-Contained Vulnerable Practice Lab (`/lab/`)**:
  - Built directly into `trainer/server.py` (loopback `127.0.0.1` only): `/lab/admin` (200), `/lab/robots.txt` (200), `/lab/.git` (403), `/lab/login` (`admin:letmein`), `/lab/search?q=` (reflected XSS), `/lab/echo?q=` (safe control), `/lab/item?id=` (1.5s sleep blind SQLi), `/lab/itemno?id=` (safe control), plus built-in HTTP/TCP banner listeners and a silent tarpit port for timeout tests.

---

## Verify Everything (Standalone Test Suite)

Runs all 19 reference solutions against all 61 acceptance checks inside an isolated temp directory using an in-process ephemeral server:

```bash
python3 trainer/tests/verify_references.py
```

---

## Architecture

```text
hacklab-trainer/
├── trainer/
│   ├── server.py            # Loopback HTTP server, /lab/ sandbox, banner & tarpit listeners, runner + coach
│   ├── curriculum.py        # Drills day01-day05 + roadmap
│   ├── modules_python.py    # Python From Zero (py00a-py09) + Pentest Bridge (net01)
│   ├── modules_web.py       # Web exploitation drills (day06-day07)
│   ├── lectures.py          # Mini-lectures, ASCII mental models, 24 runnable examples, cheat sheet
│   ├── guides.py            # Key takeaways, step-by-step builds, expected runs
│   ├── enrichment.py        # Drill pitfalls, stretch goals, quizzes
│   ├── enrichment_py.py     # Python & bridge pitfalls, stretch goals, quizzes
│   ├── static/              # Hermetic vanilla HTML/CSS/JS + 16:9 risograph & motion art plates
│   ├── tests/               # Self-contained CI verification suite (61 checks)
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
