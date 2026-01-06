# Documentation Index

**Quick reference index for finding documents by keyword or topic.**

> **Updated:** 2025-12-13 | [← PROJECT_INDEX.md](../PROJECT_INDEX.md) (LLM-optimized master)
> **Structure:** Numbered directories (01-07) + assets/templates
> **Total Active Docs:** 72 files

---

## 🚀 Quick Start

**New to the project?** → `01-getting-started/README.md`
**Need specs?** → `02-specifications/`
**Want guides?** → `03-guides/README.md`
**Looking for analysis?** → `05-analysis/README.md`

---

## Alphabetical Keyword Index

### A

**Agent Collaboration & Efficiency**
- Keywords: agent, persona, tech lead, code review, collaboration, workflow
- File: `05-analysis/agent_efficiency_proposal.md`
- Related: `.claude/AGENT_COLLABORATION_SYSTEM.md` (outside docs/)

**Algorithms**
- Keywords: algorithm, routing, wave planning, distance, optimization
- Directory: `02-specifications/algorithms/`
- Key Files:
  - ⭐ `CARDINAL_NR_FLOW.md` - **Must read:** Complete flow explanation
  - `DISTANCE_MATRIX_ALGORITHM_SPEC.md` - Distance calculation spec
  - `TIME_CONSTRAINED_ROUTING.md` - Time constraints

**Analysis & Reports**
- Keywords: analysis, report, investigation, performance, benchmark
- Directory: `05-analysis/`
- Recent:
  - `05-analysis/EFFICIENCY_ANALYSIS_2025-11-28.md` - Latest efficiency analysis
  - `05-analysis/DISTANCE_MATRIX_NUMBA_OPTIMIZATION.md` - 333.9× speedup!
  - `05-analysis/WAVE_PLANNING_TEST_RESULTS.md` - Algorithm benchmarks

**API Documentation**
- Keywords: api, interface, domain models, integration
- Directory: `04-api/`
- File: `04-api/README.md`

**Architecture**
- Keywords: architecture, design, system design, patterns, structure
- Directory: `02-specifications/architecture/`
- Key Files:
  - `DATA_MODEL.md` - Core data models and system design
  - `DESIGN_PATTERNS_AUDIT.md` - Design patterns used in codebase
  - `DEPLOYMENT.md` - Deployment architecture
  - `IT_REQUIREMENTS.md` / `IT_spec.md` - IT infrastructure
  - `SERVICE_LAYER_MIGRATION.md` - SOA migration guide

---

### C

**CARDINAL_NR (Picking Sequence Numbers)**
- Keywords: cardinal, cardinal_nr, picking sequence, monotonic, routing, WMS
- File: `02-specifications/algorithms/CARDINAL_NR_FLOW.md` ⭐ **CRITICAL**
- Related: `02-specifications/features/FEAT-005-phase1-monotonic.md`
- Note: Must be inherited from WMS, not calculated!

**Code Quality & Review**
- Keywords: code review, quality, coverage, gaps, audit
- Files:
  - `05-analysis/CODE_REVIEW_REPORT.md`
  - `05-analysis/COVERAGE_GAPS_ANALYSIS.md`

**Configuration Analysis**
- Keywords: configuration, half-pallet, row3, vertical levels
- Files:
  - `05-analysis/HALF_PALLET_CONFIG_ANALYSIS.md`
  - `05-analysis/ROW3_HALFPALLET_ANALYSIS.md`
  - `05-analysis/vertical_levels_analysis.md`

---

### D

**Database**
- Keywords: database, oracle, schema, SQL, integration
- Directory: `02-specifications/database/`
- Related Feature: `02-specifications/features/FEAT-011-oracle-integration.md`

**Data Model**
- Keywords: data model, schema, domain, entities, relationships
- File: `02-specifications/architecture/DATA_MODEL.md`

**Deployment**
- Keywords: deployment, production, infrastructure, docker
- File: `02-specifications/architecture/DEPLOYMENT.md`

**Design Patterns**
- Keywords: design patterns, singleton, builder, factory, facade, strategy
- File: `02-specifications/architecture/DESIGN_PATTERNS_AUDIT.md`
- Related: `.claude/DESIGN_PATTERNS_GUIDE.md` (outside docs/)

**Distance Matrix**
- Keywords: distance, matrix, metric, warehouse metric, aisle crossing, point_0
- Files:
  - `02-specifications/algorithms/DISTANCE_MATRIX_ALGORITHM_SPEC.md` - Spec
  - `02-specifications/algorithms/distance_matrix_calculation.md` - Original doc
  - `02-specifications/features/FEAT-004-distance-matrix.md` - Feature spec
  - `05-analysis/DISTANCE_MATRIX_NUMBA_OPTIMIZATION.md` - Performance (333.9× speedup!)

**Documentation**
- Keywords: documentation, audit, structure, organization
- File: `05-analysis/DOCUMENTATION_AUDIT_2025-11-22.md`

---

### E

**Efficiency Analysis**
- Keywords: efficiency, performance, optimization, benchmark, speed
- File: `05-analysis/EFFICIENCY_ANALYSIS_2025-11-28.md` ⭐ **Latest**

---

### F

**Features (Specifications)**
- Keywords: feature, specification, FEAT, requirements
- Directory: `02-specifications/features/`
- Files:
  - `FEAT-001-data-loading.md` - Data loading from Excel/Oracle
  - `FEAT-002-preprocessing.md` - Data preprocessing and validation
  - `FEAT-003-location-conversion.md` - SP_NR ↔ LAYOUT_MAIN conversion
  - `FEAT-004-distance-matrix.md` - Distance matrix generation
  - ⭐ `FEAT-005-phase1-monotonic.md` - **M.Dombek monotonic routing** (core algorithm)
  - `FEAT-006-phase2-vrp.md` - VRP optimization (Phase 2)
  - `FEAT-007-policy1-separate.md` - Wave policy 1 (separate B2C/B2B)
  - `FEAT-008-policy2-consolidated.md` - Wave policy 2 (consolidated)
  - `FEAT-009-visualization.md` - Warehouse visualization
  - `FEAT-010-streamlit-ui.md` - Streamlit UI
  - `FEAT-011-oracle-integration.md` - Oracle database integration
  - ... and more

---

### G

**Getting Started**
- Keywords: setup, installation, quickstart, onboarding, conda
- Directory: `01-getting-started/`
- File: `01-getting-started/README.md`

**Git Workflow**
- Keywords: git, github, workflow, branch, commit, pull request
- File: `03-guides/GIT_WORKFLOW.md`

**Guides**
- Keywords: guide, tutorial, how-to, instructions
- Directory: `03-guides/`
- File: `03-guides/README.md`

---

### H

**Half-Pallet Analysis**
- Keywords: half-pallet, pairing, row 3, configuration
- Files:
  - `05-analysis/HALF_PALLET_CONFIG_ANALYSIS.md`
  - `05-analysis/ROW3_HALFPALLET_ANALYSIS.md`

---

### I

**IT Requirements**
- Keywords: IT, infrastructure, requirements, deployment, production
- Files:
  - `02-specifications/architecture/IT_REQUIREMENTS.md`
  - `02-specifications/architecture/IT_spec.md`

---

### L

**Location Conversion**
- Keywords: location, SP_NR, LAYOUT_MAIN, conversion, mapping
- File: `02-specifications/features/FEAT-003-location-conversion.md`
- Related: `02-specifications/algorithms/CARDINAL_NR_FLOW.md` (explains CARDINAL_NR mapping)

---

### M

**Monotonic Routing**
- Keywords: monotonic, routing, M.Dombek, phase 1, CARDINAL_NR
- Files:
  - ⭐ `02-specifications/features/FEAT-005-phase1-monotonic.md` - Algorithm spec
  - ⭐ `02-specifications/algorithms/CARDINAL_NR_FLOW.md` - Complete flow

---

### N

**Numba Optimization**
- Keywords: numba, optimization, performance, JIT, speedup
- File: `05-analysis/DISTANCE_MATRIX_NUMBA_OPTIMIZATION.md`
- Result: 202s → 0.64s (333.9× speedup!)

---

### O

**Optimization**
- Keywords: optimization, VRP, TSP, OR-Tools, routing
- Files:
  - `05-analysis/optimization_approaches.md` - Overview
  - `02-specifications/features/FEAT-006-phase2-vrp.md` - VRP optimization

**Oracle Integration**
- Keywords: oracle, database, qprod3, integration, SQL
- Files:
  - `02-specifications/features/FEAT-011-oracle-integration.md`
  - `02-specifications/database/` (directory)

**Overflow Location**
- Keywords: overflow, capacity, location mapping, nearest physical
- File: `05-analysis/OVERFLOW_LOCATION_PROBLEM_REPORT.md`
- Related: `02-specifications/features/FEAT-003-location-conversion.md`

---

### P

**Performance**
- Keywords: performance, benchmark, speed, efficiency, optimization
- Files:
  - `05-analysis/EFFICIENCY_ANALYSIS_2025-11-28.md` ⭐ Latest
  - `05-analysis/DISTANCE_MATRIX_NUMBA_OPTIMIZATION.md` - 333.9× speedup
  - `05-analysis/WAVE_PLANNING_TEST_RESULTS.md` - Wave benchmarks

**Picking Sequence**
- See: **CARDINAL_NR**

**Project Management**
- Keywords: project, planning, roadmap, status, features, development
- Directory: `06-project-management/`
- File: `06-project-management/README.md`

**Processes**
- Keywords: process, procedure, policy, checklist, workflow
- Directory: `07-processes/`
- File: `07-processes/README.md`

---

### R

**Refactoring**
- Keywords: refactoring, safety, checklist, migration
- Files:
  - `07-processes/REFACTORING_SAFETY_CHECKLIST.md`
  - `02-specifications/architecture/SERVICE_LAYER_MIGRATION.md`

**Routing**
- Keywords: routing, phase 1, phase 2, monotonic, VRP, algorithm
- Files:
  - ⭐ `02-specifications/features/FEAT-005-phase1-monotonic.md` - Phase 1 (M.Dombek)
  - `02-specifications/features/FEAT-006-phase2-vrp.md` - Phase 2 (VRP)
  - `02-specifications/algorithms/CARDINAL_NR_FLOW.md` - Picking sequence flow
  - `02-specifications/algorithms/TIME_CONSTRAINED_ROUTING.md` - Time constraints

---

### S

**Service Layer Migration**
- Keywords: service layer, SOA, migration, architecture
- File: `02-specifications/architecture/SERVICE_LAYER_MIGRATION.md`

**Setup & Installation**
- Keywords: setup, installation, conda, environment, getting started
- Directory: `01-getting-started/`
- File: `01-getting-started/README.md`

**Specifications**
- Keywords: specification, spec, technical, documentation
- Directory: `02-specifications/`
- Subdirectories:
  - `algorithms/`
  - `architecture/`
  - `database/`
  - `features/`
  - `testing/`

---

### T

**Tech Lead Audit**
- Keywords: tech lead, audit, refactoring, priorities, god object
- File: `05-analysis/TECH_LEAD_AUDIT_2025-12-04.md`
- Related: `02-specifications/architecture/TECH_LEAD_AUDIT_ROADMAP.md`

**Testing**
- Keywords: testing, test, coverage, quality, pytest
- Directory: `02-specifications/testing/`
- File: `03-guides/testing-guide.md` (previously `testing_guide.md`)

**Time-Constrained Routing**
- Keywords: time, constraint, routing, deadline
- File: `02-specifications/algorithms/TIME_CONSTRAINED_ROUTING.md`

---

### V

**Vertical Levels**
- Keywords: vertical, levels, A0, A1, A4, cardboard, stacking
- File: `05-analysis/vertical_levels_analysis.md`

**Visualization**
- Keywords: visualization, warehouse map, interactive, chart
- File: `02-specifications/features/FEAT-009-visualization.md`

**VRP (Vehicle Routing Problem)**
- Keywords: VRP, vehicle routing, optimization, phase 2, OR-Tools
- File: `02-specifications/features/FEAT-006-phase2-vrp.md`

---

### W

**Wave Planning**
- Keywords: wave, batching, planning, policy, algorithm
- Files:
  - `02-specifications/features/FEAT-007-policy1-separate.md` - Policy 1
  - `02-specifications/features/FEAT-008-policy2-consolidated.md` - Policy 2
  - `05-analysis/WAVE_PLANNING_ANALYSIS_2025-11-22.md` - Analysis
  - `05-analysis/WAVE_PLANNING_TEST_RESULTS.md` - Benchmark results

**Warehouse Metric**
- See: **Distance Matrix**

**WMS Integration**
- See: **CARDINAL_NR**, **Oracle Integration**

---

## 📁 Directory Quick Reference

| Directory | Purpose | File Count |
|-----------|---------|-----------|
| `01-getting-started/` | Onboarding & setup | 3 |
| `02-specifications/` | Technical specs | 37 |
| `03-guides/` | How-to guides | 7 |
| `04-api/` | API documentation | 2 |
| `05-analysis/` | Reports & analysis | 24 |
| `06-project-management/` | Planning & tracking | 8 |
| `07-processes/` | Procedures | 4 |
| `templates/` | Document templates | 1 |

**Total Active Documentation:** 72 files

---

## 🔍 Search Tips

### By Topic Area
- **Algorithms** → `02-specifications/algorithms/`
- **Features** → `02-specifications/features/FEAT-XXX.md`
- **Performance** → `05-analysis/*ANALYSIS*.md`
- **Setup** → `01-getting-started/`

### By Document Type
- **Specifications** → `02-specifications/`
- **Guides** → `03-guides/`
- **Analysis** → `05-analysis/`
- **Planning** → `06-project-management/`

### By Recency
- **2025-12-12/13**: AI Assistant, RAG Search Quality, Dual Mode AI
- **2025-11-28:** EFFICIENCY_ANALYSIS, NUMBA_OPTIMIZATION, CARDINAL_NR_FIX
- **2025-11-22:** WAVE_PLANNING_ANALYSIS, DOCUMENTATION_AUDIT

---

## ⭐ Most Important Documents

### Critical Understanding
1. `02-specifications/algorithms/CARDINAL_NR_FLOW.md` - **Must read first!**
2. `02-specifications/features/FEAT-005-phase1-monotonic.md` - Core routing algorithm
3. `02-specifications/architecture/DATA_MODEL.md` - System overview

### Latest Updates
1. `05-analysis/RAG_SEARCH_QUALITY_IMPROVEMENTS_2025-12-12.md` - Latest AI improvements
2. `05-analysis/OLLAMA_EMBEDDING_FIX_2025-12-11.md` - Critical AI fix
3. `05-analysis/EFFICIENCY_ANALYSIS_2025-11-28.md` - Performance analysis

### For New Developers
1. `01-getting-started/README.md` - Setup guides
2. `03-guides/DEVELOPER_GUIDE.md` - Development practices
3. `02-specifications/features/` - Feature specifications

---

## 📝 Notes

- **File naming:** UPPERCASE_SNAKE_CASE.md for specs, lowercase-kebab-case.md for guides
- **Feature specs:** Numbered FEAT-001 through FEAT-011
- **Reorganization:** Structure simplified on 2025-11-29 (backup: `docs_backup_2025-11-29/`)
- **External references:** Some docs reference `.claude/` directory (agent configuration)

---

**Last Updated:** 2025-12-13
**Maintained By:** Tech Lead (Claude Code)
**Purpose:** Fast document lookup by keyword
