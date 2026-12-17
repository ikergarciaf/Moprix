# Changelog

## 0.4.0

- Renamed the public tool, Python package and CLI command to Reconza.
- Added a consistent terminal identity, vector logo and bilingual user guides.
- Reworked the English and Spanish READMEs with installation, examples, limitations and project ownership information.
- Kept the quick, interactive and advanced workflows from 0.3.0.
- Updated Docker, shell completions, man page, packaging metadata and CI for the new command.

## 0.3.0

- Added three usage modes: direct target shortcut, interactive menu and advanced subcommands.
- Added a quick reconnaissance profile; subdomain enumeration is now opt-in for full scans.
- Improved TCP port range validation and IPv4/IPv6 address resolution.
- Restricted plaintext HTTP banner probes to common HTTP ports; TLS ports use TLS-aware clients.
- Capped TCP and DNS worker pools to keep resource use predictable.
- Added response-based web technology fingerprinting from response headers and bounded HTML content.
- Rebuilt HTML reports as standalone, responsive assessment reports with structured sections and escaped output.
- Expanded HTTP header checks to flag weak HSTS, CSP and framing directives.
- Added regression coverage for bounded port ranges, safe probing and technology fingerprinting.

## 0.2.0

- TLS inspection reports certificate trust using a verified handshake.
- URL targets, colored output, progress counter, JSON output, exit codes, shell completion, man page, Dockerfile and CI.

## 0.1.0

- First version: TCP port scan, HTTP header audit, subdomain wordlist enumeration, TLS inspection and report output.
