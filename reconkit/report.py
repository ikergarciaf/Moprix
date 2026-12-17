"""Report generation: terminal, JSON, Markdown and HTML."""

from __future__ import annotations

import html
import json
from datetime import datetime, timezone

from reconkit import ui


def build(target: str, **sections) -> dict:
    data = {"target": target, "generated": datetime.now(timezone.utc).isoformat(timespec="seconds")}
    data.update({k: v for k, v in sections.items() if v is not None})
    return data


def to_json(data: dict) -> str:
    return json.dumps(data, indent=2, ensure_ascii=False)


def _port_info(p: dict) -> str:
    if p.get("version"):
        return p["version"]
    return p["banner"].splitlines()[0][:70] if p.get("banner") else ""


# ---------- Markdown ----------

def to_markdown(data: dict) -> str:
    lines = [f"# ReconKit report: {data.get('target', '')}", "",
             f"_Generated: {data.get('generated', '')}_", ""]

    ports = data.get("ports")
    if ports:
        lines += ["## Open ports", ""]
        if ports.get("error"):
            lines.append(f"Error: {ports['error']}")
        elif ports["open_ports"]:
            lines += ["| Port | Service | Info |", "|---|---|---|"]
            for p in ports["open_ports"]:
                lines.append(f"| {p['port']} | {p['service']} | `{_port_info(p).replace('|', '/')}` |")
        else:
            lines.append(f"No open ports found ({ports.get('scanned', 0)} scanned).")
        lines.append("")

    hdr = data.get("headers")
    if hdr:
        lines += ["## HTTP security headers", ""]
        if hdr.get("error"):
            lines.append(f"Error: {hdr['error']}")
        else:
            lines.append(f"**Grade {hdr['grade']}** (score {hdr['score']}/100) for {hdr['url']}")
            lines.append("")
            for f in hdr["findings"]:
                lines.append(f"- **{f['severity'].upper()}** `{f['header']}` {f['status']}: {f['detail']}")
        lines.append("")

    subs = data.get("subdomains")
    if subs:
        lines += ["## Subdomains", ""]
        if subs["found"]:
            lines += ["| Subdomain | IPs |", "|---|---|"]
            lines += [f"| {s['subdomain']} | {', '.join(s['ips'])} |" for s in subs["found"]]
        else:
            lines.append(f"None found ({subs['tested']} tested).")
        if subs.get("wildcard_dns"):
            lines += ["", "> Wildcard DNS detected; wildcard answers were filtered out."]
        lines.append("")

    tls = data.get("tls")
    if tls:
        lines += ["## TLS", ""]
        if tls.get("error"):
            lines.append(f"Error: {tls['error']}")
        else:
            lines.append(f"- Protocol: {tls['protocol']}, cipher: {tls['cipher']}")
            lines.append(f"- Subject: {tls.get('subject')}, issuer: {tls.get('issuer')}")
            lines.append(f"- Expires: {tls.get('not_after')} ({tls.get('days_left')} days left)")
            lines.append(f"- Trusted by default CA store: {'yes' if tls.get('trusted') else 'no'}")
            for f in tls["findings"]:
                lines.append(f"- **{f['severity'].upper()}**: {f['issue']}")
        lines.append("")

    if data.get("skipped"):
        lines += ["## Skipped", ""] + [f"- {s}" for s in data["skipped"]] + [""]
    return "\n".join(lines)


# ---------- HTML ----------

def to_html(data: dict) -> str:
    body = html.escape(to_markdown(data))
    title = html.escape(str(data.get("target", "")))
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>ReconKit report: {title}</title>
<style>
body{{font-family:ui-monospace,Menlo,Consolas,monospace;max-width:900px;margin:2rem auto;
padding:0 1rem;background:#0d1117;color:#c9d1d9}}
pre{{white-space:pre-wrap;line-height:1.55}}
</style></head><body><pre>{body}</pre></body></html>
"""


# ---------- Terminal ----------

def _grade_color(grade: str):
    return ui.green if grade in "AB" else ui.yellow if grade == "C" else ui.red


def to_terminal(data: dict) -> str:
    out = [ui.bold(f"Target: {data.get('target', '')}"), ui.dim(f"Generated {data.get('generated', '')}"), ""]

    ports = data.get("ports")
    if ports:
        out.append(ui.bold(ui.blue("== Open ports ==")))
        if ports.get("error"):
            out.append(ui.red(f"  {ports['error']}"))
        elif ports["open_ports"]:
            out.append(ui.dim(f"  {'PORT':<8}{'SERVICE':<15}INFO"))
            for p in ports["open_ports"]:
                out.append(f"  {ui.green(str(p['port']).ljust(8))}{p['service']:<15}{_port_info(p)}")
        else:
            out.append(f"  No open ports found ({ports.get('scanned', 0)} scanned).")
        out.append("")

    hdr = data.get("headers")
    if hdr:
        out.append(ui.bold(ui.blue("== HTTP security headers ==")))
        if hdr.get("error"):
            out.append(ui.red(f"  {hdr['error']}"))
        else:
            out.append(f"  {hdr['url']}  ->  grade {_grade_color(hdr['grade'])(hdr['grade'])} "
                       f"({hdr['score']}/100)")
            for f in hdr["findings"]:
                out.append(f"  {ui.severity(f['severity'], 8)} {f['header']} {f['status']}: {f['detail']}")
        out.append("")

    subs = data.get("subdomains")
    if subs:
        out.append(ui.bold(ui.blue("== Subdomains ==")))
        if subs["found"]:
            for s in subs["found"]:
                out.append(f"  {ui.green(s['subdomain'])}  {', '.join(s['ips'])}")
        else:
            out.append(f"  None found ({subs['tested']} tested).")
        if subs.get("wildcard_dns"):
            out.append(ui.yellow("  Wildcard DNS detected; wildcard answers were filtered out."))
        out.append("")

    tls = data.get("tls")
    if tls:
        out.append(ui.bold(ui.blue("== TLS ==")))
        if tls.get("error"):
            out.append(ui.red(f"  {tls['error']}"))
        else:
            out.append(f"  {tls['protocol']}  {tls['cipher']}")
            out.append(f"  subject={tls.get('subject')}  issuer={tls.get('issuer')}")
            out.append(f"  expires {tls.get('not_after')} ({tls.get('days_left')} days left)  "
                       f"trusted={'yes' if tls.get('trusted') else 'no'}")
            if not tls["findings"]:
                out.append(ui.green("  No issues found."))
            for f in tls["findings"]:
                out.append(f"  {ui.severity(f['severity'], 8)} {f['issue']}")
        out.append("")

    for s in data.get("skipped", []):
        out.append(ui.dim(f"  skipped: {s}"))
    return "\n".join(out)
