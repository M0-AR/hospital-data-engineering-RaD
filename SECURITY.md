# Security policy

## Supported versions

| Version | Supported |
|---|---|
| 1.x | Yes |

## Reporting a vulnerability

Please do **not** open a public issue for a security problem or a suspected data exposure.

Use GitHub's private vulnerability reporting on the repository:

1. Open the **Security** tab.
2. Choose **Report a vulnerability**.
3. Describe the issue, the affected version and the smallest safe reproduction.

You can expect an acknowledgement within a few working days. Please give the maintainers time to investigate before publishing details.

## Data exposure

This repository is designed to contain synthetic data only. If you believe real patient data has been committed:

- Do not copy, download or redistribute the data.
- Report it privately using the process above.
- Include the file path and commit identifier, but not the data itself.

## Scope

In scope:

- Code execution or path traversal through file readers
- Unintended network transmission of local data
- Dependency or build issues that affect users
- Accidental inclusion of identifiable health information

Out of scope:

- Clinical decisions made with the software
- The accuracy of synthetic values
- Issues in third-party services used only for the optional 3D visualisation
