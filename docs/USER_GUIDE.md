# moprix user guide

moprix is a lightweight command-line toolkit for the initial reconnaissance stage of an authorized security assessment. It collects observations; it does not exploit vulnerabilities or certify that a system is secure.

## Requirements

- Python 3.9 or newer.
- Windows, Linux or macOS.
- Network access to the authorized target.
- Explicit permission to assess the target.

## Install from source

### Windows PowerShell

```powershell
git clone https://github.com/ikergarciaf/moprix.git
cd moprix
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -e .
moprix --help
```

If script activation is blocked, allow it only for the current PowerShell process:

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

## Choose how to run it

### Direct target mode

```bash
moprix example.com --i-have-permission
moprix 192.0.2.10 --i-have-permission
```

A target without a subcommand starts the quick profile. It scans the configured common TCP ports and performs web/TLS checks when an appropriate service is identified. It does not enumerate subdomains.

### Interactive mode

```bash
moprix
```

Choose a scan type and enter the target. Before any scan, type `YES` to confirm that you have permission.

### Focused commands

```bash
moprix ports example.com --i-have-permission
moprix headers https://example.com --i-have-permission
moprix tls example.com --port 8443 --i-have-permission
moprix subdomains example.com --i-have-permission
moprix all example.com --include-subdomains --i-have-permission -o report.pdf
```

## Reports

Use `-o` to write a report. Supported extensions are `.pdf`, `.html`, `.json` and `.md`. PDF is the recommended deliverable and includes an executive summary, findings, evidence, remediation guidance and limitations. HTML can be opened locally in a browser. Use `--json` to print JSON to standard output for scripts.

## Important interpretation limits

- A TCP connect scan is not a SYN scan.
- Banners and technology signatures are clues, not proof; they can be hidden or spoofed.
- Header grades are indicative and are not a complete application security rating.
- TLS output reports the negotiated protocol, not every protocol version the server might support.
- Subdomain wordlist discovery sends DNS queries and should only be used within the authorized scope.
- moprix does not perform exploitation, credential attacks, CVE validation or intrusive vulnerability testing.

Always validate observations manually and keep written authorization and scope boundaries for every engagement.
