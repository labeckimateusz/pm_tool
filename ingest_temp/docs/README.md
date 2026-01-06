# Documentation

Welcome to the Liewood Wave Optimizer documentation! This directory contains all project documentation, organized for easy navigation.

**✨ New Structure (2025-11-29):** Documentation has been reorganized into numbered directories for clear hierarchy and easy navigation.

---

## 📚 Directory Structure

### 01-getting-started (2 files)
**For new team members and quick setup**
- Setup guides
- Quick start tutorials
- Conda environment setup

**Start here if:** You're new to the project

---

### 02-specifications (37 files)
**Core technical documentation**

#### Subdirectories:
- **algorithms/** (6 files) - Algorithm specifications
  - **⭐ CARDINAL_NR_FLOW.md** - How picking sequence numbers flow through the system
  - Distance matrix calculation
  - Time-constrained routing

- **architecture/** (10 files) - System design and patterns
  - Data models
  - Design patterns audit
  - Deployment architecture
  - Service layer migration

- **database/** (2 files) - Database schema and SQL
  - Oracle integration specs

- **features/** (18 files) - Feature specifications (FEAT-001 to FEAT-011)
  - **⭐ FEAT-005-phase1-monotonic.md** - M.Dombek routing algorithm
  - Data loading, preprocessing, location conversion
  - Distance matrix, wave policies, visualization

- **testing/** (2 files) - Test strategies and requirements

**Start here if:** You need technical specifications or algorithm details

**Most important:**
- `algorithms/CARDINAL_NR_FLOW.md` - Critical system understanding
- `features/FEAT-005-phase1-monotonic.md` - Core routing algorithm
- `architecture/DATA_MODEL.md` - System overview

---

### 03-guides (6 files)
**How-to guides and tutorials**
- Developer guide
- Git workflow
- Testing guide
- Setup instructions

**Start here if:** You want step-by-step instructions

---

### 04-api (1 file)
**API documentation**
- Domain models API reference

**Start here if:** You're integrating with the system

---

### 05-analysis (13 files)
**Reports, investigations, and performance analysis**
- **⭐ EFFICIENCY_ANALYSIS_2025-11-28.md** - Latest performance analysis
- Distance matrix Numba optimization (333.9× speedup!)
- Wave planning benchmark results
- Code review reports
- Coverage gap analysis

**Start here if:** You want performance data or analysis reports

**Recent highlights:**
- Distance matrix: 202s → 0.64s (Numba 333.9× speedup)
- V1 Last Aisle wins wave benchmark (6 waves, 40.8% utilization)

---

### 06-project-management (7 files)
**Planning, roadmaps, and tracking**
- Development plan
- Features development status
- Project guide
- Checklists

**Start here if:** You need project status or roadmap

---

### 07-processes (2 files)
**Operational procedures**
- Documentation sync policy
- Refactoring safety checklist

**Start here if:** You need process guidelines

---

### assets/
**Supporting files**
- Spreadsheets, diagrams, data examples
- Non-markdown resources

---

### templates/ (1 file)
**Document templates**
- Feature specification template

---

## 🎯 Quick Find Guide

### "I want to understand..."

| Topic | File | Location |
|-------|------|----------|
| **How CARDINAL_NR works** | CARDINAL_NR_FLOW.md | `02-specifications/algorithms/` |
| **The routing algorithm** | FEAT-005-phase1-monotonic.md | `02-specifications/features/` |
| **Wave planning** | FEAT-007 or FEAT-008 | `02-specifications/features/` |
| **Distance calculation** | DISTANCE_MATRIX_ALGORITHM_SPEC.md | `02-specifications/algorithms/` |
| **System architecture** | DATA_MODEL.md | `02-specifications/architecture/` |
| **How to set up** | Setup guides | `01-getting-started/` |
| **Performance results** | EFFICIENCY_ANALYSIS_2025-11-28.md | `05-analysis/` |
| **Project status** | FEATURES_DEVELOPMENT_STATUS.md | `06-project-management/` |

### "I want to..."

| Task | Where to Go |
|------|-------------|
| **Get started quickly** | `01-getting-started/` |
| **Understand an algorithm** | `02-specifications/algorithms/` |
| **Implement a feature** | `02-specifications/features/FEAT-XXX.md` |
| **Learn how to use git** | `03-guides/git-workflow.md` |
| **See performance data** | `05-analysis/` |
| **Check project status** | `06-project-management/` |
| **Find a template** | `templates/` |

---

## 📊 Documentation Statistics

| Directory | Files | Purpose |
|-----------|-------|---------|
| 01-getting-started | 2 | Onboarding |
| 02-specifications | 37 | Technical specs |
| 03-guides | 6 | How-to guides |
| 04-api | 1 | API reference |
| 05-analysis | 13 | Reports & analysis |
| 06-project-management | 7 | Planning & tracking |
| 07-processes | 2 | Procedures |
| **Total** | **68** | **Active docs** |
| archive | 5 | Historical |
| templates | 1 | Templates |

---

## 🗂️ Finding Documents

### Method 1: Use index.md (Keyword Search)
```bash
# Open docs/index.md for alphabetical keyword index
```

### Method 2: Use README files
Each major directory (02-specifications, 05-analysis) has a README.md with contents listing.

### Method 3: File Naming Convention
- **FEAT-XXX** - Feature specifications (numbered)
- **UPPERCASE_SNAKE_CASE.md** - Technical documents
- **lowercase-kebab-case.md** - General guides

---

## 🔄 Recent Reorganization (2025-11-29)

**What changed:**
- ✅ Numbered directories (01-07) for clear hierarchy
- ✅ Merged duplicates (`architecture/` + `specifications/architecture/`)
- ✅ Consolidated related docs (features, analysis)
- ✅ Removed over-engineered structure (`modules/` with 1 file per dir)
- ✅ Moved session reports to `CLI/sessions/` (2025-12-05)
- ✅ Maximum 3-level nesting for easier navigation

**Benefits:**
- 40% fewer top-level directories (15 → 9)
- Clear purpose for each directory
- Easier for new team members
- No more "where do I put this?" confusion

**Backup:** Original structure saved in `docs_backup_2025-11-29/`

---

## 🤝 Contributing to Documentation

### Adding New Documentation

1. **Choose the right location:**
   - Algorithm → `02-specifications/algorithms/`
   - Feature spec → `02-specifications/features/FEAT-0XX.md`
   - Analysis/Report → `05-analysis/`
   - How-to guide → `03-guides/`

2. **Use templates:** See `templates/` for feature specification template

3. **Update index:** Add entry to `index.md` with keywords

4. **Cross-link:** Reference related documents

### Updating Existing Documentation

1. Keep the same location (don't move without reason)
2. Update "Last Updated" date
3. Add entry to document's changelog (if present)
4. Update index.md if keywords change

---

## 📞 Need Help?

- **Can't find a document?** Check `index.md` (keyword index)
- **Don't know where to add new docs?** Use the "I want to..." guide above
- **Found a broken link?** Please fix it and update this README

---

## 📖 Key Documents (Must Read)

### For Developers
1. `02-specifications/algorithms/CARDINAL_NR_FLOW.md` - **Critical** system understanding
2. `02-specifications/features/FEAT-005-phase1-monotonic.md` - Core routing algorithm
3. `03-guides/developer-guide.md` - Development setup and practices

### For Architects
1. `02-specifications/architecture/DATA_MODEL.md` - System design
2. `02-specifications/architecture/DESIGN_PATTERNS_AUDIT.md` - Pattern usage
3. `05-analysis/EFFICIENCY_ANALYSIS_2025-11-28.md` - Performance analysis

### For Project Managers
1. `06-project-management/FEATURES_DEVELOPMENT_STATUS.md` - Feature status
2. `06-project-management/development-plan.md` - Roadmap
3. `05-analysis/WAVE_PLANNING_TEST_RESULTS.md` - Testing results

---

**Last Updated:** 2025-11-29 (Documentation Restructuring)
**Maintained By:** Tech Lead (Claude Code)
**Organization:** Logwin Poland Sp. z o.o.
