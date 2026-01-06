# Location Exceptions - Quick Start Guide

**Created**: 2025-10-20
**Updated**: 2025-10-21
**For**: Adding blocked locations before warehouse validation

---

## 🚀 How to Add Exceptions NOW

### Step 1: Start the UI

```bash
cd /home/mateusz-labecki/programowanie/picker_optimization/liewood_wave_optimizer
streamlit run validation_ui.py --server.port=8502
```

### Step 2: Go to Tab 4

Click on **"🚫 Location Exceptions"** tab (4th tab)

---

## 📝 Adding Your First Exception

### Example: Add a hydrant location

1. **In the "➕ Add New Exception" form:**

   ```
   Location ID:     WW1-03-A0-042
   Exception Type:  hydrant
   ```

2. **Click "➕ Add Exception"**

3. **You'll see:** ✅ Added exception: WW1-03-A0-042 (hydrant)

4. **The exception appears in the table below**

---

## 💾 Saving Exceptions

### Save to File (IMPORTANT!)

After adding exceptions, click **"💾 Save to YAML"**

This saves to: `config/location_exceptions.yaml`

**Without saving, exceptions are only in memory and will be lost when you close the app!**

---

## 📋 Managing Exceptions

### View Current Exceptions

The **"📋 Current Exceptions"** table shows all blocked locations:

| Location ID    | Exception Type | Added Date |
|----------------|----------------|------------|
| WW1-03-A0-042  | hydrant       | 2025-10-21 |
| WW1-17-A-100   | blocked       | 2025-10-21 |

### Delete an Exception

1. Scroll to **"🗑️ Delete Exception"**
2. Select exception from dropdown
3. Click **"🗑️ Delete Selected"**
4. Click **"💾 Save to YAML"** to persist

---

## ⚠️ Important Rules

### One Exception Per Location

- Each location can only have **ONE** exception type
- **No conflicts allowed**: If WW1-03-A0-042 is marked as "hydrant", you cannot add it as "blocked"
- **To change type**: Delete the existing exception first, then add with new type

### System Validation

The system automatically prevents:
- ❌ Duplicate locations with same type
- ❌ Conflicting exception types on same location
- ❌ Invalid location ID formats

**Example error**:
```
❌ Conflict: Location WW1-03-A0-042 already marked as 'hydrant'.
Cannot add as 'blocked'. Delete existing exception first.
```

---

## 📤 Bulk Operations

### Export to CSV

1. Click **"📤 Export CSV"**
2. Downloads `location_exceptions.csv`
3. Share with team or edit in Excel

### Import from CSV

**IMPORTANT**: CSV must have **one location per row**!

1. Prepare CSV file:
   ```csv
   location_id,exception_type
   WW1-03-A0-042,hydrant
   WW1-17-A-100,blocked
   WW1-15-A-044,blocked
   ```

   **❌ WRONG - Multiple locations in one cell**:
   ```csv
   location_id,exception_type
   WW1-04-A-041,WW1-06-A-041,WW1-08-A-041,hydrant
   ```

   **✅ CORRECT - One location per row**:
   ```csv
   location_id,exception_type
   WW1-04-A-041,hydrant
   WW1-06-A-041,hydrant
   WW1-08-A-041,hydrant
   ```

2. Click **"📥 Import CSV"** in the UI
3. Select your CSV file
4. System will import and show success message
5. Click **"💾 Save to YAML"** to persist changes

---

## 🔍 Exception Types Reference

| Type    | When to Use                                   |
|---------|-----------------------------------------------|
| hydrant | Fire safety equipment (permanent)             |
| blocked | Any other blocked location (damage, reserved, maintenance, etc.) |

**Note**: Simplified to 2 types for easier management. Use "reason" can be tracked externally if needed.

---

## 📂 Location ID Format

### Format
```
WW{warehouse}-{row}-{level}-{place}
```

### Examples
- `WW1-15-A-044` (Warehouse 1, Row 15, Level A, Place 044)
- `WW1-03-A0-042` (Warehouse 1, Row 3, Level A0, Place 042)
- `WW1-22-A-081` (Warehouse 1, Row 22, Level A, Place 081)

### Where to Find Location IDs
- WMS system export
- Excel file: `qprod3.xlsx` → Column `SP_NR`
- Physical labels on warehouse shelves

---

## ✅ Quick Test

### Add a Test Exception

Let's add a test exception to make sure everything works:

1. Start UI: `streamlit run validation_ui.py --server.port=8502`
2. Go to Tab 4: **🚫 Location Exceptions**
3. Add test exception:
   - Location ID: `WW1-03-A0-001`
   - Type: `blocked`
4. Click **"➕ Add Exception"**
5. See it appear in the table
6. Click **"💾 Save to YAML"**
7. Click **"🔄 Reload from YAML"** to verify it persists
8. Delete it: Select from dropdown → **"🗑️ Delete Selected"**
9. Save again

**If all steps work → System is ready!** ✅

---

## 📂 File Location

Exceptions are saved to:
```
/home/mateusz-labecki/programowanie/picker_optimization/liewood_wave_optimizer/config/location_exceptions.yaml
```

You can also edit this file directly with a text editor:
```bash
nano config/location_exceptions.yaml
```

**Example YAML structure:**
```yaml
location_exceptions:
- location_id: WW1-03-A0-042
  exception_type: hydrant
  added_date: '2025-10-21'
- location_id: WW1-17-A-100
  exception_type: blocked
  added_date: '2025-10-21'
```

---

## 🚨 Important Notes

### Must Save!
- Adding exceptions only updates memory
- Must click **"💾 Save to YAML"** to persist
- Check the file exists after saving

### No Duplicates or Conflicts
- System prevents duplicate locations
- System prevents conflicting exception types
- If you try to add existing exception → error message
- Delete old one first, then add new one

### Location ID Validation
- Must match format: `WW\d+-\d+-[A-Z]\d*-\d+`
- Invalid formats are rejected immediately

### CSV Import Format
- **CRITICAL**: One location per row in CSV file
- Each row = one exception entry
- Do NOT put multiple location IDs in one cell/row
- Comma-separated location IDs in one row will be treated as a single (invalid) location ID
- After import, click **"💾 Save to YAML"** to persist

---

## 🔄 Integration with Conversion

### Current Status

✅ Exceptions UI working
✅ Save/load from YAML working
✅ Validation and conflict detection
⏳ Conversion integration (in progress)

### How It Works in Conversion

When conversion runs:
1. Converter loads exceptions from `location_exceptions.yaml`
2. During conversion, blocked locations are marked with STATUS
3. Results show: `BLOCKED_HYDRANT` or `BLOCKED`
4. Blocked locations included in distance matrix but flagged as unavailable
5. Wave optimization will never assign goods to blocked locations

---

## 📞 If Something Goes Wrong

### UI won't start
```bash
# Check if port is already in use
lsof -i :8502
# Kill existing process if needed
kill -9 <PID>
```

### Can't save to YAML
```bash
# Check file permissions
ls -la config/location_exceptions.yaml
# Make writable if needed
chmod 664 config/location_exceptions.yaml
```

### Exceptions not loading
```bash
# Validate YAML syntax
python3 -c "import yaml; yaml.safe_load(open('config/location_exceptions.yaml'))"
```

### Reset Everything
```bash
# Backup current file
cp config/location_exceptions.yaml config/location_exceptions.yaml.backup
# Reset to empty
cat > config/location_exceptions.yaml << 'EOF'
location_exceptions: []
EOF
```

---

## 📸 UI Screenshot Reference

```
┌─────────────────────────────────────────────────┐
│ 🚫 Location Exceptions Management              │
├─────────────────────────────────────────────────┤
│ 📊 Current Exceptions: 2 blocked locations     │
│                                [🔄 Reload]      │
├─────────────────────────────────────────────────┤
│ ➕ Add New Exception                            │
│ ┌───────────────────────────────────────────┐  │
│ │ Location ID: [WW1-15-A-044            ]  │  │
│ │ Type: [hydrant ▼]                         │  │
│ │ [➕ Add Exception]                        │  │
│ └───────────────────────────────────────────┘  │
│                                                 │
│ 📋 Current Exceptions                          │
│ ┌───────────────────────────────────────────┐  │
│ │ Location ID  │ Type    │ Added Date     │  │
│ │ WW1-03-A0-042│ hydrant │ 2025-10-21     │  │
│ │ WW1-17-A-100 │ blocked │ 2025-10-21     │  │
│ └───────────────────────────────────────────┘  │
│                                                 │
│ 🗑️ Delete Exception                            │
│ Select: [WW1-03-A0-042 - hydrant ▼]           │
│ [🗑️ Delete Selected]                           │
│                                                 │
│ 💾 Save & Export                               │
│ [💾 Save] [📤 Export CSV] [📥 Import CSV]     │
└─────────────────────────────────────────────────┘
```

---

## ✨ Tips & Tricks

1. **Get location IDs from WMS export** - More accurate than manual entry
2. **Use hydrant for permanent blocks** - Fire safety equipment
3. **Use blocked for everything else** - Damage, reserved, maintenance
4. **Export CSV before warehouse visit** - Print and bring with you
5. **Take photos** - Match photos to location IDs for reference
6. **One exception per location** - Keep it simple and clear

---

## 🎯 Ready to Use!

**You can now add exceptions before your warehouse visit!**

Commands to get started:
```bash
cd /home/mateusz-labecki/programowanie/picker_optimization/liewood_wave_optimizer
streamlit run validation_ui.py --server.port=8502
# Open browser to http://localhost:8502
# Go to Tab 4: 🚫 Location Exceptions
# Start adding exceptions!
```

---

**Good luck!** 🚀

See `TOMORROW_TESTING_PLAN.md` for warehouse walkthrough details.
