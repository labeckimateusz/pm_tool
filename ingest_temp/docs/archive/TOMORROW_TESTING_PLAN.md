# Tomorrow's Testing Plan - Location Exceptions Feature

**Date**: 2025-10-21 (Tomorrow)
**Task**: Physical validation of Row 3 with blocked locations
**Project**: Liewood Wave Optimizer - Location Exceptions

---

## 🎯 Objective

Test the new location exceptions system by:
1. Walking through warehouse Row 3
2. Identifying and documenting blocked locations
3. Adding exceptions to the system
4. Validating conversion results

---

## 📋 Preparation Checklist

### Before Going to Warehouse

- [ ] **Bring measuring tape** (or laser distance meter)
- [ ] **Bring tablet/phone** for notes and photos
- [ ] **Print this checklist**
- [ ] **Review Row 3 current layout**:
  ```bash
  cd /home/mateusz-labecki/programowanie/picker_optimization/liewood_wave_optimizer
  python3 show_row3_modules.py
  ```

### Current Row 3 Stats (Baseline)
- 166 A0 locations
- 28 modules
- 12 cardboard pairs (MOD1-MOD4)
- 71 half-pallet pairs (MOD5-MOD28)

---

## 🏭 Warehouse Walkthrough Procedure

### Step 1: Locate Row 3 Start
- Find Row 3 (WW1-03)
- Identify starting point (0cm - usually at rack leg)
- Mark or note the starting reference point

### Step 2: Walk Along Row 3
For each blocked location encountered:

1. **Identify Type**:
   - 🔥 Hydrant (fire safety equipment)
   - 🔧 Maintenance area (damaged/under repair)
   - 📦 Reserved space (special project)
   - ⚠️ Other (describe)

2. **Measure Distance**:
   - From row start (0cm) to CENTER of blocked location
   - Record in centimeters (cm)
   - Example: "Hydrant at 180cm from start"

3. **Measure Width**:
   - Width of blocked area in cm
   - Typical: 45cm (single location) or 80cm (double)

4. **Take Photo** (optional but helpful):
   - Photo of blocked location
   - Include distance measurement if possible

5. **Record Details**:
   Use the template below ↓

---

## 📝 Data Collection Template

Fill this out for each blocked location:

```
Blocked Location #1:
-------------------
Row Number: 3
Distance from start (cm): _______
Width (cm): _______
Type: [ ] Hydrant  [ ] Maintenance  [ ] Reserved  [ ] Damaged
Reason/Description: _________________________________
Permanent/Temporary: ________________________________
Photo filename (if taken): __________________________

Blocked Location #2:
-------------------
Row Number: 3
Distance from start (cm): _______
Width (cm): _______
Type: [ ] Hydrant  [ ] Maintenance  [ ] Reserved  [ ] Damaged
Reason/Description: _________________________________
Permanent/Temporary: ________________________________
Photo filename (if taken): __________________________

... (repeat for each blocked location found)
```

---

## 💻 Adding Exceptions to System

### Step 3: Return to Office and Add Data

1. **Open exceptions config file**:
   ```bash
   cd /home/mateusz-labecki/programowanie/picker_optimization/liewood_wave_optimizer
   nano config/location_exceptions.yaml
   ```

2. **Add each blocked location** (example):
   ```yaml
   location_exceptions:
     - row: 3
       distance_cm: 180
       exception_type: "hydrant"
       reason: "Fire safety equipment - north wall"
       width_cm: 45
       added_date: "2025-10-21"
       status: "permanent"

     - row: 3
       distance_cm: 520
       exception_type: "maintenance"
       reason: "Damaged shelving - repair scheduled"
       width_cm: 45
       added_date: "2025-10-21"
       expected_return: "2025-11-01"
       status: "temporary"
   ```

3. **Save file** (Ctrl+O, Enter, Ctrl+X in nano)

---

## 🧪 Testing Conversion with Exceptions

### Step 4: Run Conversion and Validate

1. **Start validation UI**:
   ```bash
   streamlit run validation_ui.py --server.port=8502
   ```

2. **Upload test data**:
   - File: `test_data/Plik testowy - miejsca zbiorkowe qprod3.xls`
   - Filter: Row 3

3. **Run conversion** (Tab 1):
   - Click "🔄 Convert to layout_main"
   - Check results table

4. **Verify blocked locations appear**:
   - Look for STATUS column with BLOCKED_HYDRANT, BLOCKED_MAINTENANCE, etc.
   - Verify distances match what you measured
   - Check that blocked locations are included in module count

5. **Export results**:
   - Click "📤 Export to CSV"
   - Save as: `row3_with_exceptions_2025-10-21.csv`
   - Review in Excel/LibreOffice

---

## ✅ Validation Checklist

After running conversion, verify:

- [ ] **Blocked locations appear in results**
  - STATUS column shows BLOCKED_TYPE
  - Distance (CENTER_CM) matches warehouse measurement ±10cm

- [ ] **Module numbering is correct**
  - Blocked locations assigned to modules
  - Module count includes blocked locations

- [ ] **Conversion statistics updated**:
  - Shows X available + Y blocked locations
  - Total = 166 (same as before)

- [ ] **Distance matrix ready**:
  - Blocked locations included
  - Can be used for route optimization

---

## 📊 Expected Results

### Before Exceptions:
```
Row 3: 166 locations, 28 modules, all AVAILABLE
```

### After Exceptions (example with 3 blocked):
```
Row 3: 166 locations, 28 modules
├─ 163 AVAILABLE
└─ 3 BLOCKED (2 hydrants, 1 maintenance)
```

### Conversion Output Example:
```
SP_NR          | MODULE_NR | CENTER_CM | STATUS            | REASON
───────────────┼───────────┼───────────┼───────────────────┼────────────
WW1-03-A0-010  | 2         | 90        | ✅ AVAILABLE      | -
WW1-03-A0-012  | 3         | 180       | 🚫 BLOCKED_HYDRANT| Fire equipment
WW1-03-A0-013  | 4         | 225       | ✅ AVAILABLE      | -
```

---

## 🐛 Troubleshooting

### Issue: Distance doesn't match any location

**Possible causes**:
- Measured distance is between two locations
- Location numbering has gaps

**Solution**:
- Round distance to nearest location
- Check `show_row3_a0.py` output for actual location positions

### Issue: Too many/too few blocked locations

**Possible causes**:
- Some blocked areas span multiple locations
- Temporary blocked areas not documented

**Solution**:
- Document each physical location separately
- Ask warehouse team for confirmation

### Issue: Conversion fails after adding exceptions

**Possible causes**:
- YAML syntax error
- Invalid row number or distance

**Solution**:
- Check YAML file for typos
- Run: `python3 -c "import yaml; yaml.safe_load(open('config/location_exceptions.yaml'))"`

---

## 📸 Photo Guidelines (Optional)

If taking photos:
1. **Wide shot**: Entire Row 3 view
2. **Close-up**: Each blocked location
3. **Measurement**: Distance measurement visible
4. **Label**: Include row number sign in photo

Save photos to:
```
/home/mateusz-labecki/programowanie/picker_optimization/warehouse_photos/row3_2025-10-21/
```

---

## 📝 Post-Testing Report

After completing testing, document:

1. **Number of blocked locations found**: _______
2. **Exception types breakdown**:
   - Hydrants: _______
   - Maintenance: _______
   - Reserved: _______
   - Other: _______

3. **Conversion success**: [ ] YES [ ] NO
4. **Issues encountered**: _______________________________________
5. **Follow-up needed**: ________________________________________

---

## 🚀 Next Steps After Validation

Once Row 3 is validated with exceptions:

1. [ ] **Validate other rows** (20, 27, 28)
2. [ ] **Implement UI Tab 2** (exceptions management interface)
3. [ ] **Add CSV import/export** for bulk exception loading
4. [ ] **Create distance matrix** with blocked locations included
5. [ ] **Document for warehouse team**

---

## 📞 Contacts (If Issues Arise)

- **Senior Developer**: Arkadiusz Sobczyk
- **Oracle DB Questions**: (see ORACLE_DB_SETUP_CHECKLIST.md)
- **Warehouse Ops**: _____________________________ (fill in)

---

## 🔄 Restore Point

If anything breaks during testing:

```bash
# Restore validation_ui.py backup
cp validation_ui.py.backup validation_ui.py

# Revert to previous git commit
git reset --hard dd1a3c3

# Clear exceptions config
> config/location_exceptions.yaml
```

---

**Good luck with the warehouse walkthrough tomorrow!** 🏭📏

**Remember**: The goal is to validate the concept, not to be perfect.
Even 1-2 blocked locations will prove the system works!

---

**Document Created**: 2025-10-20
**For Use**: 2025-10-21 (Tomorrow)
**Status**: Ready for field testing
