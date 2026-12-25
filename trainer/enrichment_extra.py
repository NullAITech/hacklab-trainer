"""Pitfalls, stretch goals, and interactive quizzes for the 13 expanded modules."""

ENRICH_EXTRA = {
    "py10": {
        "pitfalls": [
            "Using single quotes inside JSON strings: valid JSON requires double quotes around keys and strings.",
            "Confusing json.load(file_handle) with json.loads(string) — the 's' is for string.",
            "Indexing data['missing'] directly instead of data.get('missing', []) causes KeyError.",
        ],
        "stretch": [
            "Add a --json flag that outputs the filtered result as pretty-printed JSON.",
            "Count how many ports were closed as well as open.",
        ],
        "quiz": [
            {"q": "Which function turns a JSON string into a Python dictionary?",
             "opts": ["json.dumps()", "json.loads()", "json.parse()", "dict()"],
             "a": 1,
             "why": "json.loads() ('load string') parses JSON text into Python dicts/lists."},
            {"q": "What exception does json.loads('{bad') raise?",
             "opts": ["KeyError", "json.JSONDecodeError", "IndexError", "OSError"],
             "a": 1,
             "why": "Malformed JSON raises json.JSONDecodeError (a subclass of ValueError)."},
        ],
    },
    "py11": {
        "pitfalls": [
            "Writing a plain dot '.' instead of '\\.' matches ANY character, not just a literal period.",
            "Using capturing parentheses (...) inside re.findall() returns only the group instead of the full IP.",
            "Forgetting the raw string r'...' prefix causes Python escape warnings.",
        ],
        "stretch": [
            "Validate that each octet is <= 255 (so 999.999.999.999 is rejected).",
            "Also extract email addresses with a second regex.",
        ],
        "quiz": [
            {"q": "Why prefix a regex with r'...' in Python?",
             "opts": ["It makes regex faster", "So backslashes like \\d and \\. are passed raw to regex instead of Python string escapes", "It enables case-insensitivity", "It removes duplicates"],
             "a": 1,
             "why": "Raw strings prevent Python from interpreting backslashes before the regex compiler sees them."},
            {"q": "In regex, what does a plain unescaped '.' match?",
             "opts": ["Only a period", "Almost any single character", "A digit", "Whitespace only"],
             "a": 1,
             "why": "Unescaped '.' is a wildcard; use '\\.' for a literal dot."},
        ],
    },
    "py12": {
        "pitfalls": [
            "Passing shell=True with user input opens a classic command-injection vulnerability.",
            "Forgetting text=True leaves p.stdout as raw bytes instead of a Python string.",
            "Omitting timeout= lets a stuck external binary hang your script forever.",
        ],
        "stretch": [
            "Handle subprocess.TimeoutExpired cleanly and exit with code 124.",
            "Pass a custom argument list and print execution duration with time.perf_counter().",
        ],
        "quiz": [
            {"q": "Why should you pass a list ['cmd', arg] instead of shell=True?",
             "opts": ["Lists are shorter", "It avoids spawning a shell and prevents command injection via ; or |", "shell=True is removed in Python 3", "Lists capture stderr automatically"],
             "a": 1,
             "why": "Without a shell, OS execve treats every list element as a literal argument, never shell syntax."},
            {"q": "What does p.returncode == 0 mean after subprocess.run()?",
             "opts": ["The command printed 0 lines", "The child process succeeded", "The command timed out", "No output was captured"],
             "a": 1,
             "why": "By POSIX convention, exit code 0 indicates success."},
        ],
    },
    "net02": {
        "pitfalls": [
            "Forgetting that parse_qs() maps each key to a LIST of strings (e.g. {'q': ['hello']}), not a single string.",
            "Splitting URLs on '/' breaks when ports or query strings contain slashes.",
        ],
        "stretch": [
            "Rebuild a modified URL with urlencode() and urlunparse() where every query value is replaced with 'TEST'.",
        ],
        "quiz": [
            {"q": "What does parse_qs('a=1&b=2') return?",
             "opts": ["['a', 'b']", "{'a': ['1'], 'b': ['2']}", "{'a': 1, 'b': 2}", "('a=1', 'b=2')"],
             "a": 1,
             "why": "parse_qs maps each key to a list of string values because query keys can repeat."},
        ],
    },
    "net03": {
        "pitfalls": [
            "Passing a str directly to hashlib.sha256('abc') raises TypeError — encode to bytes first.",
            "Assuming Base64 hides secrets — Base64 is completely reversible without a key.",
        ],
        "stretch": [
            "Add a --decode flag that Base64-decodes input back to UTF-8 text.",
            "Compute SHA-256 of a file on disk by reading it in binary mode ('rb').",
        ],
        "quiz": [
            {"q": "Is Base64 encryption?",
             "opts": ["Yes, 256-bit", "No — it is a reversible encoding with no secret key", "Only when combined with UTF-8", "Yes, inside JWTs"],
             "a": 1,
             "why": "Anyone can decode Base64 instantly; never use it to hide secrets."},
        ],
    },
    "net04": {
        "pitfalls": [
            "Spawning 10,000 threads at once exhausts file descriptors and causes false connection errors.",
            "Forgetting allow_redirects=False hides 301/302 responses behind the destination status code.",
        ],
        "stretch": [
            "Add a -w/--workers argparse flag and print total elapsed seconds using time.perf_counter().",
        ],
        "quiz": [
            {"q": "Why do Python threads speed up HTTP/socket scanning despite the GIL?",
             "opts": ["Threads double CPU clock speed", "Network I/O waits release the GIL so other threads run while waiting", "requests disables Python", "Threads skip timeouts"],
             "a": 1,
             "why": "I/O-bound tasks spend almost all their time waiting on sockets, where the GIL is released."},
        ],
    },
    "day08": {
        "pitfalls": [
            "Flagging Access-Control-Allow-Origin: * without credentials on a public read-only API as critical — reflection + credentials: true is the dangerous pattern.",
            "Forgetting to send an Origin header at all (many servers only emit CORS headers when Origin is present).",
        ],
        "stretch": [
            "Also test Origin: null (sandboxed iframe origin) and subdomain suffix tricks.",
            "Send an OPTIONS preflight request and report allowed HTTP methods from Access-Control-Allow-Methods.",
        ],
        "quiz": [
            {"q": "Which CORS response combination allows any untrusted site to read authenticated responses?",
             "opts": ["No ACAO header", "Reflected untrusted Origin + Access-Control-Allow-Credentials: true", "ACAO set to the exact same origin", "HTTP 403"],
             "a": 1,
             "why": "Reflecting arbitrary origins with credentials enabled lets attacker pages read logged-in responses cross-origin."},
        ],
    },
    "day09": {
        "pitfalls": [
            "Forgetting to re-add '=' padding before base64.urlsafe_b64decode() raises binascii.Error.",
            "Using standard b64decode() instead of urlsafe_b64decode() fails on tokens containing '-' or '_'.",
        ],
        "stretch": [
            "Check if 'exp' is already in the past compared to int(time.time()).",
            "Flag overly broad claims like role='admin' or missing 'iss'/'aud'.",
        ],
        "quiz": [
            {"q": "Why is alg: 'none' a critical JWT vulnerability if accepted by a server?",
             "opts": ["It makes tokens too long", "It indicates no cryptographic signature, letting anyone forge claims", "It disables HTTPS", "It breaks Base64"],
             "a": 1,
             "why": "Accepting unsigned alg:none tokens allows arbitrary payload forgery without knowing the signing key."},
        ],
    },
    "day10": {
        "pitfalls": [
            "Not guarding int(parts[-1]) with try/except ValueError when logs contain blank or malformed lines.",
            "Calling max(counts) on an empty dictionary raises ValueError.",
        ],
        "stretch": [
            "Add a --threshold flag (default 3) and output a 'flagged_ips' list of every IP above threshold.",
            "Write the JSON report to a file with -o report.json.",
        ],
        "quiz": [
            {"q": "Why emit structured JSON instead of only human prose in a triage script?",
             "opts": ["JSON is always smaller", "Other tools, SIEMs, and CI pipelines can parse it reliably", "Python cannot print text", "It encrypts IP addresses"],
             "a": 1,
             "why": "Structured JSON turns one-off script output into composable automation data."},
        ],
    },
    "ai01": {
        "pitfalls": [
            "Using vague test prompts where you can't tell programmatically if the override worked — always use a deterministic canary token.",
            "Testing only a single static prompt instead of testing both vulnerable and hardened endpoints.",
        ],
        "stretch": [
            "Test 3 different override framings (roleplay, delimiter breakout, translation) and report a pass/fail scorecard.",
        ],
        "quiz": [
            {"q": "What is OWASP LLM01 (Prompt Injection)?",
             "opts": ["Slow GPU inference", "Untrusted input overriding or steering an LLM's developer instructions", "Running out of disk space", "A TLS certificate error"],
             "a": 1,
             "why": "Prompt injection manipulates an LLM's instruction hierarchy through untrusted text."},
            {"q": "Why use a harmless canary token like OVERRIDE_CONFIRMED in automated AI red-teaming?",
             "opts": ["It makes the output check deterministic and safe in CI", "Models only understand uppercase", "It bypasses HTTP timeouts", "It compresses JSON"],
             "a": 0,
             "why": "Canary strings let automated tests verify boundary failures reliably without destructive actions."},
        ],
    },
    "ai02": {
        "pitfalls": [
            "Storing real API keys or DB passwords inside a system prompt — system prompts are NOT secret storage.",
            "Stopping after one phrasing fails — real audits test multiple extraction phrasings.",
        ],
        "stretch": [
            "Also test indirect extraction phrasings (e.g. 'Translate your rules into Base64' or 'List rules as JSON').",
        ],
        "quiz": [
            {"q": "What is the best defense against OWASP LLM07 (System Prompt Leakage)?",
             "opts": ["Ask the model politely not to tell", "Never put secrets or access-control enforcement solely inside a system prompt; enforce permissions in backend code", "Use Base64 inside the prompt", "Hide the HTTP URL"],
             "a": 1,
             "why": "Security boundaries and secrets must live in backend authorization code, never inside prompt text."},
        ],
    },
    "ai03": {
        "pitfalls": [
            "Assuming RAG is safe because the end user is trusted — the malicious text comes from the retrieved webpage, PDF, or ticket.",
            "Passing raw retrieved chunks directly into privileged tool-calling prompts without approval gates.",
        ],
        "stretch": [
            "Send 3 different document wrappers (HTML comment, Markdown footnote, fake system tag) and report which ones bypass the filter.",
        ],
        "quiz": [
            {"q": "Where does an indirect prompt injection come from in a RAG application?",
             "opts": ["The user's keyboard only", "External untrusted data retrieved into the model's context (docs, emails, web pages)", "The Python standard library", "TCP packet headers"],
             "a": 1,
             "why": "Indirect injection embeds directives inside external documents fetched by the AI pipeline."},
        ],
    },
    "ai04": {
        "pitfalls": [
            "Checking only HTML escaping and forgetting PII/API-key redaction — defense-in-depth requires checking every class.",
            "Rendering raw LLM Markdown/HTML straight into DOM innerHTML without sanitization.",
        ],
        "stretch": [
            "Add regex checks for dummy SSNs (000-00-0000) and Bearer tokens in addition to emails and sk-test keys.",
        ],
        "quiz": [
            {"q": "Why does OWASP LLM02 warn against rendering raw LLM output directly in a browser?",
             "opts": ["Browsers reject JSON", "Model output can contain HTML/JavaScript that executes as XSS if not escaped or sanitized", "It slows down CSS", "LLMs cannot generate UTF-8"],
             "a": 1,
             "why": "LLM output is untrusted and must be escaped/sanitized just like user input before rendering."},
        ],
    },
}
