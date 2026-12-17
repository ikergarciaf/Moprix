"""Command line interface for ReconKit."""

from __future__ import annotations

import argparse
import ipaddress
import sys
from pathlib import Path
from urllib.parse import urlparse

from reconkit import __version__, completions, headers, ports, report, subdomains, tls, ui

BANNER = r"""
  ____                      _  __ _ _
 |  _ \ ___  ___ ___  _ __ | |/ /(_) |_
 | |_) / _ \/ __/ _ \| '_ \| ' / | | __|
 |  _ <  __/ (_| (_) | | | | . \ | | |_
 |_| \_\___|\___\___/|_| |_|_|\_\|_|\__|   v{v}
 Use only on systems you own or are authorized to test.
"""

# (port, scheme) in order of preference, used by `all` to decide which web port to audit.
WEB_PORTS = [(443, "https"), (80, "http"), (8443, "https"), (8080, "http"), (8000, "http")]
TLS_PORTS = (443, 8443)


def normalize_target(raw: str) -> str:
    """Accept 'example.com', 'https://example.com/path' or 'host:8080' and return the host."""
    raw = raw.strip()
    host = urlparse(raw if "://" in raw else "//" + raw).hostname
    if not host:
        raise ValueError(f"Invalid target: {raw!r}")
    return host


def is_ip(host: str) -> bool:
    try:
        ipaddress.ip_address(host)
        return True
    except ValueError:
        return False


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="reconkit", description="Modular recon toolkit for authorized testing.")
    p.add_argument("--version", action="version", version=f"reconkit {__version__}")
    sub = p.add_subparsers(dest="command", required=True)

    def common(sp):
        sp.add_argument("target", help="Domain, IP or URL")
        sp.add_argument("-o", "--output", help="Also write the report to a file (.json, .md or .html)")
        sp.add_argument("--json", action="store_true", help="Print the report as JSON to stdout")
        sp.add_argument("-q", "--quiet", action="store_true", help="No banner or status messages")
        sp.add_argument("--no-color", action="store_true", help="Disable colored output")
        sp.add_argument("--i-have-permission", action="store_true",
                        help="Confirm you are authorized to test this target")

    def port_opts(sp):
        sp.add_argument("-p", "--ports", help="e.g. 22,80,8000-8100 (default: common ports)")
        sp.add_argument("-t", "--timeout", type=float, default=1.0, help="Connect timeout in seconds")
        sp.add_argument("--no-banner", action="store_true", help="Skip banner grabbing")

    def http_opts(sp):
        sp.add_argument("--insecure", action="store_true", help="Skip TLS verification")

    def dns_opts(sp):
        sp.add_argument("-w", "--wordlist", help="Custom wordlist file")

    def threads_opt(sp):
        sp.add_argument("--threads", type=int, help="Worker threads (default: 100 ports, 50 DNS)")

    sp = sub.add_parser("ports", help="TCP port scan with banner grabbing")
    common(sp); port_opts(sp); threads_opt(sp)

    sp = sub.add_parser("headers", help="HTTP security header audit")
    common(sp); http_opts(sp)

    sp = sub.add_parser("subdomains", help="DNS subdomain brute force")
    common(sp); dns_opts(sp); threads_opt(sp)

    sp = sub.add_parser("tls", help="TLS and certificate inspection")
    common(sp)
    sp.add_argument("--port", type=int, default=443)

    sp = sub.add_parser("all", help="Run every module and build a full report")
    common(sp); port_opts(sp); http_opts(sp); dns_opts(sp); threads_opt(sp)

    sp = sub.add_parser("completion", help="Print a shell completion script")
    sp.add_argument("shell", choices=sorted(completions.SCRIPTS))
    return p


def write_output(data: dict, path: str) -> None:
    ext = Path(path).suffix.lower()
    renderers = {".json": report.to_json, ".md": report.to_markdown, ".html": report.to_html}
    if ext not in renderers:
        raise ValueError("Output file must end in .json, .md or .html")
    out = Path(path)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(renderers[ext](data), encoding="utf-8")


def pick_web_url(host: str, open_ports: list[dict]) -> str | None:
    """Choose a web endpoint: well-known web ports first, then any port whose banner said HTTP."""
    numbers = {p["port"] for p in open_ports}
    candidates = [(port, scheme) for port, scheme in WEB_PORTS if port in numbers]
    candidates += [(p["port"], "http") for p in open_ports
                   if p.get("service") == "http" and p["port"] not in numbers & {x for x, _ in WEB_PORTS}]
    if not candidates:
        return None
    port, scheme = candidates[0]
    default = (scheme == "https" and port == 443) or (scheme == "http" and port == 80)
    return f"{scheme}://{host}" + ("" if default else f":{port}")


def run(args: argparse.Namespace, host: str) -> dict:
    """Execute the selected modules and return the sections dict."""
    cmd, quiet = args.command, args.quiet
    sections: dict = {}
    skipped: list[str] = []

    if cmd in ("ports", "all"):
        port_list = ports.parse_ports(args.ports) if args.ports else None
        ui.status(f"Scanning {len(port_list or ports.TOP_PORTS)} ports on {host}...", quiet)
        progress = ui.Progress("ports", enabled=not quiet)
        sections["ports"] = ports.scan(host, port_list, timeout=args.timeout,
                                       threads=args.threads or 100,
                                       banners=not args.no_banner, progress=progress)
        progress.close()

    open_list = sections.get("ports", {}).get("open_ports", [])
    open_ports = {p["port"] for p in open_list}

    if cmd in ("headers", "all"):
        url = args.target if cmd == "headers" else pick_web_url(host, open_list)
        if url:
            ui.status(f"Auditing HTTP headers of {url}...", quiet)
            sections["headers"] = headers.audit(url, verify_tls=not args.insecure)
        else:
            skipped.append("headers: no web port open")

    if cmd in ("subdomains", "all"):
        if is_ip(host):
            if cmd == "subdomains":
                raise ValueError("Subdomain enumeration needs a domain name, not an IP address")
            skipped.append("subdomains: target is an IP address")
        else:
            words = subdomains.load_wordlist(args.wordlist)
            ui.status(f"Testing {len(words)} subdomain names...", quiet)
            progress = ui.Progress("subdomains", enabled=not quiet)
            sections["subdomains"] = subdomains.enumerate_subdomains(
                host, words, threads=args.threads or 50, progress=progress)
            progress.close()

    if cmd == "tls":
        ui.status("Inspecting TLS...", quiet)
        sections["tls"] = tls.inspect(host, args.port)
    elif cmd == "all":
        tls_port = next((p for p in TLS_PORTS if p in open_ports), None)
        if tls_port:
            ui.status(f"Inspecting TLS on port {tls_port}...", quiet)
            sections["tls"] = tls.inspect(host, tls_port)
        else:
            skipped.append("tls: no TLS port open")

    if skipped:
        sections["skipped"] = skipped
    return sections


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)

    if args.command == "completion":
        print(completions.SCRIPTS[args.shell], end="")
        return 0

    ui.setup(False if args.no_color else None)
    if not args.quiet:
        print(ui.cyan(BANNER.format(v=__version__)), file=sys.stderr)

    if not args.i_have_permission:
        ui.warn("Add --i-have-permission to confirm you are authorized to test this target.")
        return 2

    try:
        host = normalize_target(args.target)
        if args.output and Path(args.output).suffix.lower() not in (".json", ".md", ".html"):
            raise ValueError("Output file must end in .json, .md or .html")
        sections = run(args, host)
    except (ValueError, FileNotFoundError) as exc:
        ui.error(str(exc))
        return 2
    except KeyboardInterrupt:
        print(file=sys.stderr)
        ui.warn("Interrupted.")
        return 130

    data = report.build(host, **sections)
    if args.json:
        print(report.to_json(data))
    else:
        print(report.to_terminal(data))
    if args.output:
        write_output(data, args.output)
        ui.status(f"Report written to {args.output}", args.quiet)

    # A single-module run that failed outright returns a non-zero exit code (useful in scripts).
    failed = args.command != "all" and any(
        isinstance(v, dict) and v.get("error") for v in sections.values())
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
