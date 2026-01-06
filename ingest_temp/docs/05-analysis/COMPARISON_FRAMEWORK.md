# 🏆 Programming Challenge Comparison Framework

## Objective Comparison Criteria

### 1. Correctness (40 points)
**How to evaluate:**
- Run both implementations with identical test cases
- Count passing tests vs total tests
- Check edge case handling
- Verify output correctness

**Scoring:**
- All tests pass: 40 pts
- 90%+ pass: 35 pts
- 80%+ pass: 30 pts
- <80% pass: proportional

### 2. Code Quality (25 points)
**Metrics:**
- Type hints coverage: 5 pts
- Docstring completeness: 5 pts
- Code readability (variable names, structure): 5 pts
- Error handling: 5 pts
- DRY principle (no duplication): 5 pts

### 3. Efficiency (15 points)
**Benchmarks:**
- Time complexity analysis: 5 pts
- Performance test (1000 locations): 5 pts
- Memory efficiency: 5 pts

**Performance test:**
```python
import time
n = 1000
locations = generate_test_locations(n)
start = time.time()
result = router.optimize_route_with_time_windows(locations, "08:00")
elapsed = time.time() - start
print(f"Time for {n} locations: {elapsed:.3f}s")
```

### 4. Testing (10 points)
**Metrics:**
- Number of tests: 3 pts
- Edge case coverage: 4 pts
- Test clarity: 3 pts

**Required edge cases:**
1. Location with no time window
2. Deadline already passed
3. Multiple locations same cardinal
4. Route too long
5. Empty route
6. Invalid time format

### 5. Documentation (10 points)
**Metrics:**
- Docstrings quality: 5 pts
- Inline comments: 3 pts
- Usage examples: 2 pts

---

## Comparison Process

### Step 1: Automated Testing
```bash
# Run Claude's tests against Claude's implementation
pytest liewood_wave_optimizer/tests/test_time_constrained_router.py

# Run Gemini's tests (if they exist)
pytest liewood_wave_optimizer/tests/test_time_constrained_router_gemini.py

# Cross-test: Claude's implementation with Gemini's tests (and vice versa)
```

### Step 2: Static Code Analysis
```bash
# Check code quality
pylint time_constrained_router_claude.py
pylint time_constrained_router.py  # Gemini's

# Check complexity
radon cc time_constrained_router_claude.py
radon cc time_constrained_router.py

# Count lines
wc -l time_constrained_router_claude.py time_constrained_router.py
```

### Step 3: Performance Benchmarking
```python
# Create benchmark script
python scripts/benchmark_routers.py --implementations claude,gemini
```

### Step 4: Manual Code Review
- Algorithm clarity
- Edge case handling
- Error messages quality
- Maintainability

---

## Comparison Table Template

| Criterion | Claude | Gemini | Winner |
|-----------|--------|--------|--------|
| **Correctness (40)** |
| Tests passing | ?/22 | ?/? | ? |
| Edge cases handled | 11/11 | ?/? | ? |
| Subtotal | ?/40 | ?/40 | ? |
| **Code Quality (25)** |
| Type hints | ?/5 | ?/5 | ? |
| Docstrings | ?/5 | ?/5 | ? |
| Readability | ?/5 | ?/5 | ? |
| Error handling | ?/5 | ?/5 | ? |
| DRY principle | ?/5 | ?/5 | ? |
| Subtotal | ?/25 | ?/25 | ? |
| **Efficiency (15)** |
| Time complexity | ?/5 | ?/5 | ? |
| 1000 loc perf | ?/5 | ?/5 | ? |
| Memory | ?/5 | ?/5 | ? |
| Subtotal | ?/15 | ?/15 | ? |
| **Testing (10)** |
| Number of tests | ?/3 | ?/3 | ? |
| Edge coverage | ?/4 | ?/4 | ? |
| Test clarity | ?/3 | ?/3 | ? |
| Subtotal | ?/10 | ?/10 | ? |
| **Documentation (10)** |
| Docstrings | ?/5 | ?/5 | ? |
| Comments | ?/3 | ?/3 | ? |
| Examples | ?/2 | ?/2 | ? |
| Subtotal | ?/10 | ?/10 | ? |
| **TOTAL (100)** | **?** | **?** | **?** |
| **Time taken** | 35 min | ? min | ? |

---

## Next Steps

1. **User should:**
   - Ask Gemini to read their completion report
   - Run automated tests on both implementations
   - Execute performance benchmarks
   - Fill in comparison table

2. **Create benchmark script:**
   ```bash
   python scripts/create_comparison_benchmark.py
   ```

3. **Final decision:**
   - Based on objective scores
   - Consider strengths/weaknesses
   - Define collaboration model accordingly

---

## Automated Comparison Script

Would you like me to create an automated comparison script that:
- Runs both implementations with same test data
- Measures performance
- Analyzes code quality
- Generates comparison report

Just say: "create comparison script"
