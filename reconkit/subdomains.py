"""Subdomain enumeration via DNS wordlist brute force."""

from __future__ import annotations

import socket
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

DEFAULT_WORDLIST = Path(__file__).resolve().parent / "data" / "subdomains.txt"

BUILTIN_WORDS = [
    "www", "mail", "ftp", "dev", "test", "staging", "api", "admin", "portal", "vpn",
    "blog", "shop", "app", "git", "ns1", "ns2", "smtp", "imap", "cdn", "static",
]


def load_wordlist(path: str | Path | None = None) -> list[str]:
    """Load words from `path`, or from the bundled list. A missing custom file is an error."""
    p = Path(path) if path else DEFAULT_WORDLIST
    try:
        text = p.read_text(encoding="utf-8", errors="ignore")  # also works for /dev/stdin, <(...)
    except OSError as exc:
        if path:
            raise FileNotFoundError(f"Cannot read wordlist {path}: {exc.strerror}") from exc
        return list(BUILTIN_WORDS)
    words = [w.strip() for w in text.splitlines()]
    return [w for w in dict.fromkeys(words) if w and not w.startswith("#")]


def resolve(fqdn: str) -> list[str]:
    try:
        infos = socket.getaddrinfo(fqdn, None, proto=socket.IPPROTO_TCP)
        return sorted({i[4][0] for i in infos})
    except (socket.gaierror, UnicodeError):
        return []


def enumerate_subdomains(domain: str, words: list[str] | None = None,
                         threads: int = 50, progress=None) -> dict:
    words = words if words is not None else load_wordlist()
    names = [f"{w}.{domain}" for w in words]

    # Wildcard DNS detection: a random label resolving means every name "exists".
    wildcard = resolve(f"reconkit-nonexistent-9f3a1c.{domain}")

    resolved: dict[str, list[str]] = {}
    pool = ThreadPoolExecutor(max_workers=max(1, min(threads, len(names) or 1, 100)))
    try:
        futures = {pool.submit(resolve, n): n for n in names}
        for done, fut in enumerate(as_completed(futures), 1):
            resolved[futures[fut]] = fut.result()
            if progress:
                progress(done, len(names))
    except KeyboardInterrupt:
        pool.shutdown(wait=False, cancel_futures=True)
        raise
    finally:
        pool.shutdown(wait=True)

    found = []
    for name in names:
        ips = resolved.get(name, [])
        if not ips:
            continue
        if wildcard and set(ips) == set(wildcard):
            continue
        found.append({"subdomain": name, "ips": ips})
    return {
        "domain": domain,
        "tested": len(names),
        "wildcard_dns": bool(wildcard),
        "found": sorted(found, key=lambda r: r["subdomain"]),
    }
