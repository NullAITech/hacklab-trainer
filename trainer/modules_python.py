"""Python-from-zero lessons (py01-py09) — the syntax the drills assume, taught explicitly.

Each lesson is a tiny script the learner writes from scratch and the harness runs.
Order maps onto day01's ingredients: argv/print/if -> numbers -> strings -> lists ->
branches -> functions & scope -> dicts -> errors/files -> argparse.
"""

MODULES_PY = [
    # ------------------------------------------------------------------ py00a
    {
        "id": "py00a",
        "n": 1,
        "title": "Variables & print",
        "tag": "variables / strings / ints / f-strings",
        "file": "py00a/vars.py",
        "track": "python",
        "brief": (
            "Start at absolute zero. Store text and numbers in labeled variables, display "
            "them with print(), and combine them cleanly using an f-string."
        ),
        "concepts": [
            {
                "term": "Variables (=)",
                "eli5": "target = '127.0.0.1' puts the text '127.0.0.1' inside a labeled box "
                        "named target. One equals sign stores a value; text needs quotes, "
                        "numbers do not.",
                "tech": "Assignment binds a name in the current namespace to an object (str, int, etc.).",
            },
            {
                "term": "print()",
                "eli5": "Shows output on the screen. Writing a variable by itself prints nothing "
                        "- you must pass it into print(...).",
                "tech": "print(*objects, sep=' ', end='\\n') writes to stdout.",
            },
            {
                "term": "f-string",
                "eli5": "Put an f right before the quote: f'Scanning {target}:{port}'. Python "
                        "replaces {target} and {port} with the values inside those boxes.",
                "tech": "Formatted string literal: expressions inside {} are evaluated at runtime. "
                        "Without the leading f, braces are literal characters.",
            },
        ],
        "task": [
            "Create a string variable: target = \"127.0.0.1\"",
            "Create a number variable: port = 80 (no quotes)",
            "Print three lines: 'target: 127.0.0.1', 'port: 80', and 'Scanning 127.0.0.1:80' using an f-string.",
        ],
        "hints": [
            "Line 1 and 2: target = \"127.0.0.1\" and port = 80 (no quotes around 80).",
            "Print with commas or f-strings: print(\"target:\", target), print(\"port:\", port), and print(f\"Scanning {target}:{port}\").",
        ],
        "default_args": "",
        "starter": "#!/usr/bin/env python3\n"
                   "\"\"\"py00a - Variables & print.\n\n"
                   "Expected output:\n"
                   "    target: 127.0.0.1\n"
                   "    port: 80\n"
                   "    Scanning 127.0.0.1:80\n"
                   "\"\"\"\n\n"
                   "# TODO 1: create target = \"127.0.0.1\" and port = 80\n"
                   "# TODO 2: print(\"target:\", target) and print(\"port:\", port)\n"
                   "# TODO 3: print(f\"Scanning {target}:{port}\")\n",
        "reference": r'''#!/usr/bin/env python3
"""py00a - Variables & print."""

target = "127.0.0.1"
port = 80

print("target:", target)
print("port:", port)
print(f"Scanning {target}:{port}")
''',
        "checks": [
            {"id": "compile", "label": "Script is valid Python (no syntax errors)",
             "kind": "compile"},
            {"id": "target", "label": "Prints target: 127.0.0.1 and port: 80",
             "kind": "run", "args": [], "rc_zero": True,
             "expect_all": ["target: 127\\.0\\.0\\.1", "port: 80"]},
            {"id": "fstring", "label": "Prints Scanning 127.0.0.1:80 (f-string filled in)",
             "kind": "run", "args": [], "rc_zero": True,
             "expect_all": ["Scanning 127\\.0\\.0\\.1:80"],
             "expect_none": ["\\{target\\}", "\\{port\\}"]},
        ],
    },
    # ------------------------------------------------------------------ py00b
    {
        "id": "py00b",
        "n": 2,
        "title": "If / Else & Indentation",
        "tag": "if / else / == / 4-space blocks",
        "file": "py00b/decide.py",
        "track": "python",
        "brief": (
            "Teach your script to make a decision. Read a port number (already wired for you), "
            "use if / else with a colon and 4-space indentation to pick a label, then print it."
        ),
        "concepts": [
            {
                "term": "== vs =",
                "eli5": "One equals (=) stores a value: label = 'web'. Two equals (==) asks a "
                        "question: is port == 80? Always use == inside an if test.",
                "tech": "= is assignment; == is equality comparison returning bool (True/False).",
            },
            {
                "term": "if / else + colon",
                "eli5": "End the if line and else line with a colon (:). Everything indented "
                        "4 spaces under if runs only when True; under else runs only when False.",
                "tech": "Python delimits blocks by indentation (PEP 8: 4 spaces). Mixing tabs "
                        "and spaces raises TabError.",
            },
            {
                "term": "Set then print",
                "eli5": "Set label = 'web' in the if branch, label = 'other' in the else branch, "
                        "then write ONE print(f'port {port}: {label}') back at the left margin.",
                "tech": "Assigning in every mutually exclusive branch guarantees the name is "
                        "bound before the post-branch statement executes.",
            },
        ],
        "task": [
            "python3 decide.py 80   ->  prints: port 80: web",
            "python3 decide.py 443  ->  prints: port 443: web",
            "python3 decide.py 22   ->  prints: port 22: other",
            "Use if / else with 4-space indentation to set label, then print with an f-string.",
        ],
        "hints": [
            "Test web ports with: if port == 80 or port == 443: (or: if port in (80, 443):).",
            "Indent 4 spaces under if: label = \"web\", then else: (flush left), then 4 spaces: label = \"other\".",
            "Back at the left edge (0 spaces): print(f\"port {port}: {label}\").",
        ],
        "default_args": "80",
        "starter": "#!/usr/bin/env python3\n"
                   "\"\"\"py00b - If / Else & Indentation.\n\n"
                   "Usage:\n"
                   "    python3 decide.py 80   ->  port 80: web\n"
                   "    python3 decide.py 22   ->  port 22: other\n"
                   "\"\"\"\nimport sys\n\n"
                   "# Already wired for you - reads the port number you pass in:\n"
                   "port = int(sys.argv[1])\n\n"
                   "# TODO 1: if port == 80 or port == 443: set label = \"web\"\n"
                   "# TODO 2: else: set label = \"other\"\n"
                   "# TODO 3: print(f\"port {port}: {label}\")\n",
        "reference": r'''#!/usr/bin/env python3
"""py00b - If / Else & Indentation."""
import sys

port = int(sys.argv[1])

if port == 80 or port == 443:
    label = "web"
else:
    label = "other"

print(f"port {port}: {label}")
''',
        "checks": [
            {"id": "compile", "label": "Script is valid Python (no syntax errors)",
             "kind": "compile"},
            {"id": "http", "label": "decide.py 80 prints port 80: web",
             "kind": "run", "args": ["80"], "rc_zero": True,
             "expect_all": ["port 80: web"]},
            {"id": "https", "label": "decide.py 443 prints port 443: web",
             "kind": "run", "args": ["443"], "rc_zero": True,
             "expect_all": ["port 443: web"]},
            {"id": "ssh", "label": "decide.py 22 prints port 22: other",
             "kind": "run", "args": ["22"], "rc_zero": True,
             "expect_all": ["port 22: other"]},
        ],
    },
    # ------------------------------------------------------------------ py01
    {
        "id": "py01",
        "n": 3,
        "title": "Hello, argv",
        "tag": "script / print / sys.argv / if / f-string",
        "file": "py01/hello.py",
        "brief": (
            "A Python file is a list of instructions read top to bottom. In this lesson you "
            "print text, read a word the user typed on the command line, make one decision "
            "with if, and format the answer with an f-string."
        ),
        "concepts": [
            {
                "term": "A script runs top to bottom",
                "eli5": "Python opens the file and follows it like a recipe: line 1 first, then "
                        "line 2, and so on. Lines starting with # are notes for humans - Python "
                        "skips them. import sys borrows a toolbox we will use in a moment.",
                "tech": "Statements execute in order. import binds a module name; you then reach "
                        "its things as module.attribute (sys.argv).",
            },
            {
                "term": "print()",
                "eli5": "Shows text on the screen. print('hello') prints hello. Commas glue "
                        "values together with a space: print('count:', 3) prints count: 3.",
                "tech": "print(*objects, sep=' ', end='\\n') writes to stdout. The CHECK harness "
                        "reads stdout, so what you print is what gets tested.",
            },
            {
                "term": "sys.argv",
                "eli5": "The list of words you typed after the program name. "
                        "python3 hello.py zoth  ->  sys.argv is ['hello.py', 'zoth']. The first "
                        "item is the script itself, so the name you typed is argv[1].",
                "tech": "sys.argv[0] is the script path, argv[1:] are the arguments, always "
                        "strings. Asking for argv[1] when nothing was passed raises IndexError.",
            },
            {
                "term": "if / else",
                "eli5": "Ask a yes/no question: if len(sys.argv) > 1: do this - else: do that. "
                        "The indented lines under if belong to it. Four spaces per level.",
                "tech": "Python marks blocks by indentation instead of braces. The colon ends the "
                        "condition line; the block is everything indented under it.",
            },
            {
                "term": "f-string",
                "eli5": "f'Hello, {name}!' fills {name} with the value of the variable name. The "
                        "little f in front is what turns on the filling.",
                "tech": "f-strings evaluate any expression inside braces. Without the f the "
                        "braces are printed literally. An unknown name raises NameError.",
            },
        ],
        "task": [
            "python3 hello.py zoth  ->  prints: Hello, zoth!",
            "python3 hello.py  (no name)  ->  prints: Hello, stranger!",
            "Use import sys, sys.argv, an if/else and an f-string. Do not crash when no name is given.",
        ],
        "hints": [
            "argv[1] only exists when len(sys.argv) > 1. Check that FIRST, then touch argv[1].",
            "if len(sys.argv) > 1: name = sys.argv[1]   else: name = 'stranger'   then "
            "print(f'Hello, {name}!')",
        ],
        "default_args": "zoth",
        "starter": "#!/usr/bin/env python3\n"
                   "\"\"\"py01 - Hello, argv.\n\n"
                   "Usage:\n"
                   "    python3 hello.py zoth   ->  Hello, zoth!\n"
                   "    python3 hello.py        ->  Hello, stranger!\n"
                   "\"\"\"\nimport sys\n\n"
                   "# TODO: if a name was passed (len(sys.argv) > 1), use it\n"
                   "# TODO: otherwise the name is \"stranger\"\n"
                   "# TODO: print Hello, <name>! with an f-string\n",
        "reference": r'''#!/usr/bin/env python3
"""py01 - Hello, argv."""
import sys

if len(sys.argv) > 1:
    name = sys.argv[1]
else:
    name = "stranger"

print(f"Hello, {name}!")
''',
        "checks": [
            {"id": "compile", "label": "Script is valid Python (no syntax errors)",
             "kind": "compile"},
            {"id": "named", "label": "python3 hello.py zoth prints Hello, zoth!",
             "kind": "run", "args": ["zoth"], "rc_zero": True,
             "expect_all": ["Hello, zoth!"]},
            {"id": "noarg", "label": "No argument prints Hello, stranger! instead of crashing",
             "kind": "run", "args": [], "rc_zero": True,
             "expect_all": ["Hello, stranger!"]},
        ],
    },
    # ------------------------------------------------------------------ py02
    {
        "id": "py02",
        "n": 4,
        "title": "Numbers",
        "tag": "int() / arithmetic / sys.argv are strings",
        "file": "py02/numbers.py",
        "brief": (
            "Everything from the command line arrives as text. This lesson: turn text into "
            "real numbers with int(), do arithmetic, and see why '3' + '4' is not 7."
        ),
        "concepts": [
            {
                "term": "Text vs numbers",
                "eli5": "'3' with quotes is text - a letter that looks like a three. You cannot "
                        "multiply it. int('3') makes it a real number 3.",
                "tech": "sys.argv is a list of str. int(s) parses an integer and raises "
                        "ValueError for 'abc'.",
            },
            {
                "term": "Operators",
                "eli5": "+ add, - subtract, * multiply. / gives a decimal (7 / 2 is 3.5). "
                        "// throws the remainder away (7 // 2 is 3). % is the remainder "
                        "(7 % 2 is 1).",
                "tech": "/ always produces a float; // floors. 7 % 3 == 1 means '7 leaves 1 over'.",
            },
            {
                "term": "print with several values",
                "eli5": "print('sum:', 10) prints sum: 10. The comma puts one space between the "
                        "pieces - you do not need to add it yourself.",
                "tech": "print(*objects) uses sep=' ' by default; pass sep='' or sep='' to change it.",
            },
        ],
        "task": [
            "python3 numbers.py 7 3  ->  prints two lines: sum: 10 and product: 21",
            "python3 numbers.py 4 5  ->  prints: sum: 9 and product: 20",
            "Read the two numbers with int(sys.argv[1]) and int(sys.argv[2]).",
        ],
        "hints": [
            "a = int(sys.argv[1]) makes a real number. Do the same for b.",
            "print('sum:', a + b) then print('product:', a * b)",
        ],
        "default_args": "7 3",
        "starter": "#!/usr/bin/env python3\n"
                   "\"\"\"py02 - Numbers.\n\n"
                   "Usage: python3 numbers.py 7 3   ->  sum: 10 / product: 21\n"
                   "\"\"\"\nimport sys\n\n"
                   "# TODO: a = int(sys.argv[1]); b = int(sys.argv[2])\n"
                   "# TODO: print('sum:', a + b)\n"
                   "# TODO: print('product:', a * b)\n",
        "reference": r'''#!/usr/bin/env python3
"""py02 - Numbers."""
import sys

a = int(sys.argv[1])
b = int(sys.argv[2])

print("sum:", a + b)
print("product:", a * b)
''',
        "checks": [
            {"id": "compile", "label": "Script is valid Python (no syntax errors)",
             "kind": "compile"},
            {"id": "seven_three", "label": "numbers.py 7 3 prints sum: 10 and product: 21",
             "kind": "run", "args": ["7", "3"], "rc_zero": True,
             "expect_all": ["sum: 10", "product: 21"]},
            {"id": "four_five", "label": "numbers.py 4 5 prints sum: 9 and product: 20",
             "kind": "run", "args": ["4", "5"], "rc_zero": True,
             "expect_all": ["sum: 9", "product: 20"]},
        ],
    },
    # ------------------------------------------------------------------ py03
    {
        "id": "py03",
        "n": 5,
        "title": "Strings",
        "tag": "split / strip / join / len",
        "file": "py03/splitter.py",
        "brief": (
            "A port list like '80, 443,8000' is one string. This lesson: cut it into pieces at "
            "the commas, clean the spaces off each piece, and count what is left."
        ),
        "concepts": [
            {
                "term": "split",
                "eli5": "'a,b,c'.split(',') gives a list of pieces: ['a', 'b', 'c'].",
                "tech": "str.split(sep) -> list[str]. split() with no argument splits on any "
                        "whitespace and drops extra spaces.",
            },
            {
                "term": "strip",
                "eli5": "' 443 '.strip() removes the spaces at both ends and gives '443'. The "
                        "spaces in the middle stay.",
                "tech": "strip() / lstrip() / rstrip() remove whitespace (or the characters you "
                        "pass) from the ends.",
            },
            {
                "term": "join and len",
                "eli5": "'|'.join(['80', '443']) gives the single string '80|443'. len(['a','b']) "
                        "is 2 (how many items).",
                "tech": "sep.join(iterable) needs every item to be a str. len() works on strings, "
                        "lists, dicts - anything with a length.",
            },
        ],
        "task": [
            "python3 splitter.py \"80, 443, 8000\"  ->  prints: 80|443|8000 then count: 3",
            "split on ',', strip each piece, skip empty pieces",
            "print the cleaned pieces joined by '|', then 'count: <how many>'",
        ],
        "hints": [
            "pieces = sys.argv[1].split(','); clean = []; for piece in pieces: piece = "
            "piece.strip(); if piece: clean.append(piece)",
            "print('|'.join(clean)) and print('count:', len(clean))",
        ],
        "default_args": "80, 443, 8000",
        "starter": "#!/usr/bin/env python3\n"
                   "\"\"\"py03 - Strings.\n\n"
                   "Usage: python3 splitter.py \"80, 443, 8000\"\n"
                   "\"\"\"\nimport sys\n\n"
                   "# TODO: split sys.argv[1] on ','\n"
                   "# TODO: strip each piece and keep the non-empty ones\n"
                   "# TODO: print joined with '|' and print count: N\n",
        "reference": r'''#!/usr/bin/env python3
"""py03 - Strings."""
import sys

clean = []
for piece in sys.argv[1].split(","):
    piece = piece.strip()
    if piece:
        clean.append(piece)

print("|".join(clean))
print("count:", len(clean))
''',
        "checks": [
            {"id": "compile", "label": "Script is valid Python (no syntax errors)",
             "kind": "compile"},
            {"id": "three", "label": "Cleans '80, 443, 8000' into 80|443|8000, count 3",
             "kind": "run", "args": ["80, 443, 8000"], "rc_zero": True,
             "expect_all": ["80\\|443\\|8000", "count: 3"]},
            {"id": "one", "label": "A single value gives count: 1",
             "kind": "run", "args": ["22"], "rc_zero": True,
             "expect_all": ["count: 1"]},
        ],
    },
    # ------------------------------------------------------------------ py04
    {
        "id": "py04",
        "n": 6,
        "title": "Lists & loops",
        "tag": "for / append / sorted / set",
        "file": "py04/lists.py",
        "brief": (
            "This is the heart of the port parser inside day01: walk a list of strings, convert "
            "each piece, and keep a sorted list with no doubles."
        ),
        "concepts": [
            {
                "term": "List and for",
                "eli5": "nums = [] makes an empty list. for piece in pieces: visits each piece "
                        "in order. nums.append(3) adds 3 at the end.",
                "tech": "list.append mutates the list; iteration keeps input order.",
            },
            {
                "term": "sorted and set",
                "eli5": "sorted([3, 1, 2]) gives [1, 2, 3]. set([3, 1, 2, 3]) removes doubles; "
                        "sorted(set(...)) gives a sorted list without repeats.",
                "tech": "set() drops order and duplicates; sorted(set(x)) -> list[int].",
            },
            {
                "term": "if inside the loop",
                "eli5": "An if written one level deeper inside the for runs once per item. "
                        "'if piece:' is a plain yes/no: is the string non-empty?",
                "tech": "Each block gets its own indentation level: for at 0, body at 4, if-body "
                        "at 8.",
            },
        ],
        "task": [
            "python3 lists.py \"3,1,2,3\"  ->  prints: sorted: 1 2 3 then count: 3",
            "split on comma, int() each piece, skip blanks",
            "print the sorted unique numbers joined with a space, then how many are left",
        ],
        "hints": [
            "nums = []; for piece in sys.argv[1].split(','): piece = piece.strip(); "
            "if piece: nums.append(int(piece))",
            "uniq = sorted(set(nums)); print('sorted:', ' '.join(str(n) for n in uniq)); "
            "print('count:', len(uniq))",
        ],
        "default_args": "3,1,2,3",
        "starter": "#!/usr/bin/env python3\n"
                   "\"\"\"py04 - Lists & loops.\n\n"
                   "Usage: python3 lists.py \"3,1,2,3\"   ->  sorted: 1 2 3 / count: 3\n"
                   "\"\"\"\nimport sys\n\n"
                   "# TODO: split on ',', strip, int(), append to nums (skip blanks)\n"
                   "# TODO: uniq = sorted(set(nums))\n"
                   "# TODO: print('sorted:', ...) and print('count:', len(uniq))\n",
        "reference": r'''#!/usr/bin/env python3
"""py04 - Lists & loops."""
import sys

nums = []
for piece in sys.argv[1].split(","):
    piece = piece.strip()
    if piece:
        nums.append(int(piece))

uniq = sorted(set(nums))
print("sorted:", " ".join(str(n) for n in uniq))
print("count:", len(uniq))
''',
        "checks": [
            {"id": "compile", "label": "Script is valid Python (no syntax errors)",
             "kind": "compile"},
            {"id": "dedupe", "label": "3,1,2,3 becomes sorted: 1 2 3 and count: 3",
             "kind": "run", "args": ["3,1,2,3"], "rc_zero": True,
             "expect_all": ["sorted: 1 2 3", "count: 3"]},
            {"id": "single", "label": "10,10 becomes sorted: 10 and count: 1",
             "kind": "run", "args": ["10,10"], "rc_zero": True,
             "expect_all": ["sorted: 10", "count: 1"]},
        ],
    },
    # ------------------------------------------------------------------ py05
    {
        "id": "py05",
        "n": 7,
        "title": "Decisions",
        "tag": "if / elif / else / range",
        "file": "py05/fizz.py",
        "brief": (
            "Programs decide. Loop over a range of numbers and pick a different action for "
            "each with if / elif / else - the classic FizzBuzz warm-up."
        ),
        "concepts": [
            {
                "term": "range",
                "eli5": "range(1, 6) goes 1, 2, 3, 4, 5 - it stops BEFORE 6. So 'up to and "
                        "including n' is range(1, n + 1).",
                "tech": "range(start, stop) is half-open. for n in range(1, int(sys.argv[1]) + 1):",
            },
            {
                "term": "if / elif / else order",
                "eli5": "Python checks the first condition, then each elif, and else catches the "
                        "rest. Order matters: the special case (divisible by 15) must be checked "
                        "BEFORE the plain 'by 3' case, or 15 prints Fizz forever.",
                "tech": "The first true branch runs and the rest are skipped.",
            },
            {
                "term": "n % 3 == 0",
                "eli5": "n % 3 is the remainder after dividing by 3. == 0 asks 'divides evenly?'.",
                "tech": "% returns the remainder; == compares and gives True or False.",
            },
        ],
        "task": [
            "python3 fizz.py 5  ->  prints one line per number 1..5: 1, 2, Fizz, 4, Buzz",
            "multiples of 3 -> Fizz, of 5 -> Buzz, of both -> FizzBuzz, otherwise the number",
            "read the upper bound with int(sys.argv[1])",
        ],
        "hints": [
            "for n in range(1, int(sys.argv[1]) + 1):  then an if/elif/elif/else inside it.",
            "Check n % 15 == 0 first (print FizzBuzz), then n % 3 == 0 (Fizz), then n % 5 == 0 "
            "(Buzz), else print(n).",
        ],
        "default_args": "5",
        "starter": "#!/usr/bin/env python3\n"
                   "\"\"\"py05 - FizzBuzz.\n\n"
                   "Usage: python3 fizz.py 5   ->  1 / 2 / Fizz / 4 / Buzz\n"
                   "\"\"\"\nimport sys\n\n"
                   "# TODO: for n in range(1, int(sys.argv[1]) + 1):\n"
                   "# TODO: check % 15, then % 3, then % 5, else print the number\n",
        "reference": r'''#!/usr/bin/env python3
"""py05 - FizzBuzz."""
import sys

for n in range(1, int(sys.argv[1]) + 1):
    if n % 15 == 0:
        print("FizzBuzz")
    elif n % 3 == 0:
        print("Fizz")
    elif n % 5 == 0:
        print("Buzz")
    else:
        print(n)
''',
        "checks": [
            {"id": "compile", "label": "Script is valid Python (no syntax errors)",
             "kind": "compile"},
            {"id": "five", "label": "fizz.py 5 prints 1, 2, Fizz, 4, Buzz (one per line)",
             "kind": "run", "args": ["5"], "rc_zero": True,
             "expect_all": ["(?m)^1$", "(?m)^2$", "(?m)^Fizz$", "(?m)^4$", "(?m)^Buzz$"]},
            {"id": "fifteen", "label": "fizz.py 15 prints FizzBuzz and not 15",
             "kind": "run", "args": ["15"], "rc_zero": True,
             "expect_all": ["(?m)^FizzBuzz$"], "expect_none": ["(?m)^15$"]},
        ],
    },
    # ------------------------------------------------------------------ py06
    {
        "id": "py06",
        "n": 8,
        "title": "Functions & scope",
        "tag": "def / return / parameters / local names",
        "file": "py06/greet.py",
        "brief": (
            "The thing that bit you on day01. Define your own function, give it parameters, "
            "get a value back with return - and see why a function's variables do not exist "
            "outside it."
        ),
        "concepts": [
            {
                "term": "def and calling",
                "eli5": "def greet(name): says 'here is a recipe called greet that takes one "
                        "thing called name'. Calling greet('zoth') runs it with name = 'zoth'.",
                "tech": "Parameters are local names bound at call time. The call is written "
                        "greet('zoth'); the definition never runs until then.",
            },
            {
                "term": "return vs print",
                "eli5": "return hands a value back to the caller so it can be stored or used "
                        "again. print only shows it on screen and hands back None.",
                "tech": "A function without return returns None. return ends the function "
                        "immediately; you can only return from inside a function.",
            },
            {
                "term": "scope (why day01 crashed)",
                "eli5": "Variables made inside a function - parameters included - are private "
                        "to it. greet's 'name' does not exist outside greet. To use a value "
                        "outside: return it, or pass it in as an argument.",
                "tech": "Local scope. A function called with timeout=1 has its own local "
                        "timeout; the caller still needs its own variable for it (day01's main "
                        "keeps it on args.timeout).",
            },
        ],
        "task": [
            "python3 greet.py zoth  ->  prints: Hello, ZOTH!",
            "write TWO functions: greet(name) returning 'Hello, <name>!' and shout(text) "
            "returning text.upper()",
            "then print greet(shout(sys.argv[1])) - the result of one is the input of the other",
        ],
        "hints": [
            "def shout(text): return text.upper()   and   def greet(name): return f'Hello, {name}!'",
            "result = greet(shout(sys.argv[1]))  then  print(result)",
        ],
        "default_args": "zoth",
        "starter": "#!/usr/bin/env python3\n"
                   "\"\"\"py06 - Functions & scope.\n\n"
                   "Usage: python3 greet.py zoth   ->  Hello, ZOTH!\n"
                   "\"\"\"\nimport sys\n\n"
                   "# TODO: def shout(text): return text.upper()\n"
                   "# TODO: def greet(name): return f\"Hello, {name}!\"\n"
                   "# TODO: print(greet(shout(sys.argv[1])))\n",
        "reference": r'''#!/usr/bin/env python3
"""py06 - Functions & scope."""
import sys


def shout(text):
    return text.upper()


def greet(name):
    return f"Hello, {name}!"


print(greet(shout(sys.argv[1])))
''',
        "checks": [
            {"id": "compile", "label": "Script is valid Python (no syntax errors)",
             "kind": "compile"},
            {"id": "zoth", "label": "greet.py zoth prints Hello, ZOTH!",
             "kind": "run", "args": ["zoth"], "rc_zero": True,
             "expect_all": ["Hello, ZOTH!"]},
            {"id": "ada", "label": "greet.py ada prints Hello, ADA!",
             "kind": "run", "args": ["ada"], "rc_zero": True,
             "expect_all": ["Hello, ADA!"]},
        ],
    },
    # ------------------------------------------------------------------ py07
    {
        "id": "py07",
        "n": 9,
        "title": "Dicts",
        "tag": "dict / .get / items / sorted",
        "file": "py07/count.py",
        "brief": (
            "A dictionary maps a key to a value - a word to how many times it appeared. "
            "Scanners use the same shape for counts per host, per port, per path."
        ),
        "concepts": [
            {
                "term": "dict",
                "eli5": "counts = {} is an empty dictionary. counts['a'] = 2 stores 2 under the "
                        "key 'a'. Looking up a key that is missing raises KeyError.",
                "tech": "dict literal {}; keys must be hashable (str, int, tuple).",
            },
            {
                "term": ".get(key, 0)",
                "eli5": "counts.get(word, 0) means 'the count for this word, or 0 if it is not "
                        "in there yet'. That is why .get(w, 0) + 1 never crashes on a new word.",
                "tech": "dict.get(key, default) - no exception for missing keys.",
            },
            {
                "term": "items and sorted",
                "eli5": "counts.items() hands you (word, number) pairs so a for loop can read "
                        "both. sorted(counts) gives the keys in alphabetical order.",
                "tech": "for word, n in counts.items(): ...   sorted(d) iterates keys.",
            },
        ],
        "task": [
            "python3 count.py \"a b a c a\"  ->  prints: a=3 b=1 c=1",
            "count every space-separated word; print word=count pairs sorted by word, "
            "separated by single spaces",
        ],
        "hints": [
            "counts = {}; for w in sys.argv[1].split(): counts[w] = counts.get(w, 0) + 1",
            "print(' '.join(f'{w}={counts[w]}' for w in sorted(counts)))",
        ],
        "default_args": "a b a c a",
        "starter": "#!/usr/bin/env python3\n"
                   "\"\"\"py07 - Dicts.\n\n"
                   "Usage: python3 count.py \"a b a c a\"   ->  a=3 b=1 c=1\n"
                   "\"\"\"\nimport sys\n\n"
                   "# TODO: counts = {}; count sys.argv[1].split() with counts.get(w, 0) + 1\n"
                   "# TODO: print 'word=count' pairs sorted by word, separated by spaces\n",
        "reference": r'''#!/usr/bin/env python3
"""py07 - Dicts."""
import sys

counts = {}
for word in sys.argv[1].split():
    counts[word] = counts.get(word, 0) + 1

print(" ".join(f"{w}={counts[w]}" for w in sorted(counts)))
''',
        "checks": [
            {"id": "compile", "label": "Script is valid Python (no syntax errors)",
             "kind": "compile"},
            {"id": "abc", "label": "'a b a c a' prints a=3 b=1 c=1",
             "kind": "run", "args": ["a b a c a"], "rc_zero": True,
             "expect_all": ["a=3", "b=1", "c=1"]},
            {"id": "single", "label": "'x' prints x=1",
             "kind": "run", "args": ["x"], "rc_zero": True,
             "expect_all": ["x=1"]},
        ],
    },
    # ------------------------------------------------------------------ py08
    {
        "id": "py08",
        "n": 10,
        "title": "Errors & files",
        "tag": "try/except / sys.exit / with / open",
        "file": "py08/reader.py",
        "brief": (
            "Real scripts meet bad input and missing files. This lesson: catch a crash while "
            "it is still a clean message, set an exit code, and read a file with with."
        ),
        "concepts": [
            {
                "term": "try / except",
                "eli5": "try: do the risky thing. except ValueError: what to do instead of "
                        "crashing. Python jumps to the except block the moment the try block "
                        "raises that error.",
                "tech": "Catch only what you can handle: ValueError for int('abc'), OSError "
                        "(includes FileNotFoundError) for files. except Exception also catches "
                        "your own typos, so avoid it.",
            },
            {
                "term": "exit codes",
                "eli5": "sys.exit(1) ends the script marking failure for whatever ran it; "
                        "ending normally is 0. Shells, CI and the CHECK harness read this code.",
                "tech": "sys.exit(status) raises SystemExit; 0 = success, anything else = failure.",
            },
            {
                "term": "with open(...)",
                "eli5": "with open(path) as fh: hands you the file as fh and closes it when the "
                        "block ends - even if something inside goes wrong.",
                "tech": "Context manager. fh.read() returns the whole text; "
                        "fh.read().splitlines() gives the lines without the newline characters.",
            },
        ],
        "task": [
            "python3 reader.py demo.txt  ->  prints: lines: 3 then first: first line",
            "open the path from sys.argv[1], count its lines, print the first line",
            "missing file or no argument: print 'cannot read' and exit with code 1",
        ],
        "hints": [
            "with open(sys.argv[1]) as fh: lines = fh.read().splitlines()",
            "try: ... except OSError: print('cannot read'); sys.exit(1) - and check "
            "len(sys.argv) > 1 BEFORE opening, or reading sys.argv[1] raises IndexError.",
        ],
        "default_args": "demo.txt",
        "starter": "#!/usr/bin/env python3\n"
                   "\"\"\"py08 - Errors & files.\n\n"
                   "Usage: python3 reader.py demo.txt   ->  lines: 3 / first: first line\n\"\"\"\n"
                   "import sys\n\n"
                   "# TODO: if len(sys.argv) < 2: print('cannot read'); sys.exit(1)\n"
                   "# TODO: try: with open(sys.argv[1]) as fh: lines = fh.read().splitlines()\n"
                   "# TODO: except OSError: print('cannot read'); sys.exit(1)\n"
                   "# TODO: print('lines:', len(lines)); print('first:', lines[0])\n",
        "reference": r'''#!/usr/bin/env python3
"""py08 - Errors & files."""
import sys

if len(sys.argv) < 2:
    print("cannot read: no path given")
    sys.exit(1)

try:
    with open(sys.argv[1]) as fh:
        lines = fh.read().splitlines()
except OSError:
    print("cannot read: file not found")
    sys.exit(1)

print("lines:", len(lines))
print("first:", lines[0] if lines else "")
''',
        "checks": [
            {"id": "compile", "label": "Script is valid Python (no syntax errors)",
             "kind": "compile"},
            {"id": "reads", "label": "reader.py demo.txt prints lines: 3 and first: first line",
             "kind": "run", "args": ["demo.txt"], "rc_zero": True,
             "expect_all": ["lines: 3", "first: first line"]},
            {"id": "missing", "label": "A missing file prints a clean message and exits non-zero",
             "kind": "run", "args": ["nope.txt"], "rc_nonzero": True,
             "expect_all": ["(?i)cannot read|not found|missing"]},
        ],
    },
    # ------------------------------------------------------------------ py09
    {
        "id": "py09",
        "n": 11,
        "title": "argparse",
        "tag": "flags / add_argument / args.timeout",
        "file": "py09/flags.py",
        "brief": (
            "day01 uses argparse so you type -p 80,443 and -t 0.5 instead of counting "
            "positions. This lesson builds a small flag-driven CLI - and shows exactly where "
            "args.timeout comes from."
        ),
        "concepts": [
            {
                "term": "parser",
                "eli5": "ap = argparse.ArgumentParser() creates the parser. "
                        "ap.add_argument('name') adds a required positional value. "
                        "ap.add_argument('-n', '--times', type=int, default=1) adds an optional "
                        "flag. args = ap.parse_args() reads the command line and puts each "
                        "value on args: args.name, args.times.",
                "tech": "type= converts the text ('2' -> 2). default= is used when the flag is "
                        "not typed. parse_args() also handles -h and errors on unknown flags.",
            },
            {
                "term": "why args.timeout",
                "eli5": "The -n 2 you type becomes args.times - a normal variable created at the "
                        "line args = ap.parse_args() inside main. So inside main you write "
                        "args.times, and nowhere else knows that name.",
                "tech": "parse_args() returns an argparse.Namespace; each long flag becomes an "
                        "attribute (name '--times' -> args.times).",
            },
        ],
        "task": [
            "python3 flags.py ada -n 2  ->  prints 'hello ada' twice, then 'repeated: 2'",
            "python3 flags.py bob       ->  prints 'hello bob' once, then 'repeated: 1'",
            "positional name; optional -n/--times (int, default 1); loop that many times",
        ],
        "hints": [
            "ap.add_argument('name'); ap.add_argument('-n', '--times', type=int, default=1); "
            "args = ap.parse_args()",
            "for _ in range(args.times): print(f'hello {args.name}')  then "
            "print('repeated:', args.times)",
        ],
        "default_args": "ada -n 2",
        "starter": "#!/usr/bin/env python3\n"
                   "\"\"\"py09 - argparse.\n\n"
                   "Usage:\n"
                   "    python3 flags.py ada -n 2   ->  hello ada (x2) / repeated: 2\n"
                   "    python3 flags.py bob        ->  hello bob / repeated: 1\n\"\"\"\n"
                   "import argparse\n\n"
                   "# TODO: ap = argparse.ArgumentParser()\n"
                   "# TODO: ap.add_argument('name')\n"
                   "# TODO: ap.add_argument('-n', '--times', type=int, default=1)\n"
                   "# TODO: args = ap.parse_args(); loop range(args.times) printing hello name\n",
        "reference": r'''#!/usr/bin/env python3
"""py09 - argparse."""
import argparse

ap = argparse.ArgumentParser(description="greet someone several times")
ap.add_argument("name")
ap.add_argument("-n", "--times", type=int, default=1)
args = ap.parse_args()

for _ in range(args.times):
    print(f"hello {args.name}")
print("repeated:", args.times)
''',
        "checks": [
            {"id": "compile", "label": "Script is valid Python (no syntax errors)",
             "kind": "compile"},
            {"id": "twice", "label": "flags.py ada -n 2 greets ada twice and says repeated: 2",
             "kind": "run", "args": ["ada", "-n", "2"], "rc_zero": True,
             "expect_all": ["(?s)hello ada.*hello ada.*repeated: 2"]},
            {"id": "default", "label": "flags.py bob greets once and says repeated: 1",
             "kind": "run", "args": ["bob"], "rc_zero": True,
             "expect_all": ["hello bob", "repeated: 1"]},
        ],
    },
    # ------------------------------------------------------------------ net01 (Bridge)
    {
        "id": "net01",
        "n": 1,
        "title": "Networking & HTTP 101",
        "tag": "socket / connect_ex / requests.get",
        "file": "net01/ping_lab.py",
        "track": "bridge",
        "brief": (
            "Your bridge from pure Python into offensive security tooling. Combine a raw TCP "
            "socket check with an HTTP GET request against HackLab's live local target."
        ),
        "concepts": [
            {
                "term": "TCP socket",
                "eli5": "A phone call to a specific port on an IP address. connect_ex((host, port)) "
                        "returns 0 when the port answers, or a non-zero error code when closed.",
                "tech": "socket.socket(AF_INET, SOCK_STREAM) creates an IPv4 TCP socket. Always "
                        "call settimeout() so a filtered port cannot hang forever.",
            },
            {
                "term": "requests.get()",
                "eli5": "Fetches a web URL in one line and gives you r.status_code (like 200) "
                        "and r.headers (like Server).",
                "tech": "requests handles DNS, TCP, HTTP framing, and decoding automatically.",
            },
            {
                "term": "Loopback (127.0.0.1)",
                "eli5": "127.0.0.1 always points to your own computer. Practising here is 100% "
                        "safe, fast, and legal.",
                "tech": "RFC 1122 loopback range (127.0.0.0/8) never leaves the host network stack.",
            },
        ],
        "task": [
            "Usage: python3 ping_lab.py <host> <port> <url> (default args point at your local lab).",
            "Open a TCP socket with a 1s timeout and call connect_ex((host, port)).",
            "Print 'TCP: OPEN' if connect_ex returns 0, else 'TCP: CLOSED'.",
            "Send requests.get(url, timeout=3) and print 'HTTP: <status_code>'.",
        ],
        "hints": [
            "host = sys.argv[1]; port = int(sys.argv[2]); url = sys.argv[3]",
            "with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s: s.settimeout(1.0); ok = (s.connect_ex((host, port)) == 0)",
            "r = requests.get(url, timeout=3); print(f'HTTP: {r.status_code}')",
        ],
        "default_args": "127.0.0.1 {PORT} {LAB}",
        "starter": "#!/usr/bin/env python3\n"
                   "\"\"\"net01 - Networking & HTTP 101 Bridge.\n\n"
                   "Usage:\n"
                   "    python3 ping_lab.py 127.0.0.1 {PORT} {LAB}\n"
                   "\"\"\"\nimport socket\nimport sys\nimport requests\n\n"
                   "host = sys.argv[1]\n"
                   "port = int(sys.argv[2])\n"
                   "url = sys.argv[3]\n\n"
                   "# TODO 1: check TCP with socket.socket + settimeout(1.0) + connect_ex((host, port))\n"
                   "# TODO 2: print 'TCP: OPEN' if 0 else 'TCP: CLOSED'\n"
                   "# TODO 3: r = requests.get(url, timeout=3) and print(f'HTTP: {r.status_code}')\n",
        "reference": r'''#!/usr/bin/env python3
"""net01 - Networking & HTTP 101 Bridge."""
import socket
import sys

import requests

host = sys.argv[1]
port = int(sys.argv[2])
url = sys.argv[3]

with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
    s.settimeout(1.0)
    is_open = s.connect_ex((host, port)) == 0

print("TCP: OPEN" if is_open else "TCP: CLOSED")

r = requests.get(url, timeout=3)
print(f"HTTP: {r.status_code}")
''',
        "checks": [
            {"id": "compile", "label": "Script is valid Python (no syntax errors)",
             "kind": "compile"},
            {"id": "tcp_open", "label": "Detects local lab port {PORT} as TCP: OPEN",
             "kind": "run", "args": ["127.0.0.1", "{PORT}", "{LAB}"], "rc_zero": True,
             "expect_all": ["TCP:\\s*OPEN"]},
            {"id": "http_ok", "label": "Fetches /lab/ and prints HTTP: 200",
             "kind": "run", "args": ["127.0.0.1", "{PORT}", "{LAB}"], "rc_zero": True,
             "expect_all": ["HTTP:\\s*200"]},
        ],
    },
]
