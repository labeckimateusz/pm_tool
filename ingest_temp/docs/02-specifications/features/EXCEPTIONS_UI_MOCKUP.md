# Exceptions Management UI Mockup

## validation_ui.py - New Tab: "Location Exceptions"

```
┌──────────────────────────────────────────────────────────────────────────┐
│  Location Conversion Validator                                          │
├──────────────────────────────────────────────────────────────────────────┤
│                                                                           │
│  [Tab 1: Conversion] [Tab 2: Location Exceptions] ← NEW TAB             │
│                                                                           │
├──────────────────────────────────────────────────────────────────────────┤
│                                                                           │
│  🚫 Location Exceptions Management                                       │
│  ══════════════════════════════════════════════════════════════════════  │
│                                                                           │
│  Current Exceptions: 0 blocked locations                                 │
│  Config File: config/location_exceptions.yaml                            │
│                                                                           │
│  ┌────────────────────────────────────────────────────────────────────┐ │
│  │ ➕ Add New Exception                                               │ │
│  ├────────────────────────────────────────────────────────────────────┤ │
│  │                                                                     │ │
│  │  Row Number:     [3          ]  ← Select row (3-22)                │ │
│  │  Distance (cm):  [180        ]  ← Distance from row start in cm    │ │
│  │  Width (cm):     [45         ]  ← Location width                   │ │
│  │  Exception Type: [Hydrant ▼  ]  ← Dropdown menu                    │ │
│  │                   - Hydrant                                         │ │
│  │                   - Maintenance                                     │ │
│  │                   - Reserved                                        │ │
│  │                   - Damaged                                         │ │
│  │  Reason:         [Fire safety equipment________________]            │ │
│  │  Status:         [Permanent ▼ ]  ← Permanent / Temporary           │ │
│  │                                                                     │ │
│  │  [➕ Add Exception]  [🔄 Reload from YAML]                         │ │
│  │                                                                     │ │
│  └────────────────────────────────────────────────────────────────────┘ │
│                                                                           │
│  ┌────────────────────────────────────────────────────────────────────┐ │
│  │ 📋 Current Exceptions (Editable Table)                            │ │
│  ├────────────────────────────────────────────────────────────────────┤ │
│  │                                                                     │ │
│  │  Row | Distance(cm) | Width | Type        | Reason         | Status│ │
│  │  ────┼──────────────┼───────┼─────────────┼────────────────┼──────│ │
│  │   3  |   180        |  45   | Hydrant     | Fire equipment | Perm │ │
│  │   3  |   520        |  45   | Maintenance | Repair needed  | Temp │ │
│  │  17  |   340        |  80   | Reserved    | Special proj.  | Temp │ │
│  │                                                                     │ │
│  │  [✏️ Edit Selected]  [🗑️ Delete Selected]                         │ │
│  │                                                                     │ │
│  └────────────────────────────────────────────────────────────────────┘ │
│                                                                           │
│  ┌────────────────────────────────────────────────────────────────────┐ │
│  │ 💾 Save & Export                                                   │ │
│  ├────────────────────────────────────────────────────────────────────┤ │
│  │                                                                     │ │
│  │  [💾 Save to YAML]  [📥 Import CSV]  [📤 Export CSV]              │ │
│  │                                                                     │ │
│  │  CSV Format:                                                        │ │
│  │  row,distance_cm,width_cm,exception_type,reason,status             │ │
│  │  3,180,45,hydrant,Fire safety equipment,permanent                  │ │
│  │                                                                     │ │
│  └────────────────────────────────────────────────────────────────────┘ │
│                                                                           │
│  ┌────────────────────────────────────────────────────────────────────┐ │
│  │ 🔍 Preview Impact on Conversion                                    │ │
│  ├────────────────────────────────────────────────────────────────────┤ │
│  │                                                                     │ │
│  │  Row 3: 28 modules → 3 blocked locations                           │ │
│  │  Row 17: 42 modules → 1 blocked location                           │ │
│  │                                                                     │ │
│  │  [🔄 Run Conversion with Exceptions]                               │ │
│  │                                                                     │ │
│  │  Results Preview:                                                   │ │
│  │  ┌──────────────────────────────────────────────────────────────┐ │ │
│  │  │ SP_NR           | MODULE | CENTER_CM | STATUS            | ... │ │ │
│  │  ├──────────────────────────────────────────────────────────────┤ │ │
│  │  │ WW1-03-A0-010   | MOD2   | 90        | ✅ AVAILABLE      | ... │ │ │
│  │  │ WW1-03-A0-012   | MOD3   | 180       | 🚫 BLOCKED_HYDRANT│ ... │ │ │
│  │  │ WW1-03-A0-013   | MOD4   | 225       | ✅ AVAILABLE      | ... │ │ │
│  │  └──────────────────────────────────────────────────────────────┘ │ │
│  │                                                                     │ │
│  └────────────────────────────────────────────────────────────────────┘ │
│                                                                           │
└───────────────────────────────────────────────────────────────────────────┘
```

## Tab 1: Conversion (Updated)

When you run conversion on Tab 1, blocked locations will now appear with special STATUS:

```
┌──────────────────────────────────────────────────────────────────────────┐
│  Results Table (after conversion)                                        │
├──────────────────────────────────────────────────────────────────────────┤
│                                                                           │
│  Showing: Row 3, 166 locations                                           │
│  ✅ 163 Available  🚫 3 Blocked                                          │
│                                                                           │
│  SP_NR          | MODULE_NR | CENTER_CM | STATUS            | PAIR_ID    │
│  ───────────────┼───────────┼───────────┼───────────────────┼───────────│
│  WW1-03-A0-000  | 1         | 35        | ✅ AVAILABLE      | 000+001   │
│  WW1-03-A0-001  | 1         | 35        | ✅ AVAILABLE      | 000+001   │
│  WW1-03-A0-010  | 2         | 90        | ✅ AVAILABLE      | 010+011   │
│  WW1-03-A0-012  | 3         | 180       | 🚫 BLOCKED_HYDRANT| -         │
│  WW1-03-A0-013  | 4         | 225       | ✅ AVAILABLE      | -         │
│  WW1-03-A0-032  | 10        | 520       | 🚫 BLOCKED_MAINT  | -         │
│  ...                                                                      │
│                                                                           │
│  [📤 Export All] [📊 Show Statistics] [🗺️ Visualize on Map]            │
│                                                                           │
└───────────────────────────────────────────────────────────────────────────┘
```

## Key Features:

### 1. **Distance-Based Input**
   - Users measure distance from row start in warehouse
   - Enter physical distance in cm (e.g., 180cm)
   - System maps to nearest location during conversion

### 2. **Exception Types**
   - 🔥 Hydrant (permanent fire safety equipment)
   - 🔧 Maintenance (temporary repair/damage)
   - 📦 Reserved (special projects/future use)
   - ⚠️ Damaged (unsafe for storage)

### 3. **Visual Feedback**
   - Blocked locations shown with 🚫 icon
   - Status column: `BLOCKED_HYDRANT`, `BLOCKED_MAINTENANCE`, etc.
   - Statistics: X Available, Y Blocked
   - Preview impact before saving

### 4. **YAML Integration**
   - Auto-loads from `config/location_exceptions.yaml`
   - Save button updates YAML file
   - Manual YAML editing supported (reload button)

### 5. **CSV Import/Export**
   - Bulk import blocked locations from CSV
   - Export for warehouse team review
   - Template provided in UI

### 6. **Validation**
   - Check for duplicate exceptions
   - Validate distance_cm is within row bounds
   - Warn if distance doesn't match any location

## Implementation Status:

✅ **Backend (converter.py)**:
- [x] Load exceptions from YAML
- [x] Map blocked locations by (row, distance)
- [ ] Apply blocking during conversion
- [ ] Mark STATUS as BLOCKED_TYPE

🚧 **UI (validation_ui.py)**:
- [ ] Add "Location Exceptions" tab
- [ ] Exception form (add/edit/delete)
- [ ] Editable exceptions table
- [ ] CSV import/export
- [ ] Preview conversion with exceptions
- [ ] Save to YAML button

## Tomorrow's Testing Plan:

1. **Walk Row 3 in warehouse**
2. **Record blocked locations**:
   - Measure distance from row start
   - Note type (hydrant/maintenance/etc.)
   - Take photos if needed
3. **Add to UI**:
   - Enter each blocked location
   - Run conversion
   - Validate results
4. **Verify distance matrix**:
   - Blocked locations appear in layout_main
   - But marked as unavailable

## Example Test Data for Row 3:

```yaml
location_exceptions:
  # Row 3 test exceptions (fill with actual warehouse data tomorrow)
  - row: 3
    distance_cm: 180
    exception_type: "hydrant"
    reason: "Fire safety hydrant - north wall"
    width_cm: 45
    status: "permanent"

  - row: 3
    distance_cm: 520
    exception_type: "maintenance"
    reason: "Damaged shelving - repair scheduled 2025-11-01"
    width_cm: 45
    expected_return: "2025-11-01"
    status: "temporary"
```

---

**Next Session: Implement UI and test with real warehouse data** 🏭
