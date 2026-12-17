# MopriX

<p align="center">
  <img src="docs/logo.svg" alt="MopriX — authorized network reconnaissance" width="760">
</p>

<p align="center">
  <a href="https://github.com/ikergarciaf/moprix/actions/workflows/ci.yml"><img src="https://github.com/ikergarciaf/moprix/actions/workflows/ci.yml/badge.svg" alt="CI"></a>
  <img src="https://img.shields.io/badge/Python-3.9%2B-3776AB?logo=python&logoColor=white" alt="Python 3.9+">
  <img src="https://img.shields.io/badge/License-MIT-22c55e" alt="MIT License">
  <img src="https://img.shields.io/badge/Runtime%20dependencies-None-0f766e" alt="No runtime dependencies">
</p>

**English** · [Español](README.es.md) · [User guide](docs/USER_GUIDE.md) · [Guía de uso](docs/GUIA_USUARIO.md)

MopriX is a lightweight command-line toolkit for the initial reconnaissance stage of an **authorized** security assessment. It helps map exposed TCP services, inspect web security headers, identify response-based technology clues, review TLS certificates and optionally discover subdomains.

It is built in Python. Network reconnaissance uses the standard library; ReportLab is installed as a runtime dependency to generate PDF deliverables.

> [!IMPORTANT]
> Use MopriX only against systems you own or have explicit permission to assess. Every scan requires `--i-have-permission`; interactive mode asks for an explicit confirmation. You are responsible for defining and respecting the authorized scope.

## At a glance

| Capability | What it does |
|---|---|
| TCP discovery | TCP connect scan, service labels and conservative banner collection |
| IPv4 / IPv6 | Resolves hostnames and scans IPv4 or IPv6 targets |
| HTTP assessment | Reviews security headers and explains missing or weak directives |
| Technology hints | Uses observable response headers and a bounded HTML sample |
| TLS inspection | Reads certificate metadata, trust status and negotiated protocol/cipher |
| DNS discovery | Optional wordlist-based subdomain discovery with basic wildcard filtering |
| Reporting | Professional PDF, standalone HTML, JSON and Markdown reports |

MopriX is an initial reconnaissance tool — **not** an exploit framework, vulnerability scanner, or replacement for Nmap.

## Installation

### Windows (PowerShell)

```powershell
git clone https://github.com/ikergarciaf/moprix.git
cd moprix
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -e .
moprix --help
```

If PowerShell blocks activation, allow it only for the current process:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

### Linux / macOS

```bash
git clone https://github.com/ikergarciaf/moprix.git
cd moprix
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e .
moprix --help
```

### Install with pipx

```bash
pipx install git+https://github.com/ikergarciaf/moprix.git
```

## Usage

MopriX provides three ways to work, depending on how much control you need.

### 1. Direct mode — fastest start

Pass a domain, IP address or URL. MopriX automatically selects the quick profile:

```bash
moprix example.com --i-have-permission
moprix 192.0.2.10 --i-have-permission
moprix https://example.com:8443 --i-have-permission
```

The quick profile checks common TCP ports, audits HTTP headers and gathers technology hints when it identifies a web endpoint. It inspects TLS on recognized TLS ports. Subdomain enumeration is not included by default.

### 2. Interactive mode

Run the command without arguments in a terminal:

```bash
moprix
```

Select quick reconnaissance, port scanning, HTTP headers, subdomain discovery, TLS inspection or a standard full scan. Before starting, the menu asks you to type `YES` to confirm authorization.

### 3. Advanced commands

Use a focused command when you want to run one module or control its options:

```bash
# TCP scan
moprix ports example.com --i-have-permission

# Select ports and save JSON
moprix ports example.com -p 22,80,443,8000-8100 --i-have-permission -o ports.json

# HTTP headers and technology hints
moprix headers https://example.com --i-have-permission

# TLS inspection on a custom port
moprix tls example.com --port 8443 --i-have-permission

# Optional DNS subdomain discovery
moprix subdomains example.com --i-have-permission

# Standard full scan (subdomains remain opt-in)
moprix all example.com --i-have-permission

# Include subdomains and export an HTML report
moprix all example.com --include-subdomains --i-have-permission -o report.pdf
```

### Useful options

| Option | Description |
|---|---|
| `-o FILE` | Save a `.pdf`, `.html`, `.json` or `.md` report |
| `--json` | Print machine-readable JSON to stdout |
| `-p PORTS` | Select ports, e.g. `22,80,443,8000-8100` |
| `--threads N` | Set worker count |
| `--timeout SECONDS` | TCP connection timeout |
| `--no-banner` | Skip banner collection |
| `-q` | Suppress banner and status messages |
| `--no-color` | Disable terminal colors |
| `--insecure` | Disable TLS verification for HTTP requests (controlled testing only) |

Exit codes: `0` success, `1` module failure, `2` invalid usage or missing authorization, `130` interrupted.

## Reports

The PDF report is the recommended deliverable for sharing: it includes an executive summary, severity counts, findings with evidence and remediation guidance, successful checks, technical observations and limitations. HTML remains available for local browser review; JSON and Markdown support automation and further analysis. Results are reconnaissance observations and should be manually validated.

## Interpretation and safety limits

- MopriX uses TCP connect scanning; it is not a SYN scanner.
- Active plaintext HTTP probes are restricted to common HTTP ports. TLS endpoints are inspected using TLS-aware clients.
- Banners and technology signatures are clues, not proof. They can be hidden, incomplete or spoofed.
- Header grades are indicative; they are not a complete security rating.
- TLS output reports the negotiated protocol, not every protocol version the server may support.
- Subdomain discovery sends DNS queries for each wordlist entry and is opt-in in the standard full scan.
- MopriX does not execute exploits, perform credential attacks, validate CVEs or run intrusive vulnerability checks.

See the [architecture and design notes](docs/ARCHITECTURE.md) · [arquitectura en español](docs/ARQUITECTURA.md) for module boundaries, implementation decisions and known limitations.

## Development

```bash
python -m pip install -e ".[dev]"
python -m pytest -q
```

Tests use local TCP, HTTP and TLS services and mocked DNS/HTTP responses. They do not require scanning public systems. CI covers Python 3.9–3.13 and Windows.

Contribution guidance: [English](CONTRIBUTING.md) · [Español](CONTRIBUTING.es.md).  
Security policy: [English](SECURITY.md) · [Español](SECURITY.es.md).

## Author

Created and maintained by **Iker García Fernández**.

- GitHub: [@ikergarciaf](https://github.com/ikergarciaf)
- Issues and feature requests: [GitHub Issues](https://github.com/ikergarciaf/moprix/issues)

## License

MIT. See [LICENSE](LICENSE).
