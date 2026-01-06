# Half-Pallet Configuration Analysis

**Date**: 2025-11-19
**Issue**: Incorrect half-pallet pairing assumptions in configuration

---

## Current Configuration (INCORRECT ❌)

**File**: `config/sp_class_config.yaml` (Lines 40-58)

```yaml
- name: "LIE ZBIORKA POLOWKOWE"
  width_cm: 45              # ❌ WRONG - assumes half-width
  width_cm_pair: 80         # Used in pairing logic
  places_per_module: 6      # 6 half-pallets = 3 pairs per module
  type: "half_pallet"
  height_cm: 150           # ✅ CORRECT - shorter than full pallets

  pairing: true            # ❌ WRONG - half-pallets are NOT paired
  pairing_rule: "even+odd" # ❌ WRONG - no pairing needed
  stacking: false

  levels_allowed: ["A0", "A1", "A2", "A3", "A4", "B0", "B1", ...]

  description: "Half-pallet picking locations. PAIRING: Always even+odd
                (2 half-pallets on 1 pallet base = 80cm). ..."
```

---

## Actual Physical Reality (User Clarification) ✅

**From User:**
> "Half pallet is same width as full pallet and the only difference it is shorter
> let us say 1.3 m instead of 1.8 m. It can be A or A0 or A1 etc. It is not paired."

### Correct Specifications:

| Property | Full Pallet | Half-Pallet | Current Config | Should Be |
|----------|-------------|-------------|----------------|-----------|
| **Width** | 80cm | 80cm | 45cm ❌ | 80cm ✅ |
| **Height** | ~1.8m (195cm) | ~1.3m (150cm) | 150cm ✅ | 150cm ✅ |
| **Pairing** | No | No | true ❌ | false ✅ |
| **Levels** | A, B, C, D, E | A, A0-A4, B, B0-B4... | A0-A4... ✅ | All levels ✅ |
| **Places/Module** | 3 (3×80cm=240cm) | 3 (3×80cm=240cm) | 6 (wrong) ❌ | 3 ✅ |

---

## Why "Half-Pallet"?

**The name refers to HEIGHT, not WIDTH:**
- ✅ Half the HEIGHT (1.3m vs 1.8m)
- ❌ NOT half the width (still 80cm europallet base)

**Physical layout:**
```
FULL PALLET:              HALF-PALLET:
┌────────────┐            ┌────────────┐
│            │            │            │
│   80 cm    │            │   80 cm    │
│            │            │            │
│   1.8m     │            │   1.3m     │
│   tall     │            │   tall     │
│            │            │            │
└────────────┘            └────────────┘
```

---

## Configuration Assumptions vs. Reality

### Current Assumption (INCORRECT):
```
Half-pallet pairing (even+odd):
┌──────┬──────┐
│ 040  │ 041  │  = 80cm total (2 × 45cm)
├──────┼──────┤
│ 042  │ 043  │  = 80cm total
└──────┴──────┘
```

### Actual Reality:
```
Half-pallets (no pairing):
┌──────────────┐
│     040      │  = 80cm (individual location)
├──────────────┤
│     041      │  = 80cm (individual location)
├──────────────┤
│     042      │  = 80cm (individual location)
└──────────────┘
```

---

## Impact on Conversion Algorithm

### Current Logic (converters.py):

```python
# Lines 535, 806-810
"- POLOWKOWE (half-pallets): 2 half-pallets on 1 pallet base (updated 2025-10-23)"

result['IS_PAIRABLE'] = result.apply(
    lambda row: self._is_pairable_location(row['SP_NR'], row['NAME']),
    axis=1
)
```

**What happens:**
1. ✅ Algorithm correctly identifies half-pallets by storage class
2. ❌ **INCORRECTLY** marks them as pairable (IS_PAIRABLE=True)
3. ❌ **INCORRECTLY** tries to pair them (040+041, 042+043, etc.)
4. ❌ **INCORRECTLY** allocates 80cm for each PAIR instead of each LOCATION
5. ⚠️ May cause **OVERFLOW** or **INCORRECT MODULE ASSIGNMENTS**

---

## Row 3 Analysis (User's Concern)

**User statement:**
> "Check it out on row 3 data where we have a lot of them and we should end up
> somewhere at 084 or 085 places."

### Expected Behavior (with correct config):
- Row 3 has special max place: **085** (vs 082 for other rows)
- If half-pallets are 80cm each (not paired):
  - Module capacity: 260cm usable (280cm - 20cm rack legs)
  - 3 locations per module: 3 × 80cm = 240cm ✅
  - 28 modules × 3 places = 84 places
  - Special Row 3: Can fit 85 places

### Current Behavior (with pairing):
- If algorithm pairs half-pallets (040+041):
  - Would allocate 80cm per PAIR (2 locations)
  - Would fit 6 locations per module (3 pairs)
  - But this contradicts the 80cm individual width!
  - **Result: Configuration mismatch causes incorrect calculations**

---

## Test Case: Row 3 Half-Pallets

Let's verify with actual data. If Row 3 has half-pallets at levels A0, A1, A2, A3, A4:

### Scenario: 100 half-pallet locations on Row 3, Level A0

**Current (incorrect) pairing logic:**
```
Places 000-099 (100 locations)
Pairs: 000+001, 002+003, 004+005, ..., 098+099 (50 pairs)
Width: 50 pairs × 80cm/pair = 4000cm
Modules needed: 4000cm / 240cm ≈ 17 modules
```

**Correct (no pairing) logic:**
```
Places 000-099 (100 locations)
No pairs - each is 80cm
Width: 100 locations × 80cm = 8000cm
Modules needed: 8000cm / 240cm ≈ 34 modules
```

**2× difference!** The current pairing logic would cause massive overcrowding.

---

## Affected Code Files

### 1. Configuration: `sp_class_config.yaml`
- ❌ Line 43: `width_cm: 45` → should be `80`
- ❌ Line 44: `width_cm_pair: 80` → should be removed
- ❌ Line 45: `places_per_module: 6` → should be `3`
- ❌ Line 50: `pairing: true` → should be `false`
- ❌ Line 51: `pairing_rule: "even+odd"` → should be removed
- ✅ Line 52: `stacking: false` → OK (each level independent)
- ❌ Line 58: Description mentions pairing → should be corrected

### 2. Converter: `converters.py`
- ⚠️ Line 30, 535, 710, 806, 1193: Comments mention half-pallet pairing
- ✅ Line 528-547: `_is_pairable_location()` reads from config (will auto-fix when config corrected)
- ✅ Logic is config-driven, so changing config should fix behavior

### 3. Strategies: `location_strategies.py`
- ✅ Line 34, 226, 233: Mentions half-pallets as single locations (correct!)
- ✅ `SingleLocationStrategy` already handles non-paired locations
- ✅ Should work correctly once config fixed

---

## Recommended Fix

### Step 1: Update `sp_class_config.yaml`

```yaml
# CORRECTED CONFIGURATION
- name: "LIE ZBIORKA POLOWKOWE"
  width_cm: 80              # ✅ SAME WIDTH as full pallets
  places_per_module: 3      # ✅ 3 locations per module (same as pallets)
  type: "half_pallet"
  height_cm: 150           # ✅ Shorter height (1.3m vs 1.8m)

  # Pairing and stacking
  pairing: false            # ✅ NOT paired - individual locations
  stacking: false           # ✅ Each level independent

  # Allowed levels
  levels_allowed: ["A", "A0", "A1", "A2", "A3", "A4", "B", "B0", "B1", "B2", "B3", "B4", "C0", "C1", "C2", "D0", "D1", "E0", "E1"]
  levels_note: "Can exist at any rack level (A=ground, B/C/D/E=high racks) and any stacking position (0-4). Each level is independent."

  description: "Half-pallet picking locations. SAME WIDTH as full pallets (80cm), but SHORTER HEIGHT (1.3m vs 1.8m). NOT paired - each location is independent. Can exist at ground level (A, A0-A4) or high racks (B, C, D, E) with optional stacking notation."
```

### Step 2: Update Comments in `converters.py`

Update misleading comments:
- Line 30, 535, 710, 806, 1193: Remove references to half-pallet pairing
- Add note: "Half-pallet refers to HEIGHT (1.3m), not width (still 80cm)"

### Step 3: Test with Real Data

Use Row 3 data to validate:
1. Load actual half-pallet locations from test data
2. Run conversion algorithm
3. Verify place numbers reach 084-085 as expected
4. Check no overflow warnings
5. Verify modules calculated correctly

---

## Testing Strategy

### Before Fix:
```bash
# Check current behavior
grep "POLOWKOWE" data/test_data/*.xlsx  # Find half-pallet data
python tests/test_converters.py -k half  # Run half-pallet tests
# Expect: OVERFLOW warnings or incorrect module numbers
```

### After Fix:
```bash
# Re-run same tests
# Expect: No overflow, correct module assignments, place numbers to 084-085
```

---

## Questions for Validation

1. **Do half-pallets actually use 80cm width in the physical warehouse?**
   - User confirmed: YES ✅

2. **Are they ever physically paired (2 on one pallet base)?**
   - User confirmed: NO ❌

3. **Can they exist at both A and A0-A4 levels?**
   - User confirmed: YES ✅

4. **Row 3 special case: Does it go to place 085?**
   - User indicated: YES ✅

---

## Conclusion

**The current configuration is INCORRECT** and based on a misunderstanding of what "half-pallet" means.

### Key Issue:
- ❌ Config assumes "half" = half WIDTH (45cm)
- ✅ Reality: "half" = half HEIGHT (1.3m)
- ❌ Config assumes pairing required
- ✅ Reality: Individual locations, no pairing

### Impact:
- ⚠️ Current algorithm may create incorrect module assignments
- ⚠️ May cause artificial overflow warnings
- ⚠️ May incorrectly calculate place-to-module mappings
- ⚠️ May fail on Row 3 data with many half-pallets

### Fix:
- Change width from 45cm → 80cm
- Change pairing from true → false
- Change places_per_module from 6 → 3
- Update documentation and comments

---

**DO NOT CHANGE CODE YET** - User requested review only, changes after testing.
