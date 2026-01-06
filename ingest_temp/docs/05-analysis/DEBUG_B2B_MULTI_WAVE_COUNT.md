# DEBUG INVESTIGATION: B2B_MULTI Wave Count Issue

## Problem Statement
User reports that B2B_MULTI shows only wave #1 even after our fixes. This suggests the actual wave data structure might only contain 1 wave, not a display issue.

## Hypothesis
The wave planning service is only creating 1 wave for B2B_MULTI when there should be multiple waves (e.g., 63 waves).

## Debug Logging Added

### 1. Wave Planning Service Level
**File:** `/home/mateusz-labecki/programowanie/picker_optimization/src/liewood_wave_optimizer/wave_planning/wave_planning_service.py`

Added logging at three critical points in `plan_waves()` method:
- After `create_waves_greedy()` - Shows initial wave count
- After `apply_monotonic_routing()` - Shows if routing changes wave count
- After `calculate_wave_distances()` - Shows final wave count

Added detailed logging in `plan_all_waves()` method:
- Final results summary with wave IDs for all order classes

**Lines modified:** 594-607, 681-693

### 2. NiceGUI Page Level
**File:** `/home/mateusz-labecki/programowanie/picker_optimization/app/ui/pages/wave_page.py`

Added logging at four critical points:

#### A. After Wave Planning (line 321-331)
```python
# DEBUG: Log wave counts after creation
for cat, waves_list in self.waves.items():
    print(f"DEBUG: Category '{cat}' has {len(waves_list)} waves")
    if waves_list:
        print(f"  Wave IDs: {[w.get('wave_id') for w in waves_list]}")
```

#### B. Before/After ILS Optimization (lines 307-329)
```python
# DEBUG: Log wave counts BEFORE ILS optimization
# DEBUG: Log wave counts AFTER ILS optimization (with wave IDs)
```
**Critical check:** ILS optimization might be replacing multiple waves with a single optimized wave!

#### C. Results Tab Rendering (lines 604-612)
```python
# DEBUG: Log what's in self.waves when rendering results tab
for cat, waves in self.waves.items():
    print(f"DEBUG Results Tab: Category '{cat}' has {len(waves)} waves")
```

#### D. Route Map Dropdown Building (lines 725-733)
```python
# DEBUG: Log wave list details for route map dropdown
print(f"DEBUG Route Map: class_value='{class_value}', wave_list length={len(wave_list)}")
```

## Testing Instructions

### Step 1: Run Wave Planning
1. Start the NiceGUI application
2. Navigate to Wave Optimization (Admin) page
3. Load data
4. Create waves using priority_rules algorithm
5. Check console output for DEBUG logs

### Step 2: Monitor Console Output

Look for this pattern in the console:

```
DEBUG: After create_waves_greedy for B2B_MULTI: XX waves
DEBUG: After apply_monotonic_routing for B2B_MULTI: XX waves
DEBUG: After calculate_wave_distances for B2B_MULTI: XX waves

================================================================================
DEBUG: WavePlanningService.plan_all_waves() - Final Results
================================================================================
  B2B_MULTI: XX waves
    Wave IDs: [1, 2, 3, ...]
================================================================================

DEBUG: Wave counts BEFORE ILS optimization
  B2B_MULTI: XX waves
================================================================================

DEBUG: Wave counts AFTER ILS optimization
  B2B_MULTI: XX waves
    Wave IDs: [1, 2, 3, ...]
================================================================================

================================================================================
DEBUG: Wave Planning Results
================================================================================
DEBUG: Category 'B2B_MULTI' has XX waves
  Wave IDs: [1, 2, 3, ...]
================================================================================
```

### Step 3: Key Questions to Answer

1. **How many waves after greedy creation?**
   - Look for: `DEBUG: After create_waves_greedy for B2B_MULTI: XX waves`
   - Expected: Should be 63+ waves

2. **Does monotonic routing change the count?**
   - Compare before/after routing counts
   - If count drops, routing might be merging waves

3. **Does ILS optimization replace waves?**
   - Look at BEFORE vs AFTER ILS
   - **CRITICAL:** ILS might be returning a single optimized wave instead of multiple waves!

4. **Is data preserved in self.waves?**
   - Check final wave planning results
   - Check results tab rendering

5. **What reaches the Route Map dropdown?**
   - Check route map dropdown wave_list length
   - This tells us if data is lost in UI rendering

## Potential Root Causes

### A. ILS Optimizer Issue (Most Likely)
**Location:** `app/ui/pages/wave_page.py` lines 315-319

```python
if use_ils and dm:
    optimizer = ILSOptimizer(dm, timeout_sec=5.0)
    for cat in waves:
        if len(waves[cat]) >= 2:
            waves[cat] = optimizer.optimize(waves[cat])  # ← SUSPECT!
```

**Hypothesis:** `optimizer.optimize(waves[cat])` might return:
- A single optimized wave (wrong!)
- Instead of multiple optimized waves (correct!)

**Check:** Compare wave count BEFORE and AFTER ILS in console logs.

### B. Wave Planning Service Issue
**Location:** `wave_planning_service.py`

**Hypothesis:** One of these steps might be collapsing waves:
- `create_waves_greedy()` - Only creates 1 wave
- `apply_monotonic_routing()` - Merges waves
- `calculate_wave_distances()` - Loses waves

**Check:** Compare DEBUG logs at each step.

### C. Data Structure Issue
**Hypothesis:** The wave dictionary is being overwritten somewhere

**Check:** Track wave IDs through the pipeline to see where they disappear.

## Expected Findings

### Scenario 1: ILS is the culprit
```
BEFORE ILS:   B2B_MULTI: 63 waves [1, 2, 3, ..., 63]
AFTER ILS:    B2B_MULTI: 1 wave [1]  ← PROBLEM!
```

**Fix:** ILSOptimizer.optimize() should return all waves, not just one.

### Scenario 2: Wave planning creates only 1 wave
```
After create_waves_greedy:        B2B_MULTI: 1 wave
After apply_monotonic_routing:    B2B_MULTI: 1 wave
```

**Fix:** Check constraints or algorithm logic in wave planning service.

### Scenario 3: Data loss in UI
```
WavePlanningService: B2B_MULTI: 63 waves
Results Tab:         B2B_MULTI: 1 wave  ← PROBLEM!
```

**Fix:** Check data copying/assignment in wave_page.py.

## Next Steps After Debugging

1. **Collect all DEBUG output** from a single wave planning run
2. **Identify where wave count drops** from 63 to 1
3. **Examine the specific code** that causes the drop
4. **Verify the fix** with another test run

## Files Modified

1. `/home/mateusz-labecki/programowanie/picker_optimization/src/liewood_wave_optimizer/wave_planning/wave_planning_service.py`
   - Added 3 debug print statements in plan_waves()
   - Added detailed logging in plan_all_waves()

2. `/home/mateusz-labecki/programowanie/picker_optimization/app/ui/pages/wave_page.py`
   - Added 4 debug sections with detailed wave count logging
   - Added ILS before/after logging

## Comparison with Streamlit Version

Check if Streamlit version has special handling for B2B_MULTI that we're missing:
- File: `app/ui/tabs/wave_planning_tab.py` lines 432-477
- Look for category-specific filtering or constraints
- Check if B2B vs B2C have different optimization paths

## Clean Up After Debug

Once the issue is found and fixed, remove all DEBUG print statements by searching for:
```bash
grep -n "DEBUG:" wave_page.py
grep -n "DEBUG:" wave_planning_service.py
```

Replace with proper logger.debug() calls if needed for future debugging.
