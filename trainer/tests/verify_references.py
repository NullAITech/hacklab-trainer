#!/usr/bin/env python3
"""Run every module's reference solution through its acceptance checks in a temp dir.

Completely self-contained: starts an ephemeral loopback trainer server + auxiliary
banner listener + silent tarpit listener in-process, so this works in CI or on any
fresh clone without needing external ports or a pre-running server.

Never touches the learner's own files in ~/hacklab.
Usage: python3 trainer/tests/verify_references.py
"""
import shutil
import sys
import tempfile
import threading
from http.server import ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import server  # noqa: E402
from curriculum import MODULES  # noqa: E402


def main() -> int:
    server.SILENT = server.SilentListener()
    server.SILENT.start()
    server.BANNER2 = server.BannerListener()
    server.BANNER2.start()

    httpd = ThreadingHTTPServer(("127.0.0.1", 0), server.Handler)
    httpd.daemon_threads = True
    server.PORT = httpd.server_address[1]
    t = threading.Thread(target=httpd.serve_forever, daemon=True)
    t.start()

    ok_all = True
    try:
        with tempfile.TemporaryDirectory() as tmp:
            td = Path(tmp)
            for mod in MODULES:
                work = td / mod["id"]
                work.mkdir()
                script = work / Path(mod["file"]).name
                script.write_text(server.substitute(mod["reference"]), encoding="utf-8")
                # sibling fixture files the checks refer to (wordlists / demo.txt)
                src_dir = server.HACKLAB / Path(mod["file"]).parent
                if src_dir.exists():
                    for f in src_dir.iterdir():
                        if f.is_file() and f.suffix == ".txt":
                            shutil.copy(f, work / f.name)
                results = server.run_checks(mod, script_path=script, cwd=work)
                for r in results:
                    mark = "PASS" if r["ok"] else "FAIL"
                    print(f"{mark}  {mod['id']:<6} {r['id']:<10} {r['label']}  [{r['detail']}]")
                    ok_all = ok_all and r["ok"]
    finally:
        httpd.shutdown()
        httpd.server_close()

    print("\nALL REFERENCES PASS" if ok_all else "\nSOME CHECKS FAILED")
    return 0 if ok_all else 1


if __name__ == "__main__":
    raise SystemExit(main())
