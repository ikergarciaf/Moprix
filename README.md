# ReconKit

[![CI](https://github.com/ikergarciaf/reconkit/actions/workflows/ci.yml/badge.svg)](https://github.com/ikergarciaf/reconkit/actions/workflows/ci.yml)
![Python 3.9+](https://img.shields.io/badge/python-3.9%2B-blue)
![License: MIT](https://img.shields.io/badge/license-MIT-green)

*Leer en [español](README.es.md).*

A small command-line tool for the first step of a pentest: finding out what a target exposes. It scans ports, reads service banners, grades HTTP security headers, brute-forces subdomains and inspects TLS certificates. It is written in plain Python with no third-party dependencies, so it installs anywhere Python does.

![ReconKit running against a local test lab](docs/demo.png)

*The screenshot is real output from a throwaway lab on localhost (a fake SSH banner, an nginx-looking HTTPS server and a self-signed certificate).*

> **Only run this against systems you own or have written permission to test.** Port scanning without authorization is illegal in many places. To make that hard to forget, every command refuses to run unless you pass `--i-have-permission`.

> ReconKit is currently in active development. APIs and output formats may change between releases.

## Install

### Linux (recommended: clone the repository)

```bash
git clone https://github.com/ikergarciaf/reconkit.git
cd reconkit
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e .
reconkit --help
```

Updates:

```bash
cd reconkit
git pull --ff-only
python -m pip install -e .
```

To keep ReconKit isolated and available on your PATH:

```bash
pipx install git+https://github.com/ikergarciaf/reconkit.git
```

`pipx` keeps it isolated and puts `reconkit` on your PATH. Plain `pip install` works too. If you would rather not install anything, use Docker:

```bash
git clone https://github.com/ikergarciaf/reconkit.git && cd reconkit
docker build -t reconkit .
docker run --rm reconkit ports scanme.nmap.org --i-have-permission
```

Tab completion for bash or zsh, if you want it:

```bash
eval "$(reconkit completion bash)"    # or: reconkit completion zsh
```

## What it does

| Command | Purpose |
|---|---|
| `ports` | TCP connect scan, banner grabbing, service and version detection |
| `headers` | Checks HSTS, CSP, X-Frame-Options and friends, and gives a grade from A to F |
| `subdomains` | DNS brute force from a wordlist, with wildcard-DNS filtering |
| `tls` | Certificate expiry, issuer, protocol, cipher, and whether a normal client would trust it |
| `all` | Runs everything. Web and TLS checks only run if a matching port turned up open |

## Examples

```bash
# Common ports, with service versions
reconkit ports 192.168.1.10 --i-have-permission

# Every port, 300 threads, saved as JSON
reconkit ports 10.0.0.5 -p 1-65535 --threads 300 --i-have-permission -o ports.json

# Header audit (a full URL is fine)
reconkit headers https://example.com --i-have-permission

# Subdomains with your own wordlist
reconkit subdomains example.com -w wordlists/big.txt --i-have-permission

# TLS on a non-standard port
reconkit tls 10.0.0.5 --port 8443 --i-have-permission

# The whole thing, as an HTML report
reconkit all example.com --i-have-permission -o report.html

# Pipe it into other tools
reconkit ports 10.0.0.5 --json -q --i-have-permission | jq '.ports.open_ports[].port'
```

Options shared by all commands:

- `-o FILE` writes a report; the extension picks the format (`.json`, `.md` or `.html`)
- `--json` prints JSON to stdout instead of the table
- `-q` hides the banner and status messages
- `--no-color` turns colors off (`NO_COLOR` is respected too)

Exit codes: `0` fine, `1` a module failed (for example, the name did not resolve), `2` bad usage, `130` interrupted with Ctrl+C.

If you need somewhere legal to practice, `scanme.nmap.org` explicitly allows light scanning, and DVWA, Metasploitable or the VPN labs on TryHackMe and HackTheBox are made for it.

## How it works

A few choices that are worth explaining:

**Banners.** Some services speak first (SSH, FTP, SMTP), so the scanner just listens for a moment. Web servers stay quiet until asked, so if nothing arrives it sends a plain `HEAD /` and reads the answer. The banner is then used to label unknown ports and to pull out a version string.

**Header grading.** The scoring lives in `analyze_headers()`, a pure function that takes a dict and returns findings. It never touches the network, which makes it easy to test. `frame-ancestors` in a CSP is accepted in place of `X-Frame-Options`, and HSTS is not demanded of plain-HTTP targets.

**Wildcard DNS.** Before testing the wordlist, the tool looks up a random name that cannot exist. If that resolves, the domain has a wildcard record and every guess would look like a hit, so those answers are filtered out.

**TLS.** It makes two handshakes. The first one skips verification so that expired or self-signed certificates can still be read. The second one is a normal verified connection, and only its result decides the `trusted` flag.

## Limitations

- It is a full-connect scanner, not a SYN scanner like `nmap -sS`. It needs no root, but it is slower and more visible in logs.
- Version detection only reads banners. A server that hides or fakes its banner will not be identified correctly.
- Reading certificates that fail verification relies on `ssl._ssl._test_decode_cert`, a private function in the standard library. CI runs on Python 3.9 to 3.13 to catch it breaking.
- The subdomain wordlist that ships with it is short (about 60 names). Bring a bigger one for real work.

## Development

```bash
git clone https://github.com/ikergarciaf/reconkit.git && cd reconkit
pip install -e .[dev]
pytest
```

The tests start their own TCP, HTTP and TLS servers on localhost, so they need no network. The TLS test generates a certificate with `openssl`, and is skipped if it is not installed. A man page is in `man/reconkit.1`.

Layout:

```
reconkit/
  ports.py        port scan, banner grabbing, service identification
  headers.py      header audit
  subdomains.py   DNS brute force
  tls.py          certificate inspection
  report.py       terminal, JSON, Markdown and HTML output
  cli.py          argument parsing and orchestration
```

## Roadmap

- Match detected versions against the NVD CVE database
- Subdomain discovery through Certificate Transparency logs
- Web technology fingerprinting
- UDP scanning and an `asyncio` mode

See [CHANGELOG.md](CHANGELOG.md) for what has changed so far.

## License

MIT, see [LICENSE](LICENSE).
