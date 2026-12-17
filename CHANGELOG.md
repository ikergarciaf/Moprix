# Changelog

## 0.2.0

- Banner grabbing now falls back to an HTTP `HEAD` probe, so web servers on any port get identified; versions are parsed from SSH, HTTP, FTP and SMTP banners
- TLS inspection also performs a verified handshake and reports whether the certificate is trusted
- `all` only runs header and TLS checks when a matching port is open, and skips subdomains for IP targets
- Targets can be given as URLs (`https://host:8443/path`)
- Colored output, progress counter, `--json`, `-q`, `--no-color`, meaningful exit codes, clean Ctrl+C handling
- Bash and zsh completion, man page, Dockerfile, GitHub Actions CI
- Fixed: the default wordlist was not included when installing the package
- Fixed: wordlists passed as `/dev/stdin` or `<(...)` were rejected
- Fixed: severity labels lost their alignment when colors were on

## 0.1.0

- First version: port scan, header audit, subdomain brute force, TLS inspection, JSON/Markdown/HTML reports
