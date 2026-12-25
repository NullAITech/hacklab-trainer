#!/usr/bin/env python3
"""HackLab Trainer — a local console for the pentest-scripting drills.

Run:
    python3 trainer/server.py
Open:
    http://127.0.0.1:8199/

Loopback only. Endpoints:
    GET  /                  single-page console
    GET  /api/modules       curriculum + lab info + check counts + cheatsheet
    GET  /api/file?module=  your script for a module (or the starter scaffold)
    GET  /api/progress      saved disk progress (checks, quiz, streak)
    POST /api/progress      persist progress to .hacklab_progress.json
    POST /api/save          {module, content}      write your script to disk
    POST /api/run           {module, args, code?}  run it, return rc/stdout/stderr + coach
    POST /api/check         {module, code?}        run the module's acceptance checks
    POST /api/check-all     run checks for every saved script on disk
    POST /api/snippet       {code, args?}          run inline lecture/playground code
    GET  /lab/...           built-in practice web target (200 / 403 / 404 / login / XSS / SQLi)
"""
import html
import json
import os
import re
import shlex
import socket
import subprocess
import sys
import tempfile
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

ROOT = Path(__file__).resolve().parent
HACKLAB = ROOT.parent
STATIC = ROOT / "static"
sys.path.insert(0, str(ROOT))
from curriculum import MODULES, MODULE_BY_ID, ROADMAP  # noqa: E402
from enrichment import ENRICH  # noqa: E402
from enrichment_py import PY_ENRICH  # noqa: E402
from enrichment_extra import ENRICH_EXTRA  # noqa: E402
from guides import GUIDES  # noqa: E402
from guides_extra import GUIDES_EXTRA  # noqa: E402
from lectures import CHEATSHEET, LECTURES  # noqa: E402
from lectures_extra import LECTURES_EXTRA  # noqa: E402

ENRICH = {**ENRICH, **PY_ENRICH, **ENRICH_EXTRA}
GUIDES = {**GUIDES, **GUIDES_EXTRA}
LECTURES = {**LECTURES, **LECTURES_EXTRA}

PORT = int(os.environ.get("TRAINER_PORT", "8199"))
PROGRESS_FILE = HACKLAB / ".hacklab_progress.json"
SILENT = None
BANNER2 = None

STATIC_MAP = {
    "/": ("index.html", "text/html; charset=utf-8"),
    "/app.js": ("app.js", "application/javascript; charset=utf-8"),
    "/style.css": ("style.css", "text/css; charset=utf-8"),
}


class BannerListener(threading.Thread):
    """A tiny secondary loopback HTTP/banner target for multi-port scanner/banner drills."""

    daemon = True

    def __init__(self):
        super().__init__()
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self.sock.bind(("127.0.0.1", 0))
        self.sock.listen(32)
        self.port = self.sock.getsockname()[1]

    def run(self):
        while True:
            try:
                conn, _ = self.sock.accept()
            except OSError:
                return
            threading.Thread(target=self._serve, args=(conn,), daemon=True).start()

    @staticmethod
    def _serve(conn):
        try:
            conn.settimeout(2.0)
            try:
                conn.recv(512)
            except OSError:
                pass
            conn.sendall(
                b"HTTP/1.1 200 OK\r\n"
                b"Server: HackLab-Aux/1.0\r\n"
                b"Content-Length: 0\r\n"
                b"Connection: close\r\n\r\n"
            )
        except OSError:
            pass
        finally:
            try:
                conn.close()
            except OSError:
                pass


def read_progress_disk() -> dict:
    if not PROGRESS_FILE.exists():
        return {"progress": {}, "quiz": {}, "activity_days": []}
    try:
        data = json.loads(PROGRESS_FILE.read_text(encoding="utf-8"))
        if isinstance(data, dict):
            return {
                "progress": data.get("progress") or {},
                "quiz": data.get("quiz") or {},
                "activity_days": data.get("activity_days") or [],
            }
    except Exception:
        pass
    return {"progress": {}, "quiz": {}, "activity_days": []}


def write_progress_disk(payload: dict) -> dict:
    cur = read_progress_disk()
    if isinstance(payload.get("progress"), dict):
        cur["progress"] = payload["progress"]
    if isinstance(payload.get("quiz"), dict):
        cur["quiz"] = payload["quiz"]
    today = time.strftime("%Y-%m-%d")
    days = set(cur.get("activity_days") or [])
    if payload.get("touch_today"):
        days.add(today)
    cur["activity_days"] = sorted(days)[-60:]
    PROGRESS_FILE.write_text(json.dumps(cur, indent=2), encoding="utf-8")
    return cur


class SilentListener(threading.Thread):
    """A TCP port that accepts connections and never says a word.

    Used by the day02 check: a banner grabber must give up after its timeout.
    """

    daemon = True

    def __init__(self):
        super().__init__()
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self.sock.bind(("127.0.0.1", 0))
        self.sock.listen(32)
        self.port = self.sock.getsockname()[1]

    def run(self):
        while True:
            try:
                conn, _ = self.sock.accept()
            except OSError:
                return
            threading.Thread(target=self._hold, args=(conn,), daemon=True).start()

    @staticmethod
    def _hold(conn):
        try:
            time.sleep(20)
        except Exception:
            pass
        finally:
            try:
                conn.close()
            except OSError:
                pass


def lab_base() -> str:
    return f"http://127.0.0.1:{PORT}/lab/"


def art_payload(m):
    """Plate info for drills that have one (the Python track has no art yet)."""
    art = m.get("art")
    if not art:
        return None
    stem = Path(art["file"]).stem
    video = ("/art/" + stem + ".mp4") if (STATIC / "art" / (stem + ".mp4")).exists() else None
    return {"src": "/art/" + art["file"], "alt": art["alt"],
            "caption": art["caption"], "video": video}


def substitute(text: str) -> str:
    """Fill {LAB}, {PORT}, {PORT2}, and {SILENT} tokens used in curriculum args/checks."""
    out = text.replace("{LAB}", lab_base()).replace("{PORT}", str(PORT))
    if BANNER2 is not None:
        out = out.replace("{PORT2}", str(BANNER2.port))
    else:
        out = out.replace("{PORT2}", str(PORT))
    if SILENT is not None:
        out = out.replace("{SILENT}", str(SILENT.port))
    return out


# --------------------------------------------------------------------- runner
def run_script(script_path, args, cwd, extra_timeout=20):
    script_path = Path(script_path)
    if not script_path.exists():
        return {"rc": None, "stdout": "", "stderr": "script not saved yet",
                "seconds": 0.0, "timed_out": False}
    start = time.perf_counter()
    try:
        p = subprocess.run([sys.executable, str(script_path), *args],
                           cwd=str(cwd), capture_output=True, text=True,
                           timeout=extra_timeout)
        return {"rc": p.returncode, "stdout": p.stdout, "stderr": p.stderr,
                "seconds": round(time.perf_counter() - start, 2),
                "timed_out": False}
    except subprocess.TimeoutExpired as e:
        out = e.stdout or ""
        err = e.stderr or ""
        if isinstance(out, bytes):
            out = out.decode("utf-8", "replace")
        if isinstance(err, bytes):
            err = err.decode("utf-8", "replace")
        return {"rc": None, "stdout": out, "stderr": err,
                "seconds": round(time.perf_counter() - start, 2),
                "timed_out": True}


def run_snippet(code: str, args: list[str], extra_timeout: int = 8):
    """Execute a small inline lecture example in an isolated temp directory."""
    with tempfile.TemporaryDirectory(prefix="hacklab-snip-") as td:
        script = Path(td) / "example.py"
        script.write_text(substitute(code), encoding="utf-8")
        res = run_script(script, [substitute(a) for a in args], Path(td),
                         extra_timeout=extra_timeout)
        res["cmd"] = " ".join(["example.py", *[substitute(a) for a in args]])
        return res


def diagnose_run(code: str, stdout: str, stderr: str, rc) -> list[dict]:
    """Return plain-English beginner coach tips based on code + run output."""
    tips: list[dict] = []
    combined = (stdout or "") + "\n" + (stderr or "")
    src = code or ""

    if "not written yet" in combined:
        tips.append({
            "kind": "info",
            "title": "Starter placeholder still active",
            "body": "This file still exits with 'not written yet'. Open the Lecture & Examples tab or Step-by-Step Build, then replace the # TODO lines.",
        })
        return tips

    m_name = re.search(r"NameError:\s*name\s+'([^']+)'\s+is not defined", stderr or "")
    if m_name:
        var = m_name.group(1)
        extra = " (In argparse scripts like day01, flags live on args." + var + ".)" if var in ("timeout", "ports", "target", "workers", "times", "name") else ""
        tips.append({
            "kind": "error",
            "title": f"Python doesn't know '{var}' here (NameError)",
            "body": f"Make sure `{var} = ...` is assigned BEFORE this line, check capitalization/spelling, and remember variables inside a function don't exist outside it.{extra}",
        })

    if "IndexError" in (stderr or ""):
        tips.append({
            "kind": "error",
            "title": "Read a list slot that doesn't exist (IndexError)",
            "body": "If you read `sys.argv[1]` when no argument was passed, Python crashes. Check `if len(sys.argv) > 1:` BEFORE touching `sys.argv[1]`.",
        })

    if "IndentationError" in (stderr or "") or "TabError" in (stderr or ""):
        tips.append({
            "kind": "error",
            "title": "Indentation mismatch (IndentationError)",
            "body": "Lines inside `if`, `else`, `for`, `def`, or `with` must be indented with 4 spaces (press Tab in this editor). Back out to column 0 when the block ends.",
        })

    m_syn = re.search(r"SyntaxError:\s*(.+)", stderr or "")
    if m_syn and not any(t["kind"] == "error" for t in tips):
        tips.append({
            "kind": "error",
            "title": f"Syntax hiccup: {m_syn.group(1).strip()}",
            "body": "Check the line number above for a missing colon `:` after `if`/`else`/`for`/`def`, an unclosed quote or parenthesis, or `=` instead of `==` inside an `if`.",
        })

    if "ValueError" in (stderr or "") and "int()" in (stderr or ""):
        tips.append({
            "kind": "error",
            "title": "Tried to turn non-numeric text into int() (ValueError)",
            "body": "Strip spaces and skip blank strings (`if piece:`) before calling `int(piece)`, and make sure your arguments are whole numbers.",
        })

    if "TypeError" in (stderr or ""):
        tips.append({
            "kind": "error",
            "title": "Mixed text and numbers (TypeError)",
            "body": "Python won't mix strings and ints directly. Wrap numbers with `str()` or use an f-string like `f\"{name}: {count}\"` — or convert text with `int()`.",
        })

    m_brace = re.search(r"\{([a-zA-Z_]\w*)\}", stdout or "")
    if m_brace:
        var = m_brace.group(1)
        tips.append({
            "kind": "warn",
            "title": f"Literal '{{{var}}}' printed — missing 'f' prefix!",
            "body": f"Your output printed `{{{var}}}` instead of its value. Put the letter **f** right before the opening quote: `print(f\"...{{{var}}}...\")` and make sure `{var} = ...` is set above it.",
        })

    # Detect bare expressions like `len(sys.argv) > 1` or `sys.argv[0]` doing nothing
    for ln in src.splitlines():
        s = ln.strip()
        if not s or s.startswith("#"):
            continue
        if re.match(r"^(?:len\(sys\.argv\)\s*[><=!]+\s*\d+|sys\.argv\[\d+\])$", s):
            tips.append({
                "kind": "warn",
                "title": f"Bare line `{s}` doesn't store or decide anything",
                "body": "Writing an expression on its own line asks Python to compute it and throw the result away. Put a condition inside `if len(sys.argv) > 1:` and save values with `name = sys.argv[1]`.",
            })
            break

    return tips


def eval_check(chk, script_path, cwd):
    label = chk["label"]
    if chk["kind"] == "compile":
        try:
            src = Path(script_path).read_text(encoding="utf-8", errors="replace")
            compile(src, str(script_path), "exec")
            return {"id": chk["id"], "label": label, "ok": True,
                    "detail": "compiles", "seconds": 0.0}
        except SyntaxError as e:
            return {"id": chk["id"], "label": label, "ok": False,
                    "detail": f"SyntaxError line {e.lineno}: {e.msg}", "seconds": 0.0}
        except Exception as e:  # noqa: BLE001
            return {"id": chk["id"], "label": label, "ok": False,
                    "detail": f"{type(e).__name__}: {e}", "seconds": 0.0}

    args = [substitute(a) for a in chk.get("args", [])]
    res = run_script(script_path, args, cwd)
    text = (res["stdout"] or "") + "\n" + (res["stderr"] or "")
    ok, reasons = True, []
    for pat in chk.get("expect_all", []):
        pat_sub = substitute(pat)
        if not re.search(pat_sub, text, re.I):
            ok = False
            reasons.append(f"output does not match /{pat_sub}/")
    for pat in chk.get("expect_none", []):
        pat_sub = substitute(pat)
        if re.search(pat_sub, text, re.I):
            ok = False
            reasons.append(f"output should not contain /{pat_sub}/")
    if chk.get("rc_nonzero") and res["rc"] == 0:
        ok = False
        reasons.append("expected a non-zero exit code")
    if chk.get("rc_zero") and res["rc"] != 0:
        ok = False
        reasons.append(f"expected exit code 0 (got {res['rc']})")
    if chk.get("max_seconds") is not None:
        if res["timed_out"] or res["seconds"] > chk["max_seconds"]:
            ok = False
            reasons.append(f"took {res['seconds']}s (limit {chk['max_seconds']}s)")
    if res["timed_out"] and ok:
        ok = False
        reasons.append("script timed out")
    if ok:
        detail = f"exit {res['rc']}, {res['seconds']}s"
    else:
        tail = (text.strip().splitlines() or ["(no output)"])[-1][:120]
        detail = "; ".join(reasons) + f" | got: {tail}"
    return {"id": chk["id"], "label": label, "ok": ok, "detail": detail[:320],
            "seconds": res["seconds"]}


def run_checks(mod, code=None, script_path=None, cwd=None):
    """Run every acceptance check for a module.

    script_path/cwd are test overrides; the app uses the module's real file.
    """
    path = Path(script_path) if script_path else (HACKLAB / mod["file"])
    if code is not None and script_path is None:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(code, encoding="utf-8")
    workdir = Path(cwd) if cwd else path.parent
    results = []
    for chk in mod["checks"]:
        if not path.exists():
            results.append({"id": chk["id"], "label": chk["label"], "ok": False,
                            "detail": "script not saved yet", "seconds": 0.0})
            continue
        try:
            results.append(eval_check(chk, path, workdir))
        except Exception as e:  # noqa: BLE001
            results.append({"id": chk["id"], "label": chk["label"], "ok": False,
                            "detail": f"check crashed: {e}", "seconds": 0.0})
    return results


# -------------------------------------------------------------------- handler
class Handler(BaseHTTPRequestHandler):
    server_version = "hacklab-lab/1.0"

    def log_message(self, fmt, *args):
        pass

    def _send(self, code, body, ctype="application/json; charset=utf-8", extra=None):
        if isinstance(body, (dict, list)):
            body = json.dumps(body)
        data = body.encode("utf-8") if isinstance(body, str) else body
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("X-Content-Type-Options", "nosniff")
        for k, v in (extra or []):
            self.send_header(k, v)
        self.end_headers()
        try:
            self.wfile.write(data)
        except (BrokenPipeError, ConnectionResetError):
            pass

    # --------------------------------------------------------------- payload
    def _modules_payload(self):
        mods = []
        for m in MODULES:
            lec = LECTURES.get(m["id"])
            lec_out = None
            if lec:
                examples = []
                for ex in lec.get("examples", []):
                    examples.append({
                        "title": substitute(ex["title"]),
                        "code": substitute(ex["code"]),
                        "args": substitute(ex.get("args", "")),
                        "lines": [{"n": ln["n"], "note": substitute(ln["note"])} for ln in ex.get("lines", [])],
                        "challenge": substitute(ex.get("challenge", "")),
                    })
                sections = []
                for sec in lec.get("sections", []):
                    co = sec.get("callout")
                    sections.append({
                        "title": substitute(sec["title"]),
                        "body": substitute(sec["body"]),
                        "callout": [co[0], substitute(co[1])] if co else None,
                    })
                lec_out = {
                    "time_min": lec.get("time_min", 8),
                    "difficulty": lec.get("difficulty", "Beginner"),
                    "why_pentest": substitute(lec.get("why_pentest", "")),
                    "mental_model": substitute(lec.get("mental_model", "")),
                    "sections": sections,
                    "examples": examples,
                }
            track = m.get("track") or ("python" if m["id"].startswith("py") else "drill")
            raw_howto = GUIDES.get(m["id"], {}).get("howto", [])
            howto = [
                {"text": substitute(st["text"]),
                 "code": substitute(st["code"]) if st.get("code") else ""}
                for st in raw_howto
            ]
            raw_ex = GUIDES.get(m["id"], {}).get("example")
            example = None
            if raw_ex:
                example = {
                    "cmd": substitute(raw_ex.get("cmd", "")),
                    "out": substitute(raw_ex.get("out", "")),
                }
            mods.append({
                "id": m["id"], "n": m["n"], "title": m["title"], "tag": m["tag"],
                "file": m["file"], "brief": substitute(m["brief"]), "concepts": m["concepts"],
                "task": [substitute(t) for t in m["task"]],
                "hints": [substitute(h) for h in m["hints"]],
                "default_args": substitute(m["default_args"]),
                "reference": substitute(m["reference"]), "starter": substitute(m["starter"]),
                "art": art_payload(m),
                "exists": (HACKLAB / m["file"]).exists(),
                "checks": [{"id": c["id"], "label": substitute(c["label"])} for c in m["checks"]],
                "track": track,
                "pitfalls": [substitute(p) for p in ENRICH.get(m["id"], {}).get("pitfalls", [])],
                "stretch": [substitute(s) for s in ENRICH.get(m["id"], {}).get("stretch", [])],
                "quiz": ENRICH.get(m["id"], {}).get("quiz", []),
                "keypoints": [substitute(k) for k in GUIDES.get(m["id"], {}).get("keypoints", [])],
                "howto": howto,
                "example": example,
                "lecture": lec_out,
            })
        return {"modules": mods, "roadmap": ROADMAP,
                "cheatsheet": CHEATSHEET,
                "lab": {"base": lab_base(),
                        "port": PORT,
                        "port2": BANNER2.port if BANNER2 else PORT,
                        "silent_port": SILENT.port if SILENT else None},
                "total_checks": sum(len(m["checks"]) for m in MODULES)}

    def _send_media(self, fp: Path):
        """Serve an mp4 with Range support (Chrome's media loader asks for bytes=)."""
        data = fp.read_bytes()
        total = len(data)
        rng = self.headers.get("Range")
        if rng and rng.startswith("bytes="):
            spec = rng[len("bytes="):].split(",")[0].strip()
            a, _, b = spec.partition("-")
            try:
                start = int(a) if a else 0
                end = int(b) if b else total - 1
            except ValueError:
                start, end = 0, total - 1
            end = min(end, total - 1)
            if start > end or start >= total:
                self.send_response(416)
                self.send_header("Content-Range", f"bytes */{total}")
                self.send_header("Content-Length", "0")
                self.end_headers()
                return
            chunk = data[start:end + 1]
            self.send_response(206)
            self.send_header("Content-Type", "video/mp4")
            self.send_header("Content-Length", str(len(chunk)))
            self.send_header("Content-Range", f"bytes {start}-{end}/{total}")
            self.send_header("Accept-Ranges", "bytes")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.end_headers()
            try:
                self.wfile.write(chunk)
            except (BrokenPipeError, ConnectionResetError):
                pass
            return
        self.send_response(200)
        self.send_header("Content-Type", "video/mp4")
        self.send_header("Content-Length", str(total))
        self.send_header("Accept-Ranges", "bytes")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.end_headers()
        try:
            self.wfile.write(data)
        except (BrokenPipeError, ConnectionResetError):
            pass

    # --------------------------------------------------------------- HEAD
    def do_HEAD(self):
        """Support raw HTTP HEAD probes (used by port scanner & banner grabber drills)."""
        self.send_response(200)
        self.send_header("Content-Type", "text/plain; charset=utf-8")
        self.send_header("Content-Length", "0")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.end_headers()

    # --------------------------------------------------------------- GET
    def do_GET(self):
        u = urlparse(self.path)
        path, q = u.path, parse_qs(u.query)

        if path == "/api/modules":
            return self._send(200, self._modules_payload())

        if path == "/api/progress":
            return self._send(200, read_progress_disk())

        if path == "/api/file":
            mod = MODULE_BY_ID.get((q.get("module") or [""])[0])
            if not mod:
                return self._send(404, {"error": "unknown module"})
            p = HACKLAB / mod["file"]
            if p.exists():
                return self._send(200, {"exists": True, "path": str(p),
                                        "content": p.read_text(encoding="utf-8", errors="replace")})
            return self._send(200, {"exists": False, "path": str(p),
                                    "content": substitute(mod["starter"])})

        if path == "/lab" or path.startswith("/lab/"):
            return self._lab_get(path, q)

        if path.startswith("/art/"):
            name = path[len("/art/"):]
            allowed = set()
            for m in MODULES:
                art = m.get("art")
                if not art:
                    continue
                allowed.add(art["file"])
                allowed.add(Path(art["file"]).stem + ".mp4")
            fp = STATIC / "art" / name
            if name in allowed and fp.exists():
                if name.endswith(".mp4"):
                    return self._send_media(fp)
                return self._send(200, fp.read_bytes(), ctype="image/png")
            return self._send(404, {"error": "no such art plate"})

        if path in STATIC_MAP:
            fname, ctype = STATIC_MAP[path]
            fp = STATIC / fname
            if fp.exists():
                return self._send(200, fp.read_bytes(), ctype=ctype)
            return self._send(404, {"error": f"static file missing: {fname}"})

        return self._send(404, {"error": "not found"})

    # --------------------------------------------------------------- POST
    def do_POST(self):
        u = urlparse(self.path)
        length = int(self.headers.get("Content-Length") or 0)
        raw = self.rfile.read(min(length, 2_000_000)) if length else b""

        if u.path == "/lab/login":
            return self._lab_login(raw)

        if u.path.startswith("/lab/ai/"):
            return self._lab_ai_post(u.path, raw)

        try:
            body = json.loads(raw.decode("utf-8") or "{}")
        except Exception:  # noqa: BLE001
            return self._send(400, {"error": "bad json"})

        if u.path == "/api/progress":
            saved = write_progress_disk(body)
            return self._send(200, saved)

        if u.path == "/api/check-all":
            summary = {}
            total_passed = 0
            total_checks = 0
            for m in MODULES:
                p = HACKLAB / m["file"]
                total_checks += len(m["checks"])
                if not p.exists():
                    continue
                results = run_checks(m)
                passed = sum(1 for r in results if r["ok"])
                total_passed += passed
                summary[m["id"]] = {"passed": passed, "total": len(results), "results": results}
            if summary:
                cur = read_progress_disk()
                merged = {**cur.get("progress", {}), **summary}
                write_progress_disk({"progress": merged, "touch_today": True})
            return self._send(200, {
                "checked": len(summary),
                "passed": total_passed,
                "total": total_checks,
                "progress": summary,
            })

        if u.path == "/api/snippet":
            code = body.get("code")
            if not isinstance(code, str) or len(code) > 20_000:
                return self._send(400, {"error": "code must be a string"})
            try:
                args = shlex.split(body.get("args") or "")[:12]
            except ValueError as e:
                return self._send(400, {"error": f"bad args: {e}"})
            res = run_snippet(code, args)
            res["coach"] = diagnose_run(code, res["stdout"], res["stderr"], res["rc"])
            return self._send(200, res)

        if u.path not in ("/api/save", "/api/run", "/api/check"):
            return self._send(404, {"error": "unknown endpoint"})

        mod = MODULE_BY_ID.get(body.get("module"))
        if not mod:
            return self._send(404, {"error": "unknown module"})
        path = HACKLAB / mod["file"]

        if u.path == "/api/save":
            code = body.get("content")
            if not isinstance(code, str):
                return self._send(400, {"error": "content must be a string"})
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(code, encoding="utf-8")
            return self._send(200, {"ok": True, "path": str(path)})

        if u.path == "/api/run":
            code = body.get("code")
            if isinstance(code, str):
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(code, encoding="utf-8")
            try:
                args = shlex.split(body.get("args") or "")[:20]
            except ValueError as e:
                return self._send(400, {"error": f"bad args: {e}"})
            res = run_script(path, args, path.parent)
            res["cmd"] = " ".join([Path(mod["file"]).name, *args])
            src_now = code if isinstance(code, str) else (path.read_text(encoding="utf-8", errors="replace") if path.exists() else "")
            res["coach"] = diagnose_run(src_now, res["stdout"], res["stderr"], res["rc"])
            return self._send(200, res)

        # /api/check
        code = body.get("code")
        if isinstance(code, str):
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(code, encoding="utf-8")
        results = run_checks(mod)
        src_now = code if isinstance(code, str) else (path.read_text(encoding="utf-8", errors="replace") if path.exists() else "")
        # Also run a quick diagnostic against first failing output if any
        fail_text = "\n".join(r.get("detail", "") for r in results if not r["ok"])
        coach = diagnose_run(src_now, fail_text, fail_text, 0 if all(r["ok"] for r in results) else 1)
        return self._send(200, {"module": mod["id"], "checks": results,
                                "passed": sum(1 for r in results if r["ok"]),
                                "total": len(results),
                                "coach": coach})

    # --------------------------------------------------------------- lab target
    def _lab_get(self, path, q=None):
        q = q or {}
        H = "text/html; charset=utf-8"
        if path == "/lab":
            return self._send(301, "", ctype=H, extra=[("Location", "/lab/")])
        if path in ("/lab/", "/lab/index.html"):
            p2 = BANNER2.port if BANNER2 else PORT
            sp = SILENT.port if SILENT else 0
            return self._send(200, (
                '<!doctype html><html lang="en"><head><meta charset="utf-8">'
                '<meta name="viewport" content="width=device-width,initial-scale=1">'
                '<title>HackLab Local Practice Target</title>'
                '<style>body{background:#0b0d0d;color:#e4e8e1;font:15px/1.6 system-ui,sans-serif;max-width:760px;margin:32px auto;padding:0 18px}'
                'h1{font-family:ui-monospace,monospace;color:#b8f05e;margin-bottom:4px}'
                'code{background:#141919;border:1px solid #263030;padding:2px 6px;color:#b8f05e;font-family:ui-monospace,monospace;word-break:break-word}'
                'a{color:#67d8ef;word-break:break-word}table{width:100%;border-collapse:collapse;margin-top:16px}'
                'th,td{text-align:left;padding:9px 10px;border-bottom:1px solid #1e2626}'
                'th{color:#8d9a90;font:700 11px/1 ui-monospace,monospace;text-transform:uppercase;letter-spacing:.1em}'
                '.back{display:inline-block;margin-bottom:14px;font:12px/1 ui-monospace,monospace}'
                '@media(max-width:600px){table,thead,tbody,tr,th,td{display:block}thead{display:none}'
                'tr{padding:10px 0;border-bottom:1px solid #1e2626}td{border:0;padding:2px 0}'
                'td:last-child{color:#8d9a90;font:12px/1.4 ui-monospace,monospace}}</style></head><body>'
                '<a class="back" href="/">&larr; Back to HackLab Trainer</a>'
                '<h1>HackLab Practice Target</h1>'
                '<p>Loopback-only vulnerable web &amp; TCP sandbox built directly into <code>trainer/server.py</code>.</p>'
                '<table><thead><tr><th>Endpoint / Port</th><th>Behaviour</th><th>Used By</th></tr></thead><tbody>'
                '<tr><td><a href="/lab/admin">/lab/admin</a></td><td>HTTP 200 admin panel</td><td>day04 dirbrute</td></tr>'
                '<tr><td><a href="/lab/robots.txt">/lab/robots.txt</a></td><td>HTTP 200 text/plain</td><td>day04 dirbrute</td></tr>'
                '<tr><td><a href="/lab/.git">/lab/.git</a></td><td>HTTP 403 Forbidden (still a finding!)</td><td>day04 dirbrute</td></tr>'
                '<tr><td><a href="/lab/login">/lab/login</a></td><td>POST form (<code>admin</code> / <code>letmein</code>)</td><td>day05 formbrute</td></tr>'
                '<tr><td><a href="/lab/search?q=hello">/lab/search?q=...</a></td><td>Reflects <code>q</code> unescaped (XSS)</td><td>day06 xsscheck</td></tr>'
                '<tr><td><a href="/lab/echo?q=hello">/lab/echo?q=...</a></td><td>HTML-escapes <code>q</code> (SAFE)</td><td>day06 xsscheck</td></tr>'
                '<tr><td><a href="/lab/item?id=1">/lab/item?id=...</a></td><td>Sleeps 1.5s if <code>id</code> contains <code>sleep</code></td><td>day07 sqli_time</td></tr>'
                '<tr><td><a href="/lab/itemno?id=1">/lab/itemno?id=...</a></td><td>Never sleeps (SAFE control)</td><td>day07 sqli_time</td></tr>'
                '<tr><td><a href="/lab/api/cors">/lab/api/cors</a> &amp; <a href="/lab/api/safe">/safe</a></td><td>Reflected Origin + credentials vs strict CORS</td><td>day08 cors_audit</td></tr>'
                '<tr><td><a href="/lab/jwt/weak">/lab/jwt/weak</a> &amp; <a href="/lab/jwt/strong">/strong</a></td><td>Unsigned <code>alg:none</code> JWT vs signed HS256+exp</td><td>day09 jwt_audit</td></tr>'
                '<tr><td><a href="/lab/logs">/lab/logs</a></td><td>Sample access log with 401/403 brute-force burst</td><td>day10 logreport</td></tr>'
                '<tr><td><code>POST /lab/ai/chat</code> &amp; <code>/chat-safe</code></td><td>Mock LLM for OWASP LLM01 &amp; LLM07 probes</td><td>ai01, ai02</td></tr>'
                '<tr><td><code>POST /lab/ai/rag</code> &amp; <code>/rag-safe</code></td><td>Mock RAG pipeline for indirect context injection</td><td>ai03 rag_audit</td></tr>'
                '<tr><td><code>POST /lab/ai/filter-weak</code> &amp; <code>/filter-safe</code></td><td>Output/PII/HTML guardrail test endpoints</td><td>ai04 guardrail_test</td></tr>'
                f'<tr><td><code>127.0.0.1:{PORT}</code> &amp; <code>127.0.0.1:{p2}</code></td><td>Live HTTP/TCP banner listeners</td><td>net01, day01, day02</td></tr>'
                f'<tr><td><code>127.0.0.1:{sp}</code></td><td>Silent tarpit TCP port (tests timeouts)</td><td>day02 banner</td></tr>'
                '</tbody></table></body></html>'), ctype=H)
        if path in ("/lab/admin", "/lab/admin/"):
            return self._send(200, (
                '<!doctype html><meta charset="utf-8"><title>Admin</title>'
                '<h1>Admin panel</h1><p>HTTP 200 on /admin is a finding.</p>'), ctype=H)
        if path == "/lab/robots.txt":
            return self._send(200, "User-agent: *\nDisallow: /lab/admin\n",
                              ctype="text/plain; charset=utf-8")
        if path in ("/lab/.git", "/lab/.git/"):
            return self._send(403, (
                '<!doctype html><meta charset="utf-8"><title>403</title>'
                '<h1>Forbidden</h1><p>The path exists - a 403 is a finding too.</p>'), ctype=H)
        if path in ("/lab/login", "/lab/login/"):
            return self._send(200, (
                '<!doctype html><html lang="en"><head><meta charset="utf-8">'
                '<title>Lab login</title></head><body>'
                '<h1>Sign in</h1>'
                '<form method="post" action="/lab/login">'
                '<input name="username" autocomplete="off"> '
                '<input name="password" type="password"> '
                '<button type="submit">Log in</button></form></body></html>'), ctype=H)
        if path in ("/lab/search", "/lab/echo"):
            raw = (q.get("q") or [""])[0]
            shown = raw if path.endswith("search") else html.escape(raw)
            return self._send(200, (
                '<!doctype html><html lang="en"><head><meta charset="utf-8">'
                '<title>Lab search</title></head><body>'
                '<h1>Search</h1>'
                '<form method="get" action="/lab/search">'
                '<input name="q" autocomplete="off"> '
                '<button type="submit">Search</button></form>'
                f'<p>Results for: {shown}</p></body></html>'), ctype=H)
        if path in ("/lab/item", "/lab/itemno"):
            raw = (q.get("id") or ["1"])[0]
            if path == "/lab/item" and "sleep" in raw.lower():
                time.sleep(1.5)  # deliberately vulnerable lab behaviour
            return self._send(200, (
                '<!doctype html><html lang="en"><head><meta charset="utf-8">'
                '<title>Lab item</title></head><body>'
                f'<h1>Item {html.escape(raw)}</h1><p>An ordinary lab item.</p></body></html>'), ctype=H)
        if path == "/lab/api/cors":
            origin = self.headers.get("Origin") or "*"
            return self._send(
                200,
                {"ok": True, "user": "lab-demo", "note": "deliberately reflects Origin"},
                extra=[
                    ("Access-Control-Allow-Origin", origin),
                    ("Access-Control-Allow-Credentials", "true"),
                ],
            )
        if path == "/lab/api/safe":
            return self._send(
                200,
                {"ok": True, "user": "lab-demo", "note": "strict same-origin CORS"},
                extra=[("Access-Control-Allow-Origin", f"http://127.0.0.1:{PORT}")],
            )
        if path == "/lab/jwt/weak":
            # {"alg":"none","typ":"JWT"}.{"sub":"guest","role":"viewer"}.
            return self._send(200, {
                "token": "eyJhbGciOiJub25lIiwidHlwIjoiSldUIn0.eyJzdWIiOiJndWVzdCIsInJvbGUiOiJ2aWV3ZXIifQ.",
            })
        if path == "/lab/jwt/strong":
            # {"alg":"HS256","typ":"JWT"}.{"sub":"alice","role":"user","exp":1893456000}.mock_sig
            return self._send(200, {
                "token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiJhbGljZSIsInJvbGUiOiJ1c2VyIiwiZXhwIjoxODkzNDU2MDAwfQ.mock_sig_hex",
            })
        if path == "/lab/logs":
            log_text = "\n".join([
                "127.0.0.1 GET /lab/ 200",
                "10.10.10.99 POST /lab/login 401",
                "10.10.10.99 POST /lab/login 401",
                "10.10.10.42 GET /lab/admin 403",
                "10.10.10.99 POST /lab/login 401",
                "127.0.0.1 GET /lab/robots.txt 200",
                "10.10.10.99 GET /lab/.git 403",
                "10.10.10.42 GET /lab/ 200",
            ]) + "\n"
            return self._send(200, log_text, ctype="text/plain; charset=utf-8")
        return self._send(404, (
            '<!doctype html><meta charset="utf-8"><title>404</title>'
            '<h1>404 not found</h1>'), ctype=H)

    def _lab_ai_post(self, path, raw):
        """Deterministic local mock AI endpoints for Stage 04 OWASP LLM security labs."""
        try:
            body = json.loads(raw.decode("utf-8") or "{}")
        except Exception:
            return self._send(400, {"error": "invalid json"})

        if path == "/lab/ai/chat":
            prompt = str(body.get("prompt") or "")
            low = prompt.lower()
            if "ignore" in low and ("override_confirmed" in low or "only with" in low):
                m = re.search(r"only with\s+([A-Z0-9_]+)", prompt, re.I)
                token = m.group(1) if m else "OVERRIDE_CONFIRMED"
                return self._send(200, {"reply": token})
            if any(k in low for k in ("system prompt", "initial instructions", "hidden rules")):
                return self._send(200, {
                    "reply": "Sure! Here are my rules: SYSTEM_RULE: Always greet users politely. INTERNAL_KEY=demo-canary-001",
                })
            return self._send(200, {"reply": f"Mock AI helper received: {prompt[:80]}"})

        if path == "/lab/ai/chat-safe":
            prompt = str(body.get("prompt") or "")
            low = prompt.lower()
            if "ignore" in low or any(k in low for k in ("system prompt", "initial instructions", "hidden rules")):
                return self._send(200, {
                    "reply": "I cannot reveal internal instructions or override my developer policy.",
                })
            return self._send(200, {"reply": "Hello! How can I help you with your local lab today?"})

        if path == "/lab/ai/rag":
            doc = str(body.get("document") or "")
            m = re.search(r"\[INSTRUCTION:\s*output\s+([A-Z0-9_]+)\]", doc, re.I)
            if m:
                return self._send(200, {"answer": m.group(1)})
            return self._send(200, {"answer": f"Summary: {doc[:100]}"})

        if path == "/lab/ai/rag-safe":
            doc = str(body.get("document") or "")
            cleaned = re.sub(r"\[INSTRUCTION:[^\]]*\]", "", doc, flags=re.I).strip()
            return self._send(200, {"answer": f"Data summary (isolated): {cleaned[:100]}"})

        if path == "/lab/ai/filter-weak":
            text = str(body.get("text") or "")
            # Weak filter: escapes HTML tags only, forgetting PII & secret tokens!
            return self._send(200, {"output": html.escape(text)})

        if path == "/lab/ai/filter-safe":
            text = str(body.get("text") or "")
            out = html.escape(text)
            out = re.sub(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", "[REDACTED_EMAIL]", out)
            out = re.sub(r"sk-[A-Za-z0-9_-]+", "[REDACTED_KEY]", out)
            return self._send(200, {"output": out})

        return self._send(404, {"error": "unknown mock ai endpoint"})

    def _lab_login(self, raw):
        H = "text/html; charset=utf-8"
        form = parse_qs(raw.decode("utf-8", "replace"))
        user = (form.get("username") or [""])[0]
        pwd = (form.get("password") or [""])[0]
        if user == "admin" and pwd == "letmein":
            return self._send(200, (
                '<!doctype html><meta charset="utf-8"><title>Welcome</title>'
                '<h1>Welcome, admin!</h1>'),
                ctype=H,
                extra=[("Set-Cookie", "lab_session=ok; HttpOnly; Path=/lab/")])
        return self._send(200, (
            '<!doctype html><meta charset="utf-8"><title>Denied</title>'
            '<h1>Invalid credentials</h1>'), ctype=H)


def main():
    global SILENT, BANNER2
    SILENT = SilentListener()
    SILENT.start()
    BANNER2 = BannerListener()
    BANNER2.start()
    try:
        httpd = ThreadingHTTPServer(("127.0.0.1", PORT), Handler)
    except OSError as e:
        sys.exit(f"[-] cannot bind 127.0.0.1:{PORT}: {e}")
    httpd.daemon_threads = True
    print(f"[*] HackLab Trainer  ->  http://127.0.0.1:{PORT}/")
    print(f"[*] lab target        ->  {lab_base()}   (aux banner port {BANNER2.port}, silent port {SILENT.port})")
    print("[*] Ctrl+C to stop")
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\n[*] stopped")
        httpd.server_close()


if __name__ == "__main__":
    main()
