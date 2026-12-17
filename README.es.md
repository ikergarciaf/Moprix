# Reconza

<p align="center">
  <img src="docs/logo.svg" alt="Reconza — herramienta de reconocimiento de red autorizado" width="760">
</p>

<p align="center">
  <a href="https://github.com/ikergarciaf/reconza/actions/workflows/ci.yml"><img src="https://github.com/ikergarciaf/reconza/actions/workflows/ci.yml/badge.svg" alt="CI"></a>
  <img src="https://img.shields.io/badge/Python-3.9%2B-3776AB?logo=python&logoColor=white" alt="Python 3.9+">
  <img src="https://img.shields.io/badge/Licencia-MIT-22c55e" alt="Licencia MIT">
  <img src="https://img.shields.io/badge/Dependencias%20runtime-Ninguna-0f766e" alt="Sin dependencias de ejecución">
</p>

[English](README.md) · **Español** · [Guía de uso](docs/GUIA_USUARIO.md) · [User guide](docs/USER_GUIDE.md)

Reconza es una herramienta ligera de terminal para la fase inicial de reconocimiento de una auditoría de seguridad **autorizada**. Permite identificar servicios TCP expuestos, revisar cabeceras de seguridad web, detectar indicios tecnológicos a partir de respuestas HTTP, inspeccionar certificados TLS y descubrir subdominios de forma opcional.

Está desarrollada en Python y utiliza la biblioteca estándar durante la ejecución. No necesita dependencias externas obligatorias.

> [!IMPORTANT]
> Utiliza Reconza únicamente contra sistemas propios o para los que tengas permiso explícito. Todos los escaneos requieren `--i-have-permission`; el modo interactivo solicita una confirmación expresa. Es responsabilidad del operador definir y respetar el alcance autorizado.

## Funcionalidades

| Capacidad | Qué hace |
|---|---|
| Descubrimiento TCP | Escaneo TCP connect, etiquetas de servicio y recogida prudente de banners |
| IPv4 / IPv6 | Resuelve nombres y admite objetivos IPv4 e IPv6 |
| Auditoría HTTP | Revisa cabeceras de seguridad y explica directivas ausentes o débiles |
| Indicios tecnológicos | Analiza cabeceras observables y una muestra limitada de HTML |
| Inspección TLS | Examina metadatos del certificado, confianza, protocolo y cifrado negociados |
| Descubrimiento DNS | Enumeración opcional de subdominios mediante wordlist y filtrado comodín básico |
| Informes | Salida en terminal, JSON, Markdown y HTML independiente |

Reconza está orientada al reconocimiento inicial: **no** es un framework de explotación, un escáner de vulnerabilidades ni un sustituto de Nmap.

## Instalación

### Windows (PowerShell)

```powershell
git clone https://github.com/ikergarciaf/reconza.git
cd reconza
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -e .
reconza --help
```

Si PowerShell bloquea la activación, permite la ejecución solo en el proceso actual:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

### Linux / macOS

```bash
git clone https://github.com/ikergarciaf/reconza.git
cd reconza
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e .
reconza --help
```

### Instalación con pipx

```bash
pipx install git+https://github.com/ikergarciaf/reconza.git
```

## Formas de uso

Reconza ofrece tres formas de trabajar, según el nivel de control que necesites.

### 1. Modo directo — empezar rápidamente

Indica un dominio, dirección IP o URL. Reconza selecciona automáticamente el perfil rápido:

```bash
reconza example.com --i-have-permission
reconza 192.0.2.10 --i-have-permission
reconza https://example.com:8443 --i-have-permission
```

El perfil rápido comprueba puertos TCP comunes, audita cabeceras HTTP y recopila indicios tecnológicos cuando identifica un servicio web. Inspecciona TLS en puertos TLS reconocidos. No enumera subdominios por defecto.

### 2. Modo interactivo

Ejecuta el comando sin argumentos desde una terminal:

```bash
reconza
```

Podrás elegir reconocimiento rápido, escaneo de puertos, cabeceras HTTP, descubrimiento de subdominios, inspección TLS o escaneo completo estándar. Antes de empezar, el menú solicita escribir `YES` para confirmar la autorización.

### 3. Comandos avanzados

Utiliza comandos específicos para ejecutar un módulo o controlar sus opciones:

```bash
# Escaneo TCP
reconza ports example.com --i-have-permission

# Seleccionar puertos y guardar JSON
reconza ports example.com -p 22,80,443,8000-8100 --i-have-permission -o puertos.json

# Cabeceras HTTP e indicios tecnológicos
reconza headers https://example.com --i-have-permission

# Inspección TLS en un puerto personalizado
reconza tls example.com --port 8443 --i-have-permission

# Descubrimiento DNS opcional de subdominios
reconza subdomains example.com --i-have-permission

# Escaneo completo estándar (los subdominios siguen siendo opcionales)
reconza all example.com --i-have-permission

# Incluir subdominios y exportar un informe HTML
reconza all example.com --include-subdomains --i-have-permission -o informe.html
```

### Opciones útiles

| Opción | Descripción |
|---|---|
| `-o FICHERO` | Guardar informe `.json`, `.md` o `.html` |
| `--json` | Imprimir JSON procesable por scripts |
| `-p PUERTOS` | Seleccionar puertos, por ejemplo `22,80,443,8000-8100` |
| `--threads N` | Configurar el número de trabajadores |
| `--timeout SEGUNDOS` | Tiempo máximo de conexión TCP |
| `--no-banner` | Omitir recogida de banners |
| `-q` | Ocultar banner y mensajes de estado |
| `--no-color` | Desactivar colores de terminal |
| `--insecure` | Desactivar verificación TLS en peticiones HTTP (solo pruebas controladas) |

Códigos de salida: `0` correcto, `1` fallo de módulo, `2` uso incorrecto o falta de autorización, `130` interrupción.

## Informes

El informe HTML es un documento independiente preparado para compartir observaciones de una auditoría. Incluye puertos detectados, hallazgos de cabeceras, evidencias tecnológicas, detalles TLS y módulos omitidos. JSON está pensado para automatización y análisis posterior.

## Límites de interpretación y seguridad

- Reconza utiliza escaneo TCP connect; no es un escáner SYN.
- Las sondas HTTP en claro se limitan a puertos HTTP comunes. Los servicios TLS se inspeccionan con clientes compatibles con TLS.
- Los banners y las firmas tecnológicas son indicios, no pruebas. Pueden estar ocultos, incompletos o falsificados.
- Las calificaciones de cabeceras son orientativas; no representan una evaluación completa de seguridad.
- El informe TLS muestra el protocolo negociado, no todas las versiones que podría admitir el servidor.
- La búsqueda de subdominios genera consultas DNS por cada entrada de la wordlist y es opcional en el escaneo completo.
- Reconza no ejecuta exploits, ataques de credenciales, validación de CVE ni comprobaciones intrusivas de vulnerabilidades.

Consulta las [notas de arquitectura y diseño](docs/ARCHITECTURE.md) · [versión en español](docs/ARQUITECTURA.md) para conocer los módulos, las decisiones de implementación y las limitaciones conocidas.

## Desarrollo

```bash
python -m pip install -e ".[dev]"
python -m pytest -q
```

Las pruebas utilizan servicios TCP, HTTP y TLS locales y respuestas DNS/HTTP simuladas. No necesitan escanear sistemas públicos. CI cubre Python 3.9–3.13 y Windows.

Guía para contribuir: [Español](CONTRIBUTING.es.md) · [English](CONTRIBUTING.md).  
Política de seguridad: [Español](SECURITY.es.md) · [English](SECURITY.md).

## Autor

Creado y mantenido por **Iker García Fernández**.

- GitHub: [@ikergarciaf](https://github.com/ikergarciaf)
- Incidencias y propuestas: [GitHub Issues](https://github.com/ikergarciaf/reconza/issues)

## Licencia

MIT. Consulta [LICENSE](LICENSE).
