# Interview Questions & Answers — Aegean Island Tours

---

## SECTION 1 — Problem Understanding

---

**Q1. Can you explain the problem in simple words?**

> We have a tour with H hops between islands. Each hop must be airborne or by-sea.
> Up to 250 customers each give us a list of preferred (hop, transport) pairs.
> A customer is satisfied if at least one of their preferred pairs matches the final plan.
> Goal: satisfy ALL customers while using the MINIMUM number of airborne hops.
> If it's impossible → output NO ITINERARY.

---

**Q2. What makes this problem challenging?**

> The challenge is that making one hop airborne (to satisfy one customer) can
> break another customer's satisfaction — creating a cascade effect.
> We need to handle this cascade efficiently and detect when it's impossible to resolve.

---

**Q3. Why minimise airborne hops specifically?**

> The spec states airborne transport is more expensive and produces more emissions.
> So we prefer by-sea whenever possible — airborne only when forced by customers.

---

## SECTION 2 — Algorithm

---

**Q4. What algorithm did you use and why?**

> I used Greedy Constraint Propagation.
> Key insight: starting with ALL hops as by-sea is already the cheapest answer.
> I only flip a hop to airborne when a customer FORCES me to.
> Since each customer has AT MOST ONE airborne preference, every decision is
> deterministic — there are never arbitrary choices. This guarantees the minimum.

---

**Q5. Why is greedy optimal here? Can you prove it?**

> Every hop I flip to airborne is strictly necessary:
> - A customer had zero by-sea options left
> - Their only remaining option was their single airborne preference
> - Removing that airborne flip would leave that customer unsatisfied
>
> Since every flip is necessary and we never flip unnecessarily, the count is minimum.
> The key constraint that makes greedy work: each customer has AT MOST ONE airborne
> preference, so there are never multiple choices — it's always deterministic.

---

**Q6. What is the time complexity?**

> O(H + C × K) where:
> - H = number of hops
> - C = number of customers (≤ 250)
> - K = average number of preferences per customer
>
> Each hop is processed at most once (forced set prevents duplicates).
> Each customer preference is visited at most twice (build index + propagation).
> With C ≤ 250, this runs in microseconds.

---

**Q7. What data structures did you use inside solve() and why?**

> - `defaultdict(list)` → `hop_to_bysea_customers` reverse index → O(1) lookup per hop
> - `list[int]` for `by_sea_remaining` → O(1) decrement per customer
> - `deque` for queue → O(1) popleft (list.pop(0) would be O(n))
> - `set` for forced → O(1) deduplication, prevents same hop being queued twice
> - `list[bool]` for hops → simple O(1) read/write assignment

---

**Q8. Could you have used a different algorithm? Like ILP or SAT solver?**

> Yes — this is a form of constraint satisfaction problem that could be solved
> with ILP or SAT. But it would be massive overkill.
> The special constraint (at most one airborne per customer) makes greedy provably
> optimal. No heavy solver needed, no external libraries, pure standard library.

---

**Q9. What happens in the cascade scenario?**

> Example: Customer A forces hop 0 airborne.
> Customer B had (hop 0, by-sea) as their ONLY by-sea preference.
> Now hop 0 is airborne, B's by-sea count hits 0.
> B has airborne preference hop 3 → force hop 3 airborne.
> This continues until the queue is empty or NO ITINERARY is detected.

---

## SECTION 3 — Code Design

---

**Q10. Why did you structure it as a package instead of a single file?**

> Single Responsibility Principle — each module does exactly one thing:
> - `models.py` → data representation only (Customer class)
> - `parser.py` → parse + validate only
> - `solver.py` → algorithm only
> - `formatter.py` → output formatting only
> - `cli.py` → I/O, logging, error handling only
>
> `main.py` is a one-liner launcher that delegates to `aegean_tours.cli.main()`.
> This means each module can be imported, mocked, and unit-tested in isolation
> without running the whole program. The examiner can still run `python3 main.py input.txt`
> immediately — no install step needed beyond `pytest` for the test suite.

---

**Q11. Why did you separate parse_input, solve, and format_itinerary?**

> Single Responsibility Principle. Each function does exactly one thing:
> - `parse_input()` (parser.py): reads raw text → validates → returns `list[Customer]`
> - `solve()` (solver.py): takes `list[Customer]` → returns `list[bool]` or `None`
> - `format_itinerary()` (formatter.py): takes `list[bool]` → returns spec string
>
> This makes unit testing straightforward — I can test each function in isolation
> by passing a `StringIO` or a hand-built list of `Customer` objects.
> It also makes the code easier to read, debug, and extend.

---

**Q12. What is the Customer class and why did you create it?**

> `Customer` (in `models.py`) holds two fields:
> - `airborne_hop: int | None` — the single airborne preference, or None
> - `by_sea_hops: frozenset[int]` — all by-sea preferences
>
> Using a named class instead of raw tuples or dicts makes the solver code
> readable: `cust.airborne_hop` is self-documenting.
> `frozenset` is used because order doesn't matter and it gives O(1) membership testing.

---

**Q13. Why does stdout only show the result and nothing else?**

> The spec says stdout must contain ONLY the itinerary or NO ITINERARY.
> If I printed debug messages to stdout, an automated evaluator checking the
> output would fail. So all logs go to `aegean_tours.log` instead.

---

**Q14. How did you handle logging?**

> I used Python's built-in `logging` module with DEBUG level, configured in `cli.py`.
> Logs write to `aegean_tours.log` (not stdout).
> I log at appropriate levels:
> - DEBUG: every customer parsed, every hop forced
> - INFO: file read, result saved to output.txt
> - WARNING: NO ITINERARY reason
> - ERROR: validation errors, file not found

---

**Q15. What validations did you add?**

> Every rule from the spec is validated in `parser.py`:
> - H ≥ 0, C between 0 and 250
> - Each customer has at most 1 airborne preference
> - No duplicate (hop, transport) pairs per customer
> - Hop index in range 0..H-1
> - Transport is exactly 'airborne' or 'by-sea'
> - File not found handled in cli.py
> - Malformed tokens raise ValueError with the exact line number

---

## SECTION 4 — Testing

---

**Q16. How did you test the solution?**

> I wrote 43 unit tests using pytest across 3 test files:
> - `test_parser.py`: 21 tests — valid inputs, all invalid input types, edge cases
> - `test_solver.py`: 15 tests — spec example, cascades, NO ITINERARY, edge cases
> - `test_formatter.py`: 7 tests — output format, separators, H mismatch
>
> I also created 9 example input files in `examples/` covering every scenario.

---

**Q17. What edge cases did you test?**

> - H = 0 (zero hops) → empty output
> - C = 0 (no customers) → all by-sea
> - C = 250 (maximum customers)
> - Single-hop tour, forced airborne or by-sea
> - Direct contradiction (customer A forces hop 0 airborne; B has only that hop by-sea)
> - Cascade contradiction (chain of forced hops leads to NO ITINERARY)
> - Customer's airborne fallback already set by another forced hop
> - Customer with absolutely no preferences (airborne=None, by_sea empty)
> - 250 customers each forcing a distinct hop (large sparse test)

---

**Q18. Did you test for the NO ITINERARY case?**

> Yes, 4 dedicated NO ITINERARY test cases in `test_solver.py`:
> 1. Direct contradiction: customer A forces hop 0 airborne; customer B has only that hop by-sea
> 2. Cascade contradiction: chain of forces leads to an unsatisfiable customer
> 3. All by-sea options forced airborne with no airborne fallback
> 4. Customer with no preferences at all (airborne_hop=None, by_sea_hops=[])

---

## SECTION 5 — Tricky Questions

---

**Q19. What if two customers both force the same hop airborne?**

> Handled by the `forced` set in `solver.py`. The second attempt to queue that hop
> is ignored (`if hop not in forced`). The hop is processed exactly once.

---

**Q20. What if a customer's airborne fallback is ALREADY airborne when needed?**

> Handled by: `if not hops[ap]: schedule_airborne(ap)`
> If `hops[ap]` is already True, we skip the queuing.
> The customer is already satisfied via their airborne preference.

---

**Q21. What if a customer lists the same hop as BOTH airborne and by-sea?**

> Example: customer has `(2, airborne)` and `(2, by-sea)`.
> These are different pairs — both valid per spec.
> The customer would be satisfied by either transport for hop 2.
> Our code handles this correctly — if hop 2 stays by-sea, customer is satisfied
> via by-sea pref. If hop 2 becomes airborne, satisfied via airborne pref.

---

**Q22. Can this algorithm ever give a WRONG (non-minimum) answer?**

> No. Proof:
> Every hop we flip is necessary (removing it unsatisfies someone).
> We never flip a hop without a customer forcing us.
> Therefore the set of airborne hops we produce is the minimum possible set.
> This is provable by induction on the propagation steps.

---

**Q23. What would you improve if you had more time?**

> 1. Add performance benchmarks for C=250, large H
> 2. Add a web API wrapper (Flask/FastAPI) for easy integration
> 3. Add a GUI input form for non-technical users
> 4. Add support for JSON input format
> 5. Generate a visual itinerary map output
> 6. Property-based testing (e.g., with Hypothesis) to stress-test the solver

---

**Q24. Why Python? Could you have used another language?**

> The spec requires Python. But the algorithm itself is language-agnostic.
> In Java/C++ it would be slightly faster but the same O(H + C×K) complexity.
> Python is excellent for this size problem (C ≤ 250) — no performance concerns.

---

**Q25. How does your solution scale?**

> With C ≤ 250 and typical K (few preferences per customer):
> - Parsing: microseconds
> - Solving: microseconds
> - Total: well under 1ms even for maximum input
>
> The algorithm is O(H + C×K) — linear — so it scales linearly with input size.

---

**Q26. How can the package be run? What are the two ways?**

> Two ways:
> 1. `python3 main.py [input.txt]` — top-level launcher in the project root
> 2. `python3 -m aegean_tours [input.txt]` — standard Python module mode
>
> Both delegate to `aegean_tours.cli.main()`. Supporting `-m` is a Python best
> practice for installable packages.
