# Arquitectura de MopriX

## Propósito

MopriX está diseñada para la fase inicial y no intrusiva de reconocimiento de una auditoría de seguridad autorizada. Recopila observaciones que ayudan a comprender los servicios expuestos y la configuración web antes de realizar comprobaciones manuales más profundas.

No es un escáner de vulnerabilidades, un framework de explotación ni un sustituto de Nmap.

## Flujo de ejecución

1. **Entrada y alcance** — la CLI normaliza un dominio, una IP o una URL. La herramienta no verifica la autorización; el operador debe disponer de permiso explícito.
2. **Resolución del objetivo** — el escáner TCP utiliza el resolvedor del sistema y admite IPv4 e IPv6.
3. **Descubrimiento de servicios** — las conexiones TCP identifican puertos accesibles. Los servicios que envían datos espontáneamente pueden proporcionar un banner. Las sondas HTTP HEAD en claro se limitan a puertos HTTP habituales; HTTPS utiliza clientes compatibles con TLS.
4. **Auditoría web** — el módulo de cabeceras revisa políticas HTTP y el módulo de evaluación web comprueba atributos de cookies, comportamiento CORS y métodos anunciados por OPTIONS mediante una petición GET y otra OPTIONS. No sigue redirecciones ni envía formularios. El fingerprinting analiza una muestra limitada de respuesta.
5. **Inspección TLS** — los endpoints TLS reconocidos se inspeccionan para obtener metadatos del certificado, estado de confianza y protocolo/cifrado negociados.
6. **Descubrimiento DNS opcional** — la enumeración de subdominios mediante wordlist es un comando separado y opcional en el perfil completo.
7. **Informes** — los módulos devuelven estructuras de datos que se representan en terminal, JSON, Markdown, HTML independiente o PDF.

## Perfiles de uso

| Entrada | Uso previsto | Módulos |
|---|---|---|
| `moprix OBJETIVO` / `quick` | Primera revisión rápida | Puertos TCP comunes, cabeceras e indicios web, TLS si se detecta |
| `moprix` | Uso guiado | Selección interactiva de perfil o módulo |
| Subcomandos avanzados | Auditoría focalizada y automatización | Puertos, cabeceras, web, subdominios, TLS o escaneo completo |

La enumeración de subdominios no se incluye en el modo rápido y debe solicitarse explícitamente en el perfil completo. Así se evitan consultas DNS innecesarias.

## Separación de módulos

- `cli.py` — argumentos, autorización y orquestación.
- `ports.py` — conexiones TCP, etiquetas de servicio y recogida prudente de banners.
- `headers.py` — revisión de cabeceras HTTP y puntuación orientativa.\n- `web_assessment.py` — comprobaciones de cookies, CORS y métodos HTTP con peticiones limitadas.
- `fingerprint.py` — muestreo limitado de respuestas HTTP y firmas tecnológicas.
- `tls.py` — metadatos de certificados, verificación y propiedades TLS negociadas.
- `subdomains.py` — carga de wordlists, resolución DNS y filtrado wildcard.
- `report.py` — generación de informes.
- `ui.py` — formato de terminal, mensajes y progreso.

Los módulos son pequeños y devuelven datos estructurados para que la CLI, los informes y las pruebas puedan evolucionar por separado.

## Decisiones de seguridad y fiabilidad

- La CLI no verifica autorización ni aplica un control técnico de alcance. El operador debe obtener permiso explícito y respetar los límites acordados.
- Los extremos de rangos de puertos se validan antes de expandirlos.
- Los timeouts TCP y los grupos de trabajadores limitados evitan esperas y creación de hilos sin control (máximo 500 trabajadores TCP y 100 DNS).
- Las sondas HTTP activas en claro se limitan a puertos HTTP habituales.
- La identificación tecnológica lee como máximo 64 KiB de respuesta y etiqueta la evidencia que justifica cada coincidencia.
- Los valores de los informes HTML se escapan antes de renderizarse.
- La enumeración de subdominios es opcional en el perfil completo.\n- El módulo `web` no sigue redirecciones, no envía formularios y no modifica datos de la aplicación.
- No se ejecutan exploits, ataques de credenciales, afirmaciones CVE ni comprobaciones intrusivas.

## Límites de interpretación

MopriX informa de observaciones, no demuestra que exista o no exista una vulnerabilidad.

- Un banner puede estar oculto, alterado o ser engañoso.
- Las firmas tecnológicas pueden producir falsos positivos y deben validarse manualmente.
- Las calificaciones de cabeceras son orientativas y no sustituyen una auditoría completa.
- TLS informa del protocolo negociado en esa conexión; no enumera todas las versiones que podría admitir el servidor.
- El filtrado DNS wildcard es heurístico y puede no clasificar correctamente configuraciones complejas.
- La lectura de campos de certificados que no superan la verificación utiliza actualmente una función privada de CPython; CI prueba las versiones compatibles, pero sigue existiendo un riesgo de compatibilidad.

## Estrategia de pruebas

Las pruebas utilizan servicios TCP, HTTP y TLS locales y respuestas DNS/HTTP simuladas. Cubren el análisis de puertos, sondas seguras, IPv6 cuando está disponible, cabeceras, TLS, escape de informes, firmas tecnológicas y flujos CLI. CI prueba Python 3.9–3.13, construye el paquete y ejecuta pruebas en Windows.
