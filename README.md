# ReconKit

[![CI](https://github.com/ikergarciaf/reconkit/actions/workflows/ci.yml/badge.svg)](https://github.com/ikergarciaf/reconkit/actions/workflows/ci.yml)
![Python 3.9+](https://img.shields.io/badge/python-3.9%2B-blue)
![License: MIT](https://img.shields.io/badge/license-MIT-green)

*Read in [Spanish](README.es.md).*

ReconKit is a lightweight command-line reconnaissance toolkit for the first stage of an authorized security assessment. It combines TCP port discovery, conservative service banner collection, HTTP security-header checks, response-based web technology fingerprinting, TLS certificate inspection and optional DNS subdomain discovery.

It uses the Python standard library at runtime: no mandatory third-party dependencies.

![ReconKit running against a local test lab](docs/demo.png)

> **Authorization required.** Only use ReconKit against systems you own or have explicit permission to assess. Every scan requires `--i-have-permission`; the interactive mode asks for an explicit confirmation.

## Features

- TCP connect scanning with service labels and conservative banner collection.
- IPv4 and IPv6 hostname resolution.
- HTTP security-header assessment with explanatory findings and an indicative score.
- Response-based technology hints based on observable HTTP headers and a bounded response sample.
- TLS certificate, expiry, trust and negotiated protocol/cipher inspection.
- Optional subdomain wordlist discovery with basic wildcard DNS filtering.
- Terminal, JSON, Markdown and standalone HTML reports.
- Interactive menu, direct target shortcut and advanced subcommands.
- Python 3.9+, Windows, Linux and macOS support (subject to Python/network environment).

## Install

### Windows (PowerShell)

```powershell
git clone https://github.com/ikergarciaf/reconkit.git
cd reconkit
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -e .
reconkit --help
```

If PowerShell blocks activation, run the commands below in the same terminal session:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

### Linux / macOS

```bash
git clone https://github.com/ikergarciaf/reconkit.git
cd reconkit
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e .
reconkit --help
```

### pipx

```bash
pipx install git+https://github.com/ikergarciaf/reconkit.git
```

## Usage

### 1. Direct mode — quickest way to start

A bare domain, IP or URL runs the quick profile:

```bash
reconkit example.com --i-have-permission
reconkit 192.168.1.10 --i-have-permission
reconkit https://example.com:8443 --i-have-permission
```

Quick mode checks common TCP ports, audits HTTP headers and fingerprints technologies when a web endpoint is identified, and inspects TLS on recognized TLS ports. It does not enumerate subdomains by default.

### 2. Interactive mode

Run without arguments in a terminal:

```bash
reconkit
```

Choose quick reconnaissance, port scanning, HTTP headers, subdomain discovery, TLS inspection or a standard full scan. The menu asks you to type `YES` to confirm authorization before starting.

### 3. Advanced CLI

```bash
# Scan common ports
reconkit ports example.com --i-have-permission

# Select ports and save JSON
reconkit ports example.com -p 22,80,443,8000-8100 --i-have-permission -o ports.json

# HTTP security headers and response-based technology hints
reconkit headers https://example.com --i-have-permission

# TLS inspection on a custom port
reconkit tls example.com --port 8443 --i-have-permission

# Optional DNS subdomain discovery
reconkit subdomains example.com --i-have-permission

# Standard full scan; subdomains remain opt-in
reconkit all example.com --i-have-permission

# Include subdomain discovery in a full scan
reconkit all example.com --include-subdomains --i-have-permission -o report.html
```

### Output options

- `-o FILE`: save `.json`, `.md` or `.html`.
- `--json`: print machine-readable JSON to stdout.
- `-q`: suppress banner and status messages.
- `--no-color`: disable terminal colors.
- `--threads N`: set worker count for port and DNS scans.
- `--timeout SECONDS`: set TCP connect timeout.
- `--no-banner`: skip banner collection.
- `--insecure`: disable TLS verification for HTTP requests (use only in controlled testing).

Exit codes: `0` success, `1` scan module failure, `2` invalid usage or missing authorization, `130` interrupted.

## Reports

The HTML report is a self-contained document designed for sharing assessment observations. It includes discovered ports, header findings, technology evidence, TLS details and skipped modules. JSON is intended for pipelines and further analysis.

Technology fingerprints are **hints, not proof**. Header scores are indicative and are not a complete security rating. Validate findings manually.

## Safety and scope

- ReconKit performs TCP connect scans; it is not a SYN scanner.
- Active plaintext HTTP HEAD probes are limited to common HTTP ports; TLS ports are checked with HTTPS clients, not cleartext requests.
- Banner and technology identification depend on observable responses and can be absent, incomplete or misleading.
- TLS reports the negotiated protocol; it does not claim to enumerate every protocol version supported by the remote endpoint.
- Reading fields from certificates that fail normal verification currently uses a private CPython SSL helper; the supported Python versions are covered by CI, but this remains a compatibility risk.
- Subdomain discovery sends DNS queries for each wordlist entry and is opt-in in the standard full scan.
- CVE matches, exploit validation and intrusive vulnerability testing are intentionally out of scope.

## Development

See [the architecture notes](docs/ARCHITECTURE.md) for module boundaries, execution flow, safety choices and known limitations.

```bash
python -m pip install -e ".[dev]"
pytest -q
```

Tests use local test services and do not require scanning public targets. Some TLS tests require OpenSSL and are skipped if it is unavailable.

## License

MIT. See [LICENSE](LICENSE).
