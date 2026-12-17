# ReconKit

[![CI](https://github.com/ikergarciaf/reconkit/actions/workflows/ci.yml/badge.svg)](https://github.com/ikergarciaf/reconkit/actions/workflows/ci.yml)
![Python 3.9+](https://img.shields.io/badge/python-3.9%2B-blue)
![Licencia: MIT](https://img.shields.io/badge/license-MIT-green)

*Read in [English](README.md).*

ReconKit es una herramienta ligera de reconocimiento desde terminal para la fase inicial de una auditoría de seguridad autorizada. Combina descubrimiento de puertos TCP, recogida prudente de banners, revisión de cabeceras HTTP, identificación de tecnologías web basada en respuestas, inspección de certificados TLS y enumeración DNS opcional de subdominios.

En tiempo de ejecución utiliza la biblioteca estándar de Python: no necesita dependencias externas obligatorias.

![ReconKit contra un laboratorio local](docs/demo.png)

> **Es obligatorio tener autorización.** Utiliza ReconKit únicamente contra sistemas propios o para los que tengas permiso explícito. Todos los escaneos requieren `--i-have-permission`; el modo interactivo solicita una confirmación expresa.

## Funcionalidades

- Escaneo TCP connect con identificación básica de servicios y recogida prudente de banners.
- Resolución de nombres IPv4 e IPv6.
- Auditoría de cabeceras HTTP con hallazgos explicados y puntuación orientativa.
- Indicadores de tecnologías basados en respuestas a partir de cabeceras HTTP y una muestra limitada de la respuesta.
- Inspección de certificado TLS, caducidad, confianza, protocolo y cifrado negociados.
- Descubrimiento opcional de subdominios mediante wordlist y filtrado DNS comodín básico.
- Informes en terminal, JSON, Markdown y HTML independiente.
- Menú interactivo, atajo directo por objetivo y subcomandos avanzados.
- Python 3.9+, Windows, Linux y macOS (según el entorno de red y Python).

## Instalación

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

Si PowerShell bloquea la activación, ejecuta esto en esa misma sesión:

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

## Formas de uso

### 1. Modo directo

Indica un dominio, IP o URL para ejecutar el perfil rápido:

```bash
reconkit example.com --i-have-permission
reconkit 192.168.1.10 --i-have-permission
reconkit https://example.com:8443 --i-have-permission
```

El modo rápido revisa puertos TCP comunes, audita cabeceras HTTP e identifica tecnologías si encuentra un servicio web, e inspecciona TLS en puertos reconocidos. No enumera subdominios por defecto.

### 2. Modo interactivo

Ejecuta el comando sin argumentos desde una terminal:

```bash
reconkit
```

Podrás elegir reconocimiento rápido, escaneo de puertos, cabeceras HTTP, descubrimiento de subdominios, inspección TLS o escaneo completo estándar. Antes de empezar, el menú solicita escribir `YES` para confirmar que tienes autorización.

### 3. CLI avanzada

```bash
# Puertos comunes
reconkit ports example.com --i-have-permission

# Puertos concretos e informe JSON
reconkit ports example.com -p 22,80,443,8000-8100 --i-have-permission -o puertos.json

# Cabeceras HTTP e indicadores de tecnologías
reconkit headers https://example.com --i-have-permission

# TLS en un puerto personalizado
reconkit tls example.com --port 8443 --i-have-permission

# Descubrimiento DNS opcional de subdominios
reconkit subdomains example.com --i-have-permission

# Escaneo completo estándar; subdominios opcionales
reconkit all example.com --i-have-permission

# Incluir subdominios en el escaneo completo
reconkit all example.com --include-subdomains --i-have-permission -o informe.html
```

### Opciones de salida

- `-o FICHERO`: guardar en `.json`, `.md` o `.html`.
- `--json`: imprimir JSON en stdout.
- `-q`: ocultar banner y mensajes de estado.
- `--no-color`: desactivar colores.
- `--threads N`: configurar trabajadores para escaneos TCP y DNS.
- `--timeout SEGUNDOS`: configurar el timeout de conexión TCP.
- `--no-banner`: omitir recogida de banners.
- `--insecure`: desactivar la verificación TLS en peticiones HTTP (solo para pruebas controladas).

Códigos de salida: `0` correcto, `1` fallo de un módulo, `2` uso incorrecto o falta de autorización, `130` interrupción.

## Informes

El informe HTML es un documento independiente preparado para compartir observaciones de una auditoría. Incluye puertos, hallazgos de cabeceras, evidencias de tecnologías, detalles TLS y módulos omitidos. JSON está pensado para automatización y procesamiento posterior.

Las tecnologías detectadas son **indicios, no pruebas concluyentes**. La puntuación de cabeceras es orientativa y no representa una evaluación completa de seguridad. Verifica manualmente los hallazgos.

## Seguridad y alcance

- ReconKit utiliza escaneo TCP connect; no es un escáner SYN.
- Las sondas HTTP HEAD en claro se limitan a puertos HTTP habituales; los puertos TLS se comprueban con clientes HTTPS, nunca con peticiones en claro.
- La identificación de servicios y tecnologías depende de respuestas observables y puede ser incompleta o engañosa.
- TLS informa del protocolo negociado; no afirma enumerar todas las versiones que admite el servidor.
- La lectura de campos de certificados que no superan la verificación utiliza actualmente una función privada de CPython; CI cubre las versiones compatibles, pero sigue siendo un posible riesgo de compatibilidad.
- La enumeración de subdominios genera consultas DNS por cada entrada de la wordlist y es opcional en el escaneo completo.
- Las coincidencias CVE, validación de exploits y pruebas intrusivas de vulnerabilidades quedan fuera del alcance.

## Desarrollo

Consulta [el documento de arquitectura](docs/ARCHITECTURE.md) para conocer los módulos, el flujo de ejecución, las decisiones de seguridad y las limitaciones conocidas.

```bash
python -m pip install -e ".[dev]"
pytest -q
```

Las pruebas utilizan servicios locales y no necesitan escanear objetivos públicos. Algunas pruebas TLS requieren OpenSSL y se omiten si no está disponible.

## Licencia

MIT. Consulta [LICENSE](LICENSE).
