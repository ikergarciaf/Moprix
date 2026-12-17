# ReconKit

[![CI](https://github.com/ikergarciaf/reconkit/actions/workflows/ci.yml/badge.svg)](https://github.com/ikergarciaf/reconkit/actions/workflows/ci.yml)
![Python 3.9+](https://img.shields.io/badge/python-3.9%2B-blue)
![License: MIT](https://img.shields.io/badge/license-MIT-green)

*Read in [English](README.md).*

Una herramienta de terminal para el primer paso de un pentest: averiguar qué expone un objetivo. Escanea puertos, lee banners de servicios, puntúa las cabeceras de seguridad HTTP, busca subdominios por fuerza bruta e inspecciona certificados TLS. Está hecha en Python puro, sin dependencias externas, así que se instala en cualquier sitio donde haya Python.

![ReconKit contra un laboratorio local de pruebas](docs/demo.png)

*La captura es salida real de un laboratorio de usar y tirar en localhost (un banner SSH falso, un servidor HTTPS que se hace pasar por nginx y un certificado autofirmado).*

> **Úsala solo contra sistemas tuyos o con permiso escrito para auditarlos.** Escanear puertos sin autorización es ilegal en muchos países. Para que no se olvide, todos los comandos se niegan a ejecutarse si no pasas `--i-have-permission`.

> ReconKit está en desarrollo activo. Las API y los formatos de salida pueden cambiar entre versiones.

## Instalación

### Linux (recomendado: clonar el repositorio)

```bash
git clone https://github.com/ikergarciaf/reconkit.git
cd reconkit
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e .
reconkit --help
```

Para actualizar:

```bash
cd reconkit
git pull --ff-only
python -m pip install -e .
```

Para mantener ReconKit aislado y disponible en el PATH:

```bash
pipx install git+https://github.com/ikergarciaf/reconkit.git
```

`pipx` la deja aislada y pone `reconkit` en tu PATH. Con `pip install` normal también funciona. Si prefieres no instalar nada, usa Docker:

```bash
git clone https://github.com/ikergarciaf/reconkit.git && cd reconkit
docker build -t reconkit .
docker run --rm reconkit ports scanme.nmap.org --i-have-permission
```

Autocompletado con Tab para bash o zsh, si te apetece:

```bash
eval "$(reconkit completion bash)"    # o: reconkit completion zsh
```

## Qué hace

| Comando | Para qué sirve |
|---|---|
| `ports` | Escaneo TCP connect, lectura de banners, detección de servicio y versión |
| `headers` | Revisa HSTS, CSP, X-Frame-Options y compañía, y da una nota de A a F |
| `subdomains` | Fuerza bruta DNS con una wordlist, filtrando el DNS comodín |
| `tls` | Caducidad del certificado, emisor, protocolo, cifrado y si un cliente normal confiaría en él |
| `all` | Lo ejecuta todo. Las comprobaciones web y TLS solo se lanzan si aparece un puerto adecuado abierto |

## Ejemplos

```bash
# Puertos comunes, con versiones de servicio
reconkit ports 192.168.1.10 --i-have-permission

# Todos los puertos, 300 hilos, guardado en JSON
reconkit ports 10.0.0.5 -p 1-65535 --threads 300 --i-have-permission -o ports.json

# Auditoría de cabeceras (vale una URL completa)
reconkit headers https://example.com --i-have-permission

# Subdominios con tu propia wordlist
reconkit subdomains example.com -w wordlists/big.txt --i-have-permission

# TLS en un puerto no estándar
reconkit tls 10.0.0.5 --port 8443 --i-have-permission

# Todo junto, en un informe HTML
reconkit all example.com --i-have-permission -o informe.html

# Encadenarlo con otras herramientas
reconkit ports 10.0.0.5 --json -q --i-have-permission | jq '.ports.open_ports[].port'
```

Opciones comunes a todos los comandos:

- `-o FICHERO` guarda un informe; la extensión decide el formato (`.json`, `.md` o `.html`)
- `--json` imprime JSON por stdout en lugar de la tabla
- `-q` oculta el banner y los mensajes de estado
- `--no-color` desactiva los colores (también se respeta `NO_COLOR`)

Códigos de salida: `0` correcto, `1` falló un módulo (por ejemplo, el nombre no resolvió), `2` uso incorrecto, `130` interrumpido con Ctrl+C.

Si necesitas un sitio legal donde practicar, `scanme.nmap.org` permite escaneos suaves de forma explícita, y DVWA, Metasploitable o los laboratorios con VPN de TryHackMe y HackTheBox están pensados para esto.

## Cómo funciona

Algunas decisiones que merece la pena explicar:

**Banners.** Algunos servicios hablan primero (SSH, FTP, SMTP), así que el escáner simplemente escucha un momento. Los servidores web callan hasta que se les pregunta, así que si no llega nada envía un `HEAD /` normal y lee la respuesta. Con el banner se etiquetan los puertos desconocidos y se extrae la versión.

**Nota de las cabeceras.** La puntuación está en `analyze_headers()`, una función pura que recibe un diccionario y devuelve hallazgos. No toca la red, lo que la hace fácil de testear. Un `frame-ancestors` dentro de la CSP se acepta en lugar de `X-Frame-Options`, y no se exige HSTS a los objetivos que solo usan HTTP.

**DNS comodín.** Antes de probar la wordlist, la herramienta resuelve un nombre aleatorio que no puede existir. Si responde, el dominio tiene un registro comodín y cualquier intento parecería un acierto, así que esas respuestas se descartan.

**TLS.** Hace dos handshakes. El primero no verifica nada, para poder leer certificados caducados o autofirmados. El segundo es una conexión verificada normal, y solo su resultado decide la marca `trusted`.

## Limitaciones

- Es un escáner de conexión completa, no SYN como `nmap -sS`. No necesita root, pero es más lento y deja más rastro en los logs.
- La detección de versiones solo lee banners. Un servidor que los oculte o los falsee no se identificará bien.
- Leer certificados que no pasan la verificación depende de `ssl._ssl._test_decode_cert`, una función privada de la biblioteca estándar. El CI corre en Python 3.9 a 3.13 para detectar si deja de funcionar.
- La wordlist de subdominios incluida es corta (unos 60 nombres). Para un trabajo real, trae una más grande.

## Desarrollo

```bash
git clone https://github.com/ikergarciaf/reconkit.git && cd reconkit
pip install -e .[dev]
pytest
```

Los tests levantan sus propios servidores TCP, HTTP y TLS en localhost, así que no necesitan red. El test de TLS genera un certificado con `openssl` y se salta si no está instalado. Hay una página de manual en `man/reconkit.1`.

Estructura:

```
reconkit/
  ports.py        escaneo de puertos, banners, identificación de servicios
  headers.py      auditoría de cabeceras
  subdomains.py   fuerza bruta DNS
  tls.py          inspección de certificados
  report.py       salida en terminal, JSON, Markdown y HTML
  cli.py          argumentos y orquestación
```

## Hoja de ruta

- Cruzar las versiones detectadas con la base de CVEs del NVD
- Descubrir subdominios con los logs de Certificate Transparency
- Fingerprinting de tecnologías web
- Escaneo UDP y un modo `asyncio`

Los cambios hasta ahora están en [CHANGELOG.md](CHANGELOG.md).

## Licencia

MIT, ver [LICENSE](LICENSE).
