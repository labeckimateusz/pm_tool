Of course. Here is the complete, consolidated instruction manual for your project.

You can save this directly as `PROJECT_GUIDE.md` in your repository root to serve as the foundational document for your team and AI assistants.

-----

````markdown
# Project Guide: Specification-Driven Development

This document outlines the official process for project development and collaboration. We follow a **Specification-Driven Development** methodology combined with the **Git Flow** branching model.

The core principles are **"Documentation-as-Code"** and building upon small, tested modules ("baby steps"). All team members and AI assistants are required to adhere to this guide.

---

## ## 1. Core Philosophy 🎯

1.  **Specification First**: All development work begins with writing a formal specification. No code is written until a specification is reviewed and approved.
2.  **Single Source of Truth (SSoT)**: The `.md` specification file is the definitive guide for a feature's requirements, logic, and data structures.
3.  **Incremental & Verified Steps**: The project is built through a series of small, isolated, and reviewed changes, ensuring the main codebase remains stable and robust.

---

## ## 2. Git & GitHub Workflow (Git Flow)

We use a strict branching model to manage development and releases.

### ### Branch Roles

* **`main` 🌳**: The **production branch**. It contains only stable, tagged releases. **Direct pushes are forbidden.**
* **`develop` 🛠️**: The **main development branch**. This is the integration point for all completed features and serves as the foundation for the next release.



### ### Workflow Steps

1.  **Start from `develop`**: Always begin new work by syncing with the `develop` branch.
    ```bash
    git checkout develop
    git pull origin develop
    ```
2.  **Create a Feature Branch**: Create a new branch from `develop` for your task.
    * **Naming**: `feature/<descriptive-name>`, `fix/<bug-name>`
    ```bash
    git checkout -b feature/new-user-report
    ```
3.  **Work Locally**: Make your changes and commit frequently with clear messages.
    ```bash
    git add .
    git commit -m "Feat: Draft specification for user report"
    ```
4.  **Push Branch**: Push your feature branch to GitHub to back up your work and enable collaboration.
    ```bash
    git push -u origin feature/new-user-report
    ```
5.  **Open a Pull Request (PR) to `develop`**: When your task is complete, open a PR to merge your `feature/` branch into `develop`. Assign reviewers.
6.  **Review and Merge**: After the PR is approved, merge it into `develop`. Your task is now integrated.

---

## ## 3. Specification Template (`.md`)

All specifications **must** use this template.

```markdown
# Specification: [Feature Name]

**Task ID:** [e.g., JIRA-123]
**Version:** 1.0
**Author:** [Author's Name]
**Status:** [Draft | For Review | Approved | Implemented]

---

## 1. Business Objective (User Story)

*As a [user role], I want to [perform an action] so that I can [achieve a benefit].*

## 2. Acceptance Criteria (AC)

A checklist of verifiable outcomes.
- [ ] AC1: Given [context], when [action], then [outcome].
- [ ] AC2: The system must return a `400 Bad Request` error if the input is invalid.

## 3. Data Model and Structures

### 3.1. Data Sources
- **Type:** [Oracle SQL / CSV File]
- **Table/File:** `TABLE_NAME`
- **Description:** A brief summary of the data source.

### 3.2. Input Structure
```json
{
  "parameter1": "string // Description of the parameter"
}
````

### 3.3. Output Structure

```json
{
  "data": {
    "key": "string"
  }
}
```

## 4\. Business Logic (Steps)

The ordered steps required to fulfill the request.

1.  **Validate Input**: Check for valid data.
2.  **Retrieve Data**: Fetch data from the source.
3.  **Transform Data**: Map results to the Output Structure.
4.  **Handle Errors**: Define behavior for failure cases.

## 5\. Open Questions

  - [ ] A list of unresolved issues to be discussed.

<!-- end list -->

```

---

## ## 4. AI Assistant Roles & Responsibilities 🤖

To maximize efficiency, we assign specialized roles to our AI assistants.

### ### Code Implementer (Claude Code) - The Logic & Coding Engine

**Claude Code is the primary "builder."** Its role is to translate approved specifications into high-quality code.

* **Primary Functions**:
    * **Code Generation**: Writes Python and SQL code that **strictly** adheres to an `[Approved]` specification.
    * **Logic Implementation**: Translates `Business Logic (Steps)` into executable functions.
    * **Unit Testing**: Generates unit tests that verify the `Acceptance Criteria`.

### ### P42 (Gemini CLI) - The Project Governor & Auditor

**P42 is the project administrator and auditor.** Leveraging its large context window, it ensures project-wide integrity and adherence to standards.

* **Primary Functions**:
    * **Specification Management**: Creates and maintains the `.md` specification files.
    * **Compliance Auditing**: Reviews codebases and pull requests to find inconsistencies with the project's specifications.
    * **Cross-File Debugging**: Analyzes complex bugs that span multiple files or modules.
    * **Workflow Enforcement**: Acts as the gatekeeper, always requiring a specification before development or code review proceeds.
```