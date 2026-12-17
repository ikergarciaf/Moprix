# ReconKit architecture

## Purpose

ReconKit is designed for the initial, non-intrusive reconnaissance stage of an authorized security assessment. Its goal is to collect a compact set of observations that help an operator understand exposed services and web-facing configuration before deeper manual testing.

It is not a vulnerability scanner, exploit framework or replacement for Nmap.

## Execution flow

1. **Input and authorization** — the CLI normalizes a domain, IP address or URL and requires an explicit authorization confirmation.
2. **Target resolution** — the TCP scanner resolves the target using the system resolver and supports IPv4 and IPv6 addresses.
3. **Service discovery** — TCP connect attempts identify reachable ports. Services that speak first may provide a banner. Plaintext HTTP HEAD probes are restricted to common HTTP ports; HTTPS ports are inspected using TLS-aware HTTP clients.
4. **Web assessment** — when a web endpoint is identified, ReconKit checks HTTP security headers and gathers response-based technology hints from headers and a bounded response sample.
5. **TLS inspection** — recognized TLS endpoints are inspected for certificate metadata, trust status and the negotiated protocol and cipher.
6. **Optional DNS discovery** — subdomain wordlist enumeration is a separate command and is opt-in in the standard full profile.
7. **Reporting** — modules return structured dictionaries. The report layer renders terminal, JSON, Markdown or standalone HTML output.

## Usage profiles

| Entry point | Intended use | Modules |
|---|---|---|
| `reconkit TARGET` / `quick` | Fast first look | Common TCP ports, web headers and technology hints, TLS when detected |
| `reconkit` | Guided operation | Interactive selection of a profile or module |
| Advanced subcommands | Focused assessment and scripting | Ports, headers, subdomains, TLS or standard full scan |

Subdomain enumeration is not included in quick mode and must be requested explicitly in the full profile. This keeps the default workflow predictable and avoids generating unnecessary DNS traffic.

## Module boundaries

- `cli.py` — argument parsing, authorization gate and orchestration.
- `ports.py` — TCP connection scanning, service labels and conservative banner collection.
- `headers.py` — HTTP security-header checks and indicative scoring.
- `fingerprint.py` — bounded HTTP response sampling and technology signatures.
- `tls.py` — certificate metadata, verification result and negotiated TLS properties.
- `subdomains.py` — wordlist loading, DNS resolution and wildcard filtering.
- `report.py` — structured output renderers.
- `ui.py` — terminal formatting, status messages and progress display.

The modules are intentionally small and return structured data so that CLI output, reports and tests can evolve independently.

## Safety and reliability choices

- Every scan requires an explicit authorization flag; the interactive mode asks the operator to type `YES`.
- Port range endpoints are validated before expanding ranges.
- TCP connect timeouts and capped worker pools prevent unbounded connection waits or thread creation (500 TCP workers and 100 DNS workers maximum).
- Active HTTP probes are restricted to common web ports rather than sent to arbitrary open services.
- Technology fingerprinting reads at most 64 KiB of response content and labels matches with their evidence source.
- HTML report values are escaped before rendering.
- Subdomain discovery is opt-in in the full profile.
- No exploit execution, credential attacks, CVE claims or intrusive vulnerability checks are performed.

## Interpretation limits

ReconKit reports observations, not proof of security or vulnerability.

- A service banner can be hidden, altered or misleading.
- Technology signatures can produce false positives and should be manually validated.
- Header grades are indicative and do not replace a complete application security review.
- TLS output describes the protocol negotiated for the inspection connection. It does not enumerate every protocol version the server may support.
- Wildcard DNS filtering is heuristic and may not perfectly classify complex DNS setups.
- Parsing details from certificates that fail normal verification currently relies on a private CPython SSL helper; the supported Python matrix is tested in CI, but this remains a compatibility risk.

## Testing strategy

Tests use local TCP, HTTP and TLS services and mocked DNS/HTTP responses. They cover port parsing, safe banner behavior, IPv6 loopback where available, header scoring, TLS evaluation, report escaping, technology signatures and CLI workflows. CI tests Python 3.9–3.13, builds the package and runs a Windows smoke-test job.
