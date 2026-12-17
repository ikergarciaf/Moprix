"""TCP connect port scanner with banner grabbing and basic service identification."""

from __future__ import annotations

import re
import socket
from concurrent.futures import ThreadPoolExecutor, as_completed

# Common services, used for labelling open ports.
COMMON_SERVICES = {
    21: "ftp", 22: "ssh", 23: "telnet", 25: "smtp", 53: "dns", 80: "http",
    110: "pop3", 111: "rpcbind", 135: "msrpc", 139: "netbios", 143: "imap",
    443: "https", 445: "smb", 465: "smtps", 587: "submission", 993: "imaps",
    995: "pop3s", 1433: "mssql", 1521: "oracle", 2049: "nfs", 3306: "mysql",
    3389: "rdp", 5432: "postgresql", 5900: "vnc", 6379: "redis",
    8000: "http-alt", 8080: "http-proxy", 8443: "https-alt", 9200: "elasticsearch",
    27017: "mongodb",
}

TOP_PORTS = sorted(COMMON_SERVICES)


def parse_ports(spec: str) -> list[int]:
    """Parse '22,80,8000-8100' into a sorted list of unique ports."""
    ports: set[int] = set()
    for part in spec.split(","):
        part = part.strip()
        if not part:
            continue
        if "-" in part:
            start_s, end_s = part.split("-", 1)
            start, end = int(start_s), int(end_s)
            if start > end:
                raise ValueError(f"Invalid range: {part}")
            ports.update(range(start, end + 1))
        else:
            ports.add(int(part))
    if not ports:
        raise ValueError("No ports given")
    if min(ports) < 1 or max(ports) > 65535:
        raise ValueError("Ports must be between 1 and 65535")
    return sorted(ports)


def _clean(data: bytes) -> str:
    """Decode a banner; return '' if it is mostly binary (e.g. a TLS alert)."""
    if not data:
        return ""
    text = data.decode("latin-1").replace("\r", "")
    bad = sum(1 for ch in text if not (ch.isprintable() or ch == "\n"))
    if bad > len(text) * 0.3:
        return ""
    return "".join(ch if (ch.isprintable() or ch == "\n") else "." for ch in text).strip()[:300]


def grab_banner(sock: socket.socket, host: str, timeout: float) -> str:
    """Read a banner. Servers that talk first (SSH, FTP, SMTP) answer passively;
    otherwise send a harmless HTTP HEAD probe, which most web servers answer."""
    try:
        sock.settimeout(min(timeout, 0.6))
        data = sock.recv(512)
        if data:
            return _clean(data)
    except (socket.timeout, OSError):
        pass
    try:
        sock.settimeout(timeout)
        sock.sendall(f"HEAD / HTTP/1.0\r\nHost: {host}\r\nUser-Agent: ReconKit\r\n\r\n".encode())
        return _clean(sock.recv(512))
    except (socket.timeout, OSError):
        return ""


def identify(banner: str) -> tuple[str | None, str]:
    """Return (service, version) guessed from a banner. Either may be empty/None."""
    if not banner:
        return None, ""
    m = re.match(r"SSH-[\d.]+-(\S+)", banner)
    if m:
        return "ssh", m.group(1)
    if banner.startswith("HTTP/"):
        m = re.search(r"^Server:\s*(.+)$", banner, re.I | re.M)
        return "http", m.group(1).strip() if m else ""
    m = re.match(r"220[ -](.*)", banner)
    if m:
        text = m.group(1).strip()
        low = text.lower()
        service = "smtp" if "smtp" in low else "ftp" if "ftp" in low else None
        return service, text[:80]
    return None, ""


def scan_port(host: str, port: int, timeout: float = 1.0, banners: bool = True) -> dict | None:
    """Return a result dict if the port is open, else None."""
    try:
        with socket.create_connection((host, port), timeout=timeout) as sock:
            banner = grab_banner(sock, host, timeout) if banners else ""
    except (socket.timeout, OSError):
        return None
    service = COMMON_SERVICES.get(port, "unknown")
    guessed, version = identify(banner)
    if guessed and service == "unknown":
        service = guessed
    return {"port": port, "state": "open", "service": service, "version": version, "banner": banner}


def scan(host: str, ports: list[int] | None = None, timeout: float = 1.0,
         threads: int = 100, banners: bool = True, progress=None) -> dict:
    """Scan `host` and return a structured result. `progress(done, total)` is optional."""
    ports = ports or TOP_PORTS
    try:
        ip = socket.gethostbyname(host)
    except socket.gaierror as exc:
        return {"host": host, "ip": None, "error": f"DNS resolution failed: {exc}", "open_ports": []}

    found = []
    pool = ThreadPoolExecutor(max_workers=max(1, min(threads, len(ports))))
    try:
        futures = [pool.submit(scan_port, ip, p, timeout, banners) for p in ports]
        for done, fut in enumerate(as_completed(futures), 1):
            result = fut.result()
            if result:
                found.append(result)
            if progress:
                progress(done, len(ports))
    except KeyboardInterrupt:
        pool.shutdown(wait=False, cancel_futures=True)
        raise
    finally:
        pool.shutdown(wait=True)
    return {"host": host, "ip": ip, "scanned": len(ports),
            "open_ports": sorted(found, key=lambda r: r["port"])}
