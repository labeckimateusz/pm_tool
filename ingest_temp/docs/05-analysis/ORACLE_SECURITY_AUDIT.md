# Oracle Database Setup - Security Audit Report

**Date**: 2025-12-12
**Auditor**: Gemini (Acting as Security Expert)
**Feature**: FEAT-011 Oracle Integration (Basic Connectivity)
**Module(s) Under Review**: `app/services/oracle_service.py`, `app/ui/tabs/oracle_database_tab.py`, `config/database_config.yaml`

---

## 1. Executive Summary

The Oracle Database Setup feature has a commendable security foundation by **explicitly avoiding the storage of Oracle passwords to disk**. This is a critical best practice. However, immediate improvements are needed in **error message handling** (to prevent information leakage) and **input validation** (to enhance robustness against malformed inputs). The overall security posture will heavily depend on the principle of **least privilege** being applied to the database user.

---

## 2. Findings & Recommendations

### 2.1. Credential Handling

*   **Finding:** The `OracleService.save_config()` method deliberately excludes the password from being written to `config/database_config.yaml`. Passwords are only held in `st.session_state` (in-memory) during the active Streamlit session.
*   **Assessment:** **GOOD.** This is a strong security measure, preventing sensitive credentials from being stored on disk in plain text.
*   **Recommendation:**
    *   **HIGH:** For potential multi-user deployments (though currently an Admin UI), consider stricter controls for `st.session_state` or explore secrets management solutions (e.g., environment variables, Streamlit Secrets for production). For current local Admin UI use, it's acceptable.

### 2.2. Input Validation & Sanitization

*   **Finding:** User inputs for host, port, service name, and username are taken directly from the UI without explicit validation or sanitization before being used in connection strings or queries.
*   **Assessment:** **NEEDS IMPROVEMENT.** Lack of validation can lead to malformed connection strings or, in worst-case scenarios, could potentially be leveraged for injection attacks (though `oracledb` mitigates typical SQL injection in query parameters, connection string components are still vulnerable to malformation).
*   **Recommendation:**
    *   **HIGH:** Implement input validation:
        *   **Host:** Regex for valid IP addresses or hostnames.
        *   **Port:** Numeric range validation (e.g., 1-65535).
        *   **Service Name/User:** Strip leading/trailing whitespace; consider a whitelist of allowed characters if extremely strict.
    *   **MEDIUM:** Implement generic error handling in the UI for invalid input formats.

### 2.3. Error Handling & Information Leakage

*   **Finding:** Raw error messages received from `oracledb` during connection attempts or data fetching are displayed directly in the Streamlit UI. These messages often contain detailed technical information (e.g., TNS errors, specific Oracle error codes, hostnames, service names).
*   **Assessment:** **CRITICAL FLAW.** This constitutes an information leakage vulnerability. Such details can provide attackers with valuable intelligence about the network topology, database configuration, and potential attack vectors.
*   **Recommendation:**
    *   **CRITICAL:** Implement **generic user-facing error messages** for all Oracle connection and query failures.
    *   **CRITICAL:** Ensure all specific, technical error details (including stack traces) are captured and **logged securely to a server-side log file** (e.g., using `loguru` as already configured in the project) which is only accessible by administrators for debugging purposes.

### 2.4. Principle of Least Privilege

*   **Finding:** The service connects using a specified `username` (default `WMS_USER`). The privileges granted to this user are not controlled by the application itself but are assumed to be managed within the Oracle database.
*   **Assessment:** **CRITICAL.** This is an external dependency, but fundamental to security.
*   **Recommendation:**
    *   **CRITICAL (Operational):** Explicitly document and enforce that the configured Oracle user (`WMS_USER` or equivalent) **must** operate under the principle of least privilege. It should only have `SELECT` permissions on the tables it needs to query (`SH_SHIP_WAVES`, `SH_SHIP_WAVE_ITEMS`) and *no* `INSERT`, `UPDATE`, `DELETE`, `CREATE`, `DROP`, or `ALTER` privileges.

### 2.5. Data Exposure (Query Limits)

*   **Finding:** The `fetch_table_data` method uses `FETCH FIRST {limit} ROWS ONLY` to restrict the number of rows returned.
*   **Assessment:** **GOOD.** This prevents the UI from trying to load excessively large datasets, which could lead to performance issues or unintended exposure of bulk data.
*   **Recommendation:** Maintain this limit and ensure it is configurable for administrative purposes if needed, but defaults to a reasonable small number for display.

### 2.6. Dependency Security (`python-oracledb`)

*   **Finding:** The feature utilizes `python-oracledb`, Oracle's official and modern Python driver. Its "Thin mode" operation reduces complexity and dependencies.
*   **Assessment:** **GOOD.** This is a robust and generally secure choice for Oracle connectivity.
*   **Recommendation:**
    *   **MEDIUM (Operational):** Implement a regular process for updating `python-oracledb` (and all other dependencies) to the latest stable version to incorporate security patches and bug fixes. Utilize `pip-audit` or similar tools as part of CI/CD.

---

## 3. Conclusion

The Oracle Database Setup tab introduces database connectivity, which inherently expands the attack surface. While the core credential handling is well-managed, addressing information leakage in error messages and implementing robust input validation are immediate priorities to harden this feature. Ongoing adherence to the principle of least privilege in the database itself is paramount for operational security.

---

## 4. Next Steps

1.  **Refactor Error Handling:** Modify `OracleService` to catch specific exceptions and provide generic messages to the UI, logging full details.
2.  **Add Input Validation:** Implement checks for hostname/IP, port, and user inputs.
3.  **Document Privileges:** Add a note in `docs/02-specifications/database/oracle_integration.md` (or similar) detailing the required least privileges for the Oracle user.
