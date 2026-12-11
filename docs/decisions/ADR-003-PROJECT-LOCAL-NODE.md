# ADR-003: Project-Local Node.js

- **Status:** Accepted for M0.
- **Context:** n8n 2.50.9 declares Node.js `>=24.0.0`, while the workstation's global Node.js is 22.22.2.
- **Decision:** Use the official Node.js 24 LTS Windows x64 portable ZIP in `.runtime/node`; verify its SHA256 before extraction.
- **Consequences:** npm is invoked through the local runtime only in project scripts. The global runtime and persistent Windows environment remain untouched.
- **Review trigger:** Recheck the supported Node range when changing n8n versions.
