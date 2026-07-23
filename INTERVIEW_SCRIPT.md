# 🎤 Interview Script — Aegean Island Tours
### Speak this exactly as written. You are the candidate.

---

## 🟢 OPENING — "Tell me about your project" (say this first, always)

> "I built a Python program called **Aegean Island Tours**.
> It solves an optimisation problem —
> given a set of island hops and customer transport preferences,
> it finds the **minimum number of airborne hops** while keeping every customer satisfied.
>
> I structured it as a proper Python **package** so each concern lives in its own module
> and every piece can be tested independently.
>
> Let me walk you through it."

---

## 🟡 STEP 1 — Project Structure (say this when asked "how is it structured?")

> "The project has this layout:
>
> - `main.py` — a one-liner launcher. An examiner can run it immediately.
> - `aegean_tours/` — the real package with all the logic split into modules:
>   - `models.py` — the Customer data class
>   - `parser.py` — input reading and validation
>   - `solver.py` — the core optimization algorithm
>   - `formatter.py` — converts result to required output string
>   - `cli.py` — handles CLI modes, logging, and error handling
>   - `__init__.py` — defines the public API and package version
>   - `__main__.py` — enables running with `python3 -m aegean_tours`
> - `tests/` — a full pytest suite covering all modules
>
> I split into modules to follow the **Single Responsibility Principle** —
> each module does one job and can be tested on its own."

---

## 🟡 STEP 2 — `models.py` — The Data Model

> "I start with `models.py`.
> It defines a single class called `Customer`.
>
> Each customer has two fields:
> - `airborne_hop` — a single integer or `None`. Per the spec, each customer can have **at most one** airborne preference.
> - `by_sea_hops` — stored as a **frozenset**. I chose frozenset because order doesn't matter, it's immutable so it can't be accidentally modified, and it gives O(1) membership testing.
>
> Using a proper class instead of raw tuples or dicts makes the solver code clean and readable."

---

## 🟡 STEP 3 — `parser.py` — Input Parsing & Validation

> "Next is `parser.py`. The main function is `parse_input(source)`.
>
> It accepts any text stream — a file, stdin, or a `StringIO` object — so it's easy to test.
>
> It reads:
> - Line 1: `H` — number of island hops
> - Line 2: `C` — number of customers
> - Then one preference line per customer
>
> I validate everything from the spec:
> - `H` must be a non-negative integer
> - `C` must be between 0 and 250
> - Each customer can have **at most one** airborne preference
> - No duplicate `(hop, transport)` pairs allowed
> - Hop index must be in range `0` to `H-1`
> - Transport must be exactly `airborne` or `by-sea`
>
> If any rule is broken, I raise a `ValueError` with a clear message and the exact line number.
> This way validation errors are caught early, before the algorithm even runs."

---

## 🟡 STEP 4 — `solver.py` — THE CORE ALGORITHM ⭐ (most important)

> "Now the most important part — `solver.py`.
> The main function is `solve(H, customers)`.
>
> I used a **Greedy Constraint Propagation** algorithm.
>
> The key insight is this:
> Starting with **all hops as by-sea** is already the cheapest possible answer — zero airborne hops.
> I only flip a hop to airborne when a customer **forces** me to — when there is no other way to satisfy them.
>
> Here is how it works step by step:
>
> **Step 1 — Initialise:**
> I start with `hops = [False] * H` — all by-sea.
> I also build a reverse index: for each hop, which customers want it by-sea.
> This lets me quickly find who is affected when a hop turns airborne.
>
> **Step 2 — Seed:**
> I look for any customer with zero by-sea preferences.
> Those customers can only be satisfied by their airborne preference — so I queue that hop.
>
> **Step 3 — Propagate:**
> I dequeue a hop, flip it to airborne.
> Then for every customer who wanted that hop by-sea, I decrement their by-sea remaining counter.
> If any customer's counter hits zero, I force their airborne fallback into the queue.
> If they have no airborne fallback — I return `None`.
>
> **Step 4 — Terminate:**
> When the queue is empty, all customers are satisfied. I return the hops array.
>
> Because each customer has at most one airborne preference,
> there are **never any choices to make** — every decision is forced and deterministic.
> This guarantees the result is always the **minimum airborne count**.
>
> Time complexity: **O(H + C × K)** where K is average preferences per customer."

---

## 🟡 STEP 5 — `formatter.py` — Output Formatting

> "`formatter.py` has one pure function: `format_itinerary(H, hops)`.
>
> It converts a boolean list to the required spec string.
> For example: `[False, False, True, False]` becomes `'0 by-sea, 1 by-sea, 2 airborne, 3 by-sea'`
>
> I added a defensive guard: if `len(hops) != H`, it raises a `ValueError`.
>
> Because it's a pure function with no side effects, it's trivially testable — no mocking needed."

---

## 🟡 STEP 6 — `cli.py` — Entry Point

> "`cli.py` is the full entry point. It handles **3 input modes**:
>
> 1. **File argument** — `python3 main.py input.txt` — reads from a file
> 2. **Piped stdin** — `python3 main.py < input.txt` — reads from stdin, detected with `select`
> 3. **No argument** — runs a built-in spec example (useful in PyCharm or bare terminal)
>
> Logging is configured here — DEBUG level, writing to `aegean_tours.log` only.
> **stdout contains only the required result** — no debug noise.
> This matters for automated evaluators — if debug output goes to stdout, the evaluator fails.
>
> `_write_output()` prints to stdout AND saves to `output.txt`.
>
> Everything is wrapped in try/except:
> - `ValueError` → prints `ERROR: <message>` and exits
> - `FileNotFoundError` → clean file-not-found message
> - Any unexpected exception → logged to the log file with full traceback"

---

## 🟡 STEP 7 — `__init__.py` and `__main__.py`

> "`__init__.py` is the package's front door.
> I re-export the key symbols — `Customer`, `parse_input`, `solve`, `format_itinerary`, `main` —
> so users can write `from aegean_tours import solve` instead of importing from deep submodules.
> `__all__` declares the official public API.
> `__version__` keeps versioning centralized.
>
> `__main__.py` enables running with `python3 -m aegean_tours`.
> It's a one-liner that delegates to `cli.main()` — a standard Python idiom."

---

## 🟡 STEP 8 — Tests

> "I wrote a full pytest suite in `tests/`:
>
> - `test_models.py` — Customer class construction, immutability, repr
> - `test_parser.py` — valid inputs, all boundary values, all validation errors
> - `test_solver.py` — spec example, all-by-sea, forced airborne, cascade propagation, `NO ITINERARY`, edge cases
> - `test_formatter.py` — exact output strings, separators, length mismatches
> - `test_cli.py` — all 3 input modes, error exits, file creation
>
> Tests run with `pytest tests/ -v`.
>
> I used `StringIO` for parser tests so no actual files are needed.
> For CLI tests I used `monkeypatch`, `capsys`, and `unittest.mock.patch` to simulate stdin and argv.
> This keeps tests fast, isolated, and repeatable."

---

## 🔴 CLOSING — Say this at the end

> "To summarize:
> I solved a constraint propagation problem with a greedy deterministic algorithm.
> I used only the Python standard library at runtime — `pytest` only for testing.
> stdout contains only the spec-required output.
> The package is well-structured, validated, and fully tested.
> Every module has a single responsibility and can be tested independently."

---

---
# ❓ MOCK INTERVIEWER Q&A — Strong Answers

---

**Q: "Why not brute force?"**
> "Brute force over `2^H` is exponential. My approach is linear: O(H + C×K).
> Since every decision is forced — no choices to make — greedy is optimal here."

---

**Q: "Why frozenset for `by_sea_hops`?"**
> "Order doesn't matter for membership checking. `frozenset` is immutable so it can't be accidentally modified, and gives O(1) lookup — faster than a list."

---

**Q: "How do you detect NO ITINERARY?"**
> "In `solve()`, when a customer loses all their by-sea options and has no airborne fallback, I return `None`. The CLI maps that to the string `NO ITINERARY`."

---

**Q: "What validations did you add?"**
> "H non-negative, C between 0 and 250, hop index in range, only `airborne`/`by-sea` as transport, no duplicate pairs per customer, and at most one airborne preference per customer."

---

**Q: "How does stdin detection work?"**
> "In `cli.py` I use `select.select([sys.stdin], [], [], 0)` — a non-blocking check. If stdin has data waiting, it reads from it. Otherwise it falls back to the built-in example."

---

**Q: "Why keep `main.py` and `__main__.py` both?"**
> "`main.py` is the top-level script for `python3 main.py input.txt`.
> `__main__.py` enables `python3 -m aegean_tours input.txt` — standard Python package execution pattern. Both are one-liners that delegate to `cli.main()`."

---

**Q: "Why is stdout clean?"**
> "Logging is file-only — it goes to `aegean_tours.log`. If debug output went to stdout, an automated evaluator would see unexpected text and fail. stdout only ever has the result or `NO ITINERARY`."

---

**Q: "What's the time complexity?"**
> "O(H + C×K) — H to build the hops array, C×K to build the reverse index and propagate. Each hop is processed at most once due to the `forced` set that prevents duplicates in the queue."

---

**Q: "What would you improve?"**
> "I'd add a `pyproject.toml` for proper packaging, a `--verbose` CLI flag, and potentially add property-based testing with `hypothesis` to fuzz the parser and solver with random inputs."

---

**Q: "Did you face any challenges?"**
> "The cascade propagation was the trickiest part — making sure I didn't process the same hop twice and handling the case where a customer's airborne fallback was already airborne. I solved it with the `forced` deduplication set."

---

