# Specifications

Technical specifications for the Liewood Wave Optimizer project.

## Contents

### Algorithms (6 files)
In-depth explanations of key algorithms:
- `CARDINAL_NR_FLOW.md` - **Critical:** Complete flow of picking sequence numbers from WMS to wave generation
- `DISTANCE_MATRIX_ALGORITHM_SPEC.md` - Distance matrix calculation specification
- `distance_matrix_calculation.md` - Original distance matrix documentation
- `TIME_CONSTRAINED_ROUTING.md` - Time-based routing constraints

**Start here:** `CARDINAL_NR_FLOW.md` (most recent, comprehensive overview)

### Architecture (10 files)
System design, patterns, and architectural decisions:
- `DATA_MODEL.md` - Core data models and structures
- `DESIGN_PATTERNS_AUDIT.md` - Design patterns used in the codebase
- `DEPLOYMENT.md` - Deployment architecture and requirements
- `IT_REQUIREMENTS.md` / `IT_spec.md` - IT infrastructure requirements
- `SERVICE_LAYER_MIGRATION.md` - SOA migration guide
- `AGENT_TASK_ASSIGNMENTS.md` - Agent collaboration architecture
- `TECH_LEAD_AUDIT_ROADMAP.md` - Technical roadmap
- `UI_REORGANIZATION_PLAN.md` - UI architecture plan

**Start here:** `DATA_MODEL.md` (system overview)

### Database (2 files)
Database schema and SQL-related documentation:
- Oracle integration specifications
- Schema definitions for wave output

### Features (18 files)
Detailed feature specifications (FEAT-001 through FEAT-011):
- `FEAT-001-data-loading.md` - Data loading from Excel/Oracle
- `FEAT-002-preprocessing.md` - Data preprocessing and validation
- `FEAT-003-location-conversion.md` - SP_NR ↔ LAYOUT_MAIN conversion
- `FEAT-004-distance-matrix.md` - Distance matrix generation
- `FEAT-005-phase1-monotonic.md` - **M.Dombek monotonic routing**
- `FEAT-006-phase2-vrp.md` - VRP optimization (Phase 2)
- `FEAT-007-policy1-separate.md` - Wave policy 1 (separate B2C/B2B)
- `FEAT-008-policy2-consolidated.md` - Wave policy 2 (consolidated)
- `FEAT-009-visualization.md` - Warehouse visualization
- `FEAT-010-streamlit-ui.md` - Streamlit UI
- `FEAT-011-oracle-integration.md` - Oracle database integration

**Start here:** `FEAT-005-phase1-monotonic.md` (core routing algorithm)

### Testing (2 files)
Test specifications and quality assurance:
- Test strategies
- Coverage requirements

## Quick Find

**I want to understand...**
- How CARDINAL_NR works → `algorithms/CARDINAL_NR_FLOW.md`
- The routing algorithm → `features/FEAT-005-phase1-monotonic.md`
- Wave planning → `features/FEAT-007-policy1-separate.md` or `FEAT-008`
- Distance calculation → `algorithms/DISTANCE_MATRIX_ALGORITHM_SPEC.md`
- System architecture → `architecture/DATA_MODEL.md`
- Database schema → `database/`

**Total:** 37 specification files
