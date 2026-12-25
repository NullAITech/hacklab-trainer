"""HackLab Trainer curriculum — drills, explanations, hints, references, checks.

Tokens usable in default_args / check args:
    {LAB}     -> http://127.0.0.1:<trainer-port>/lab/
    {SILENT}  -> a TCP port that accepts a connection and never says anything
"""

ROADMAP = [
    "Nmap XML -> JSON report",
    "Subdomain enumerator (DNS + crt.sh)",
    "HTTP method & status probe",
    "Rebuild the scanner in Go",
    "pwn warm-up: buffer overflow in C",
]

MODULES = [
    # ------------------------------------------------------------------ 01
    {
        "id": "day01",
        "n": 1,
        "title": "Port Scanner",
        "tag": "sockets / threading / argparse",
        "file": "day01/portscanner.py",
        "art": {"file": "day01.png",
                "alt": "Radar dial with a sweep arm above a grid of tiny ports, a handful glowing green",
                "caption": "PLATE 01 - sweep over the port field"},
        "brief": (
            "A port scanner asks one question thousands of times: is anything listening "
            "here? It is the first tool of every engagement because it turns a black box "
            "into a map. Your script already exists - the checks below tell you what still "
            "needs fixing (look at the banner check). New to Python? Do Stage 01 "
            "(Python From Zero) and Stage 02 (Networking & HTTP 101) first - they "
            "teach every line this script uses."
        ),
        "concepts": [
            {
                "term": "Socket",
                "eli5": "A socket is one end of a phone line. socket.socket(socket.AF_INET, "
                        "socket.SOCK_STREAM) means: IPv4 numbers (AF_INET), reliable TCP (SOCK_STREAM).",
                "tech": "AF_INET = IPv4, SOCK_STREAM = TCP. connect_ex((ip, port)) returns 0 on "
                        "success or an errno int on failure; connect() raises an exception instead.",
            },
            {
                "term": "connect_ex vs connect",
                "eli5": "connect() blows up on a closed port. connect_ex() just answers with a "
                        "number - 0 means the door opened. Better for scanning, because closed "
                        "ports are normal.",
                "tech": "connect_ex returns errno: 0 = handshake completed, 111 = refused, "
                        "110 = timed out.",
            },
            {
                "term": "Timeout",
                "eli5": "settimeout(seconds): how long you hold the phone after dialing before "
                        "hanging up. Without it a silent port can hang you forever.",
                "tech": "s.settimeout(t) makes connect/send/recv raise TimeoutError (subclass "
                        "of OSError in 3.12) if no answer arrives in time.",
            },
            {
                "term": "Threads",
                "eli5": "Checking 1000 ports one at a time is 1000 waits in a row. A thread pool "
                        "checks 100 at once and hands you answers as they finish.",
                "tech": "ThreadPoolExecutor(max_workers=w) + as_completed(futures). Network "
                        "waits release the GIL, so threads are the right tool for I/O-bound work.",
            },
            {
                "term": "Banner",
                "eli5": "The first line a service says when you connect. "
                        "'SSH-2.0-OpenSSH_9.6' hands you the software and version - free intel. "
                        "Trouble is, HTTP servers stay silent until you ask.",
                "tech": "SSH/FTP/SMTP/MySQL speak first. HTTP does not: you must send "
                        "b'HEAD / HTTP/1.0\\r\\n\\r\\n' (the blank line ends the request) before "
                        "recv() returns anything.",
            },
            {
                "term": "Scope guard",
                "eli5": "Only touch what you are allowed to touch. is_loopback / is_private keep "
                        "your script on your machine and your lab.",
                "tech": "ipaddress.ip_address(ip).is_loopback or .is_private; public targets "
                        "need an explicit --allow-remote (written scope only).",
            },
        ],
        "task": [
            "Keep the CLI: target, -p/--ports, -t/--timeout, -w/--workers, --allow-remote.",
            "Print one line per open port containing the port number and the word open.",
            "Refuse any public IP unless --allow-remote is given.",
            "For each open port, grab the banner: send b\"HEAD / HTTP/1.0\\r\\n\\r\\n\", "
            "recv(1024), print the first line.",
            "Pass the -t timeout into the banner helper - never hard-code 5s.",
        ],
        "hints": [
            "grab_banner needs a timeout argument: s.settimeout(timeout) instead of 5, and the "
            "call becomes grab_banner(ip, port, args.timeout).",
            "HTTP servers do not speak first. Right after connect(), call "
            "s.sendall(b\"HEAD / HTTP/1.0\\r\\n\\r\\n\") and then recv(1024).",
            "A bare except Exception turns your own typos into 'network errors'. except OSError "
            "covers refused connections and timeouts (TimeoutError is an OSError).",
        ],
        "default_args": "127.0.0.1 -p {PORT} -t 0.5",
        "starter": "#!/usr/bin/env python3\n"
                   "\"\"\"Day 01 - threaded TCP port scanner (see the task list).\"\"\"\n\n"
                   "if __name__ == \"__main__\":\n    raise SystemExit(\"not written yet\")\n",
        "reference": r'''#!/usr/bin/env python3
"""Day 01 - threaded TCP port scanner with banner grabbing.

Usage:
    python3 portscanner.py 127.0.0.1
    python3 portscanner.py 127.0.0.1 -p 1-1024 -t 0.5 -w 200
    python3 portscanner.py 192.168.1.20 -p 80,443,8080 --allow-remote
"""
import argparse
import ipaddress
import socket
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed

COMMON = [21, 22, 23, 25, 53, 80, 110, 111, 135, 139, 143, 443, 445, 993,
          995, 1723, 3306, 3389, 5900, 6379, 8000, 8080, 8443, 9000, 11434,
          27017]
HTTP_PROBE = b"HEAD / HTTP/1.0\r\n\r\n"


def parse_ports(spec: str) -> list[int]:
    ports = []
    for chunk in spec.split(","):
        chunk = chunk.strip()
        if not chunk:
            continue
        if "-" in chunk:
            a, b = chunk.split("-", 1)
            ports.extend(range(int(a), int(b) + 1))
        else:
            ports.append(int(chunk))
    return sorted(set(ports))


def resolve(target: str) -> str:
    try:
        return socket.gethostbyname(target)
    except socket.gaierror:
        sys.exit(f"[-] cannot resolve {target}")


def in_scope(ip: str) -> bool:
    addr = ipaddress.ip_address(ip)
    return addr.is_loopback or addr.is_private


def grab_banner(ip: str, port: int, timeout: float) -> str:
    """Connect, ask like an HTTP client, return the first line (or '')."""
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.settimeout(timeout)
            s.connect((ip, port))
            s.sendall(HTTP_PROBE)              # HTTP waits for the client to talk first
            data = s.recv(1024)
    except OSError:
        return ""
    lines = data.decode("utf-8", errors="ignore").strip().splitlines()
    return lines[0] if lines else ""


def probe(ip: str, port: int, timeout: float) -> tuple[int, bool]:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.settimeout(timeout)
        return port, (s.connect_ex((ip, port)) == 0)


def main() -> int:
    ap = argparse.ArgumentParser(description="threaded TCP port scanner")
    ap.add_argument("target", help="IP or hostname")
    ap.add_argument("-p", "--ports", default=",".join(map(str, COMMON)),
                    help="port spec: 80,443 or 1-1024 (default: common ports)")
    ap.add_argument("-t", "--timeout", type=float, default=1.0)
    ap.add_argument("-w", "--workers", type=int, default=100)
    ap.add_argument("--allow-remote", action="store_true",
                    help="permit scanning a public IP (written scope only)")
    args = ap.parse_args()

    ip = resolve(args.target)
    if not in_scope(ip) and not args.allow_remote:
        sys.exit(f"[-] {ip} is not loopback/private. Pass --allow-remote only "
                 f"when you have scope.")

    ports = parse_ports(args.ports)
    start = time.perf_counter()
    open_ports: list[int] = []

    with ThreadPoolExecutor(max_workers=args.workers) as ex:
        futures = {ex.submit(probe, ip, p, args.timeout): p for p in ports}
        for fut in as_completed(futures):
            port, is_open = fut.result()
            if is_open:
                open_ports.append(port)
                print(f"[+] {port:5d}/tcp open")
                banner = grab_banner(ip, port, args.timeout)
                if banner:
                    print(f"    {ip}:{port} -> {banner}")

    elapsed = time.perf_counter() - start
    print(f"\n[*] {len(open_ports)} open of {len(ports)} ports on {ip} "
          f"in {elapsed:.2f}s")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
''',
        "checks": [
            {"id": "compile", "label": "Script is valid Python (no syntax errors)",
             "kind": "compile"},
            {"id": "open", "label": "Finds lab port {PORT} open on localhost",
             "kind": "run", "args": ["127.0.0.1", "-p", "{PORT}", "-t", "0.5"],
             "rc_zero": True, "expect_all": ["{PORT}.*open"]},
            {"id": "scope", "label": "Refuses a public IP without --allow-remote",
             "kind": "run", "args": ["1.1.1.1", "-p", "80"],
             "rc_nonzero": True,
             "expect_all": ["(?i)scope|allow-remote|loopback|private|refus|denied"]},
            {"id": "banner", "label": "Prints an HTTP banner for {PORT} (probe + recv)",
             "kind": "run", "args": ["127.0.0.1", "-p", "{PORT}", "-t", "0.5"],
             "rc_zero": True, "expect_all": ["{PORT}.*HTTP/1"]},
        ],
    },
    # ------------------------------------------------------------------ 02
    {
        "id": "day02",
        "n": 2,
        "title": "Banner Grabber",
        "tag": "sockets / probe / decode",
        "file": "day02/banner.py",
        "art": {"file": "day02.png",
                "alt": "A probe connector firing a dotted line at a server tower that answers with a ribbon of signal lines",
                "caption": "PLATE 02 - ask first, then listen"},
        "brief": (
            "A banner grabber opens a connection, makes the service talk, and prints its "
            "first line. That line gives you software and version - which is where every "
            "CVE search starts."
        ),
        "concepts": [
            {
                "term": "Who speaks first",
                "eli5": "SSH, FTP, SMTP and MySQL say hello the instant you connect. HTTP "
                        "waits for you to ask a question. If you just recv() an HTTP port you "
                        "sit in silence until the timeout.",
                "tech": "recv() returns as soon as bytes arrive, raises TimeoutError if none do, "
                        "and returns b'' if the server closed the connection.",
            },
            {
                "term": "The HTTP probe",
                "eli5": "b'HEAD / HTTP/1.0\\r\\n\\r\\n' means: method HEAD, path /, HTTP 1.0 - "
                        "and the empty line says 'I am done, answer me'.",
                "tech": "Request line, CRLF, no headers, CRLF CRLF terminator. Use sendall(): "
                        "send() may only push part of the buffer.",
            },
            {
                "term": "Bytes vs text",
                "eli5": "Sockets carry bytes, never text. recv() hands you bytes; "
                        ".decode('utf-8', errors='ignore') turns them into a printable string.",
                "tech": "errors='ignore' drops invalid UTF-8 instead of raising "
                        "UnicodeDecodeError when the service sends binary data.",
            },
            {
                "term": "create_connection",
                "eli5": "socket.create_connection((host, port), timeout=t) does socket + "
                        "settimeout + connect in one call.",
                "tech": "It resolves the address with getaddrinfo (IPv4 or IPv6) and raises "
                        "OSError / TimeoutError on failure.",
            },
            {
                "term": "First line only",
                "eli5": "Banners can be half a page of HTML or garbage. Take the first line, "
                        "and say clearly when a port gave you nothing.",
                "tech": "data.decode('utf-8', errors='ignore').splitlines() -> first element, "
                        "or None when the list is empty.",
            },
        ],
        "task": [
            "Usage: python3 banner.py <host> <ports> [-t seconds] - ports may be a comma "
            "list like {PORT},{PORT2}.",
            "For each port print one line: host:port followed by the first line of the banner.",
            "Send b\"HEAD / HTTP/1.0\\r\\n\\r\\n\" before reading so HTTP services answer.",
            "Never crash on a closed, silent or binary port - print what happened and carry on.",
            "Respect -t: a silent port must not hold the script longer than the timeout.",
        ],
        "hints": [
            "One socket per port: socket.create_connection((host, port), timeout=timeout), "
            "then s.settimeout(timeout) before recv().",
            "s.sendall(b\"HEAD / HTTP/1.0\\r\\n\\r\\n\") right before s.recv(1024). Catch OSError "
            "and print '(no banner)'.",
            "First line only: lines = data.decode('utf-8', errors='ignore').splitlines(); "
            "banner = lines[0] if lines else None.",
        ],
        "default_args": "127.0.0.1 {PORT},{PORT2} -t 1",
        "starter": "#!/usr/bin/env python3\n"
                   "\"\"\"Day 02 - banner grabber.\n\n"
                   "Usage: python3 banner.py <host> <ports> [-t seconds]\n"
                   "  e.g. python3 banner.py 127.0.0.1 {PORT},{PORT2} -t 1\n"
                   "\"\"\"\nimport sys\n\n"
                   "# TODO: parse host, comma-separated ports, -t timeout\n"
                   "# TODO: per port: connect, send b\"HEAD / HTTP/1.0\\r\\n\\r\\n\", recv(1024)\n"
                   "# TODO: decode(errors=\"ignore\"), print first line, never crash\n\n"
                   "if __name__ == \"__main__\":\n    sys.exit(\"not written yet\")\n",
        "reference": r'''#!/usr/bin/env python3
"""Day 02 - banner grabber.

Usage:
    python3 banner.py 127.0.0.1 {PORT}
    python3 banner.py 127.0.0.1 {PORT},{PORT2} -t 1
"""
import argparse
import socket
import sys

PROBE = b"HEAD / HTTP/1.0\r\n\r\n"


def grab(host: str, port: int, timeout: float) -> str | None:
    try:
        with socket.create_connection((host, port), timeout=timeout) as s:
            s.settimeout(timeout)
            s.sendall(PROBE)
            data = s.recv(1024)
    except OSError:
        return None
    lines = data.decode("utf-8", errors="ignore").strip().splitlines()
    return lines[0] if lines else None


def parse_ports(spec: str) -> list[int]:
    return [int(p) for p in spec.split(",") if p.strip()]


def main() -> int:
    ap = argparse.ArgumentParser(description="banner grabber")
    ap.add_argument("host")
    ap.add_argument("ports", help="comma list, e.g. 8199,8080")
    ap.add_argument("-t", "--timeout", type=float, default=2.0)
    args = ap.parse_args()

    for port in parse_ports(args.ports):
        banner = grab(args.host, port, args.timeout)
        if banner:
            print(f"{args.host}:{port}  {banner}")
        else:
            print(f"{args.host}:{port}  (no banner)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
''',
        "checks": [
            {"id": "compile", "label": "Script is valid Python (no syntax errors)",
             "kind": "compile"},
            {"id": "http", "label": "Gets an HTTP banner from lab port {PORT}",
             "kind": "run", "args": ["127.0.0.1", "{PORT}", "-t", "0.5"],
             "rc_zero": True, "expect_all": ["{PORT}.*HTTP/1"]},
            {"id": "multi", "label": "Handles a comma-separated port list ({PORT},{PORT2})",
             "kind": "run", "args": ["127.0.0.1", "{PORT},{PORT2}", "-t", "0.5"],
             "rc_zero": True, "expect_all": ["{PORT}.*HTTP/1", "{PORT2}.*HTTP/1"]},
            {"id": "silent", "label": "Respects -t on a silent port (returns in under 3s)",
             "kind": "run", "args": ["127.0.0.1", "{SILENT}", "-t", "0.5"],
             "rc_zero": True, "max_seconds": 3.0},
        ],
    },
    # ------------------------------------------------------------------ 03
    {
        "id": "day03",
        "n": 3,
        "title": "HTTP Header Auditor",
        "tag": "requests / headers / reporting",
        "file": "day03/headers.py",
        "art": {"file": "day03.png",
                "alt": "Exploded diagram of stacked header bars above an open envelope, two bars bright and three slots empty",
                "caption": "PLATE 03 - what the response is made of"},
        "brief": (
            "Every HTTP response carries headers, and a missing security header is a "
            "finding. This script reads one URL's response headers and tells you which "
            "protections exist and which are absent."
        ),
        "concepts": [
            {
                "term": "Request / response",
                "eli5": "Your script sends a request; the server sends back a status code, "
                        "some headers and a body. requests.get(url) does the talking and hands "
                        "you all three.",
                "tech": "r.status_code, r.headers (case-insensitive dict), r.text. Redirects "
                        "are followed by default.",
            },
            {
                "term": "Status codes",
                "eli5": "200 = ok, 301 = moved, 403 = forbidden, 404 = not found, 500 = "
                        "server bug. The code is the first thing you read.",
                "tech": "r.status_code is an int; r.reason is the text ('OK').",
            },
            {
                "term": "The security headers",
                "eli5": "CSP blocks injected scripts (XSS). X-Frame-Options blocks "
                        "clickjacking. X-Content-Type-Options stops MIME sniffing. "
                        "Referrer-Policy limits URL leaks. Strict-Transport-Security forces "
                        "HTTPS. Permissions-Policy switches off browser features.",
                "tech": "Six headers, six browser protections. Missing any one is a reportable "
                        "weakness; the value matters too (a weak CSP is barely a CSP).",
            },
            {
                "term": "Why 'missing' is the job",
                "eli5": "Anyone can print a header that exists. The finding is the one that "
                        "is absent - so say absent and say what it would have stopped.",
                "tech": "Pair each absence with its purpose so the output reads like a finding, "
                        "not a checklist.",
            },
            {
                "term": "Header case",
                "eli5": "Header names are case-insensitive: Content-Security-Policy and "
                        "content-security-policy are the same header.",
                "tech": "requests' CaseInsensitiveDict handles lookups; if you copy to a plain "
                        "dict, lowercase the keys first.",
            },
        ],
        "task": [
            "Usage: python3 headers.py <url>",
            "Print the URL and the numeric status code.",
            "Check these six: Content-Security-Policy, X-Frame-Options, "
            "X-Content-Type-Options, Referrer-Policy, Strict-Transport-Security, "
            "Permissions-Policy.",
            "For each: print PRESENT with its value, or MISSING with the reason it matters.",
            "Handle a connection error with a clear message, not a traceback.",
        ],
        "hints": [
            "r = requests.get(url, timeout=5); then r.status_code and "
            "r.headers.get('Content-Security-Policy').",
            "Keep a list of (header, why-it-matters) pairs and loop over it.",
            "Wrap the request in try/except requests.RequestException as e: print the error "
            "and exit 1.",
        ],
        "default_args": "{LAB}",
        "starter": "#!/usr/bin/env python3\n"
                   "\"\"\"Day 03 - HTTP security-header auditor.\n\n"
                   "Usage: python3 headers.py <url>\n"
                   "\"\"\"\nimport sys\n\n"
                   "# TODO: requests.get(url, timeout=5)\n"
                   "# TODO: SECURITY_HEADERS = [(name, why it matters), ...] (six of them)\n"
                   "# TODO: print [+] present / [-] MISSING for each\n\n"
                   "if __name__ == \"__main__\":\n    sys.exit(\"not written yet\")\n",
        "reference": r'''#!/usr/bin/env python3
"""Day 03 - HTTP security-header auditor.

Usage:
    python3 headers.py http://127.0.0.1:8199/lab/
"""
import sys

import requests

SECURITY_HEADERS = [
    ("Content-Security-Policy", "blocks injected scripts (XSS)"),
    ("X-Frame-Options", "stops clickjacking inside an iframe"),
    ("X-Content-Type-Options", "stops MIME sniffing"),
    ("Referrer-Policy", "limits URL leakage to other sites"),
    ("Strict-Transport-Security", "forces HTTPS on later visits"),
    ("Permissions-Policy", "switches off browser features"),
]


def audit(url: str) -> int:
    try:
        r = requests.get(url, timeout=5)
    except requests.RequestException as e:
        print(f"[-] request failed: {e}")
        return 1

    hdrs = {k.lower(): v for k, v in r.headers.items()}
    print(f"[*] {url} -> HTTP {r.status_code}")
    print(f"[*] Server: {hdrs.get('server', 'not disclosed')}")
    for name, why in SECURITY_HEADERS:
        value = hdrs.get(name.lower())
        if value:
            print(f"[+] {name} present: {value}")
        else:
            print(f"[-] {name} MISSING - {why}")
    return 0


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("usage: headers.py <url>")
    raise SystemExit(audit(sys.argv[1]))
''',
        "checks": [
            {"id": "compile", "label": "Script is valid Python (no syntax errors)",
             "kind": "compile"},
            {"id": "status", "label": "Reports the status code (200) of the lab page",
             "kind": "run", "args": ["{LAB}"], "rc_zero": True, "expect_all": ["200"]},
            {"id": "named", "label": "Checks the security headers (names CSP and X-Frame-Options)",
             "kind": "run", "args": ["{LAB}"], "rc_zero": True,
             "expect_all": ["Content-Security-Policy", "X-Frame-Options"]},
            {"id": "missing", "label": "Flags missing headers (says missing / absent / not set)",
             "kind": "run", "args": ["{LAB}"], "rc_zero": True,
             "expect_all": ["(?i)missing|absent|not set|not present"]},
        ],
    },
    # ------------------------------------------------------------------ 04
    {
        "id": "day04",
        "n": 4,
        "title": "Directory Brute Forcer",
        "tag": "requests / wordlists / threads",
        "file": "day04/dirbrute.py",
        "art": {"file": "day04.png",
                "alt": "A wall of identical doors with one door ajar, glowing green and spilling light on the floor",
                "caption": "PLATE 04 - everything that is not a 404"},
        "brief": (
            "Hidden paths are the oldest web bug: /admin, /backup, /.git. A directory brute "
            "forcer tries a wordlist of paths against a base URL and reports anything that "
            "is not a 404."
        ),
        "concepts": [
            {
                "term": "Why guessing works",
                "eli5": "Developers name things predictably. A wordlist is just guesses; each "
                        "guess is one HTTP request. A 200 or 403 means something is there.",
                "tech": "Each word is one GET. 200 = exists, 403 = exists but forbidden (still a "
                        "finding), 301/302 = exists via redirect, 404 = nothing.",
            },
            {
                "term": "Do not follow redirects",
                "eli5": "A 301 is a hit by itself. If you let requests follow it you may land "
                        "on a 404 and miss the finding.",
                "tech": "requests.get(url, allow_redirects=False) so r.status_code is the "
                        "302/301 itself.",
            },
            {
                "term": "Building the URL",
                "eli5": "base.rstrip('/') + '/' + word. Without rstrip you get double slashes "
                        "and odd 404s.",
                "tech": "urljoin(base + '/', word) also works; keep one style.",
            },
            {
                "term": "Concurrency",
                "eli5": "Every request is a wait. Twenty threads at once turns a 4700-word "
                        "list from hours into minutes.",
                "tech": "ThreadPoolExecutor(max_workers=20) + ex.map(lambda w: check(base, w), words).",
            },
            {
                "term": "Wordlists",
                "eli5": "In real work you swap in a big list like seclists "
                        "Discovery/Web-Content/common.txt. Today you use the small one in "
                        "day04/wordlist.txt.",
                "tech": "Ship-day list: admin, robots.txt, .git, backup, login, api. The lab "
                        "answers 200 for admin + robots.txt, 403 for .git, 404 for the rest.",
            },
        ],
        "task": [
            "Usage: python3 dirbrute.py <base_url> <wordlist>",
            "Read the wordlist: one word per line, skip blanks and # comments.",
            "GET base_url + '/' + word with allow_redirects=False and a timeout.",
            "Print every hit that is not 404: [status] url.",
            "Use a thread pool so 20+ requests are in flight at once.",
        ],
        "hints": [
            "url = base.rstrip('/') + '/' + word; "
            "r = requests.get(url, timeout=3, allow_redirects=False).",
            "INTERESTING = {200, 204, 301, 302, 307, 401, 403} - print only those codes.",
            "with ThreadPoolExecutor(max_workers=20) as ex: results = ex.map(lambda w: "
            "check(base, w), words); then loop and print the hits.",
        ],
        "default_args": "{LAB} wordlist.txt",
        "starter": "#!/usr/bin/env python3\n"
                   "\"\"\"Day 04 - directory brute forcer.\n\n"
                   "Usage: python3 dirbrute.py <base_url> <wordlist>\n"
                   "\"\"\"\nimport sys\n\n"
                   "# TODO: read the wordlist (skip blanks and # comments)\n"
                   "# TODO: GET base/word with allow_redirects=False, timeout set\n"
                   "# TODO: print [status] url for every hit that is not 404\n\n"
                   "if __name__ == \"__main__\":\n    sys.exit(\"not written yet\")\n",
        "reference": r'''#!/usr/bin/env python3
"""Day 04 - directory brute forcer.

Usage:
    python3 dirbrute.py <base_url> <wordlist>

The wordlist is one path per line (blank lines and # comments ignored).
"""
import argparse
from concurrent.futures import ThreadPoolExecutor

import requests

INTERESTING = {200, 204, 301, 302, 307, 401, 403}


def check(base: str, word: str, timeout: float):
    url = base.rstrip("/") + "/" + word
    try:
        r = requests.get(url, timeout=timeout, allow_redirects=False)
    except requests.RequestException:
        return None
    if r.status_code in INTERESTING:
        return url, r.status_code
    return None


def main() -> int:
    ap = argparse.ArgumentParser(description="directory brute forcer")
    ap.add_argument("base_url")
    ap.add_argument("wordlist")
    ap.add_argument("-t", "--timeout", type=float, default=3.0)
    ap.add_argument("-w", "--workers", type=int, default=20)
    args = ap.parse_args()

    with open(args.wordlist, encoding="utf-8") as fh:
        words = [ln.strip() for ln in fh
                 if ln.strip() and not ln.strip().startswith("#")]

    hits = 0
    with ThreadPoolExecutor(max_workers=args.workers) as ex:
        for res in ex.map(lambda w: check(args.base_url, w, args.timeout), words):
            if res:
                url, status = res
                hits += 1
                print(f"[{status}] {url}")
    print(f"[*] {hits} hit(s) out of {len(words)} paths")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
''',
        "checks": [
            {"id": "compile", "label": "Script is valid Python (no syntax errors)",
             "kind": "compile"},
            {"id": "admin", "label": "Finds /lab/admin (200)",
             "kind": "run", "args": ["{LAB}", "wordlist.txt"],
             "rc_zero": True, "expect_all": ["admin", "200"]},
            {"id": "git", "label": "Finds /lab/.git (403 - still a finding)",
             "kind": "run", "args": ["{LAB}", "wordlist.txt"],
             "rc_zero": True, "expect_all": ["\\.git", "403"]},
            {"id": "no404", "label": "Does not report the 404 path (backup)",
             "kind": "run", "args": ["{LAB}", "wordlist.txt"],
             "rc_zero": True, "expect_none": ["backup"]},
        ],
    },
    # ------------------------------------------------------------------ 05
    {
        "id": "day05",
        "n": 5,
        "title": "Login Form Tester",
        "tag": "requests.Session / forms / ethics",
        "file": "day05/formbrute.py",
        "art": {"file": "day05.png",
                "alt": "A vintage padlock with a combination dial and a small bunch of keys on a black background",
                "caption": "PLATE 05 - the lock that has no alarm"},
        "brief": (
            "A login form is an invitation: guess a password, the server says yes or no. "
            "Your script reads two wordlists, posts username/password through one session, "
            "and stops at the first success. Only ever point this at the trainer lab or a "
            "target you own."
        ),
        "concepts": [
            {
                "term": "How a form login works",
                "eli5": "A form has named fields (here username and password). The browser "
                        "POSTs them to the server. The server answers 'welcome' or 'wrong'.",
                "tech": "requests.post(url, data={'username': u, 'password': p}) - data is "
                        "form-encoded by default (content-type application/x-www-form-urlencoded).",
            },
            {
                "term": "Session",
                "eli5": "One requests.Session keeps cookies between requests, like one browser "
                        "tab. The server sees repeated guesses as one visitor.",
                "tech": "Requests from the same session share the cookie jar - exactly what a "
                        "lockout or rate-limit would key on in real life.",
            },
            {
                "term": "Success detection",
                "eli5": "Pick your signal once and be sure: the word Welcome in the page, a "
                        "redirect to /dashboard, or the final URL changing.",
                "tech": "r.text, r.url, r.history, r.status_code. Only print a pair when the "
                        "signal matches - never print every attempt as a win.",
            },
            {
                "term": "Stop at the first hit",
                "eli5": "Once a pair works the job is done: print FOUND user:password and stop.",
                "tech": "return 0 from main on success, 1 when the loops finish empty.",
            },
            {
                "term": "Ethics and scope",
                "eli5": "This is a lock with no alarm in your lab. Against a system that is "
                        "not yours it is a crime. Only the trainer lab or a box you own.",
                "tech": "Real targets have lockouts, CAPTCHAs and WAFs. Authorization is the "
                        "gate you check before running - not a formality.",
            },
        ],
        "task": [
            "Usage: python3 formbrute.py <url> <users.txt> <passwords.txt>",
            "Read both files: one entry per line, skip blanks.",
            "POST {username, password} through one requests.Session.",
            "Treat the word Welcome (or a URL containing dashboard) as success.",
            "Print FOUND user:password and exit 0 on the first hit; stay quiet on wrong guesses.",
        ],
        "hints": [
            "For each user open a fresh requests.Session(), and loop the passwords inside it.",
            "r = s.post(url, data={'username': user, 'password': pwd}, timeout=5); check "
            "'Welcome' in r.text or 'dashboard' in r.url.",
            "On a hit: print(f'[+] FOUND {user}:{pwd}') and return 0. If both loops end, "
            "print '[-] no working credentials' and return 1.",
        ],
        "default_args": "{LAB}login users.txt passwords.txt",
        "starter": "#!/usr/bin/env python3\n"
                   "\"\"\"Day 05 - login form credential tester.\n\n"
                   "Usage: python3 formbrute.py <url> <users.txt> <passwords.txt>\n"
                   "\"\"\"\nimport sys\n\n"
                   "# TODO: read users and passwords files\n"
                   "# TODO: one requests.Session; POST {username, password}\n"
                   "# TODO: success = 'Welcome' in r.text or 'dashboard' in r.url\n"
                   "# TODO: print FOUND user:password on the first hit\n\n"
                   "if __name__ == \"__main__\":\n    sys.exit(\"not written yet\")\n",
        "reference": r'''#!/usr/bin/env python3
"""Day 05 - login form credential tester (trainer lab / your own targets only).

Usage:
    python3 formbrute.py <url> <users.txt> <passwords.txt>
"""
import sys

import requests


def succeeded(r: requests.Response) -> bool:
    return "Welcome" in r.text or "dashboard" in r.url


def main() -> int:
    if len(sys.argv) != 4:
        sys.exit("usage: formbrute.py <url> <users.txt> <passwords.txt>")
    url, users_file, passes_file = sys.argv[1:4]

    with open(users_file, encoding="utf-8") as fh:
        users = [ln.strip() for ln in fh if ln.strip()]
    with open(passes_file, encoding="utf-8") as fh:
        passwords = [ln.strip() for ln in fh if ln.strip()]

    for user in users:
        with requests.Session() as s:
            for pwd in passwords:
                try:
                    r = s.post(url, data={"username": user, "password": pwd}, timeout=5)
                except requests.RequestException as e:
                    print(f"[-] request failed: {e}")
                    return 1
                if succeeded(r):
                    print(f"[+] FOUND {user}:{pwd}")
                    return 0
    print("[-] no working credentials")
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
''',
        "checks": [
            {"id": "compile", "label": "Script is valid Python (no syntax errors)",
             "kind": "compile"},
            {"id": "found", "label": "Finds the working admin:letmein pair",
             "kind": "run", "args": ["{LAB}login", "users.txt", "passwords.txt"],
             "rc_zero": True, "expect_all": ["admin.*letmein|letmein.*admin"]},
        ],
    },
]

# Python-from-zero lessons (py00a-py12), Pentest Bridge (net01-net04),
# OffSec Drills (day01-day10), and AI Security (ai01-ai04)
from modules_python import MODULES_PY  # noqa: E402
from modules_web import MODULES_WEB  # noqa: E402
from modules_extra import (  # noqa: E402
    MODULES_PY_EXTRA,
    MODULES_BRIDGE_EXTRA,
    MODULES_DRILLS_EXTRA,
    MODULES_AI,
)

# Split base MODULES_PY so net01 (bridge) sits cleanly after py12
_PY_ONLY = [m for m in MODULES_PY if m.get("track") != "bridge"]
_BRIDGE_BASE = [m for m in MODULES_PY if m.get("track") == "bridge"]

MODULES = (
    _PY_ONLY
    + MODULES_PY_EXTRA
    + _BRIDGE_BASE
    + MODULES_BRIDGE_EXTRA
    + MODULES
    + MODULES_WEB
    + MODULES_DRILLS_EXTRA
    + MODULES_AI
)

MODULE_BY_ID = {m["id"]: m for m in MODULES}