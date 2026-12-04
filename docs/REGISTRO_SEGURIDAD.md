# Registro de seguridad · Sistema Alumnos

Estudiante: Jairo Huaman (nombre según Git; verificar nombre académico completo)  
Repositorio: https://github.com/AguantelBarcelona/SecureDev-EV3  
Fecha: 04/12/2026

## 1. Revisiones de seguridad realizadas

| # | Etapa del SDLC | Herramienta / técnica | Build | Resultado |
|---|---|---|---|---|
| R1 | Código (SAST) | Bandit | #3 → #7 | 2 altos, 2 medios y 1 bajo → 0 hallazgos en el análisis final |
| R2 | Dependencias (SCA) | pip-audit | #3 → #7 | 20 vulnerabilidades en 5 paquetes → ninguna conocida detectada |
| R3 | Staging (DAST) | OWASP ZAP 2.16.1 | #3 → #7 | 3 altas, 3 medias, 1 baja → 0 altas, medias y bajas; 2 informativas |
| R4 | Revisión manual | Código `app.py` y commits VULN-01 a VULN-06 | #3 → #7 | Correcciones registradas; pruebas funcionales y de regresión: 9 → 12 aprobadas según Jenkins |
| R5 | Producción | Grafana + Prometheus | Posterior a #7 | Alerta Normal → Firing; 31 intentos fallidos, 26 bloqueos HTTP 429 según simulador; disponibilidad 1 |

El build #2 falló por un archivo de secreto ZAP montado como directorio. Se generaron los archivos locales mediante `preparar-secretos.ps1`, se recrearon los servicios conservando sus volúmenes y se verificó la API de ZAP. El build #3 completó el análisis y quedó UNSTABLE, sin desplegar a producción. Los builds #5, #6 y #7 aparecen exitosos en Jenkins; #7 corresponde a la validación final observada.

## 2. Vulnerabilidades identificadas y corregidas

| ID | Vulnerabilidad (CWE) | Detectada por | Ubicación | Riesgo | Corrección aplicada | Commit | Verificación |
|---|---|---|---|---|---|---|---|
| VULN-01 | XSS reflejado y alerta DOM (CWE-79) | Revisión manual / ZAP | `/hello` | Alto | Plantilla Jinja fija y escape automático de entrada | `2b3a794` | #7; simulador no detecta ejecución de script |
| VULN-02 | Inyección SQL y fuga de errores (CWE-89, CWE-209) | Bandit B608 / ZAP / revisión manual | `/alumnos/buscar` | Alto | Consulta parametrizada y respuesta genérica ante errores | `04e5ee9` | #7; simulador sin devolución de datos internos |
| VULN-03 | Secretos fijos y MD5 (CWE-798, CWE-327) | Bandit B324 / revisión manual | Configuración y `/login` | Alto | Secretos por entorno, hash seguro y verificación con Werkzeug | `dcc9706` | #7; Bandit sin hallazgos |
| VULN-04 | Intentos ilimitados de login (CWE-307) | Revisión manual | `/login` | Alto | Límite de cinco fallos por IP en 60 s, respuesta 429 y métricas | `ea1479a` | #7; simulador: 26 bloqueos de 31 intentos |
| VULN-05 | Ausencia de CSRF (CWE-352) | ZAP / revisión manual | Formularios | Medio | Token de sesión validado en servidor, cookies HttpOnly y SameSite Strict | `2a50c6f` | #7; alerta CSRF ausente |
| VULN-06 | Cabeceras ausentes y modo debug (CWE-693, CWE-489) | Bandit B201 / B104, ZAP y revisión manual | Respuestas HTTP y arranque | Medio/alto | CSP, X-Frame-Options, nosniff, Referrer-Policy, no-store, debug desactivado | `bc57712` | #7; sin alertas de cabeceras ni hallazgos Bandit |

Los riesgos son la clasificación del registro manual; pueden diferir de la severidad de Bandit. El JSON inicial contabilizó además un hallazgo bajo no detallado en el reporte de texto filtrado; el reporte final registra cero. Las pruebas de regresión se incorporaron en `344f954`. El laboratorio utiliza HTTP local; la cookie Secure se habilita con `HTTPS_ENABLED=1` al disponer de TLS. El límite de intentos usa memoria de un único worker: para producción real se recomienda almacenamiento distribuido, TLS y gestión dedicada de secretos. No se afirma ausencia absoluta de vulnerabilidades fuera del alcance de estas pruebas.

## 3. Resultados de OWASP ZAP

| Alerta inicial (#3) | Riesgo | URL / ámbito | VULN | Mitigación | Verificación #7 |
|---|---|---|---|---|---|
| Cross Site Scripting (DOM Based) | Alto | `/hello` | VULN-01 | Escape de entrada en plantilla | No detectada |
| Cross Site Scripting (Reflected) | Alto | `/hello` | VULN-01 | Escape automático Jinja | No detectada |
| SQL Injection | Alto | `/alumnos/buscar` | VULN-02 | Consultas parametrizadas | No detectada |
| Absence of Anti-CSRF Tokens | Medio | Formularios | VULN-05 | Token CSRF | No detectada |
| CSP Header Not Set | Medio | Respuestas HTTP | VULN-06 | Content-Security-Policy | No detectada |
| Missing Anti-clickjacking Header | Medio | Respuestas HTTP | VULN-06 | X-Frame-Options | No detectada |
| X-Content-Type-Options Header Missing | Bajo | Respuestas HTTP | VULN-06 | nosniff | No detectada |

El análisis final sobre `http://jenkins:5001` registró 0 High, 0 Medium, 0 Low y 2 Informational: Session Management Response Identified (2 URLs) y User Agent Fuzzer (1 URL). Se conservan como observaciones informativas, no como vulnerabilidades confirmadas. Evidencias: `reports/zap-report.html` y `reports/zap-resumen.txt`, builds #3 y #7.

## 4. Monitoreo e incidentes

| Hora local (aprox.) | Métrica / panel | Observación | Clasificación | Respuesta | Verificación |
|---|---|---|---|---|---|
| 17:55 | Estado producción, logins fallidos | up=1; 0 fallos | Operación normal | Monitorización con Prometheus y Grafana | Dashboard inicial |
| 18:04–18:07 | `login_fallidos_total` | 31 intentos, ninguno exitoso; 26 respuestas HTTP 429 según simulador | Simulación autorizada de fuerza bruta | Rate limit; bloqueo de intentos excedentes | Alerta Firing y aumento de logins en Grafana |
| 18:04–18:07 | Pruebas SQLi y XSS | No se devolvieron datos internos; el script no se ejecutaría | Simulación de ataques web | Parametrización SQL y escape de HTML | Salida del simulador del laboratorio |
| 18:07 | Estado producción | up=1 durante la simulación | Disponibilidad mantenida | Se verifica que no se interrumpió el servicio | Dashboard posterior al incidente |

Alerta `Intentos de acceso sospechosos`: consulta `sum(increase(login_fallidos_total{job="produccion"}[5m]))`, umbral >5, evaluación cada minuto, sin período pendiente. Se observó Normal antes y Firing después. Se usó la política de notificación predeterminada; no se verificó envío de correo. Los paneles de solicitudes sospechosas y HTTP 429 mostraron cero en la captura posterior, aunque el simulador registró 26 bloqueos; por tanto los bloqueos se acreditan con la salida del simulador y no con dichos gráficos. El retorno posterior a Normal debe verificarse en Grafana si se desea acreditar el cierre temporal de la alerta.

## 5. Gestión de dependencias

| Paquete | Versión inicial | IDs detectados (#3) | Versión final | Origen | Verificación |
|---|---|---|---|---|---|
| Flask | 2.2.2 | CVE-2023-30861, CVE-2026-27205 | 3.1.3 | PR #7 | #7, sin vulnerabilidades conocidas |
| Werkzeug | 2.2.2 | CVE-2023-25577, CVE-2023-23934, CVE-2023-46136, CVE-2025-66221, CVE-2024-49766, CVE-2026-21860, CVE-2024-34069, CVE-2026-27199, CVE-2024-49767, CVE-2026-102598 | 3.1.9 | PR #7 | #7, sin vulnerabilidades conocidas |
| Jinja2 | 3.1.2 | CVE-2024-22195, CVE-2025-27516, CVE-2024-34064, CVE-2024-56326, CVE-2024-56201 | 3.1.6 | PR #7 | #7, sin vulnerabilidades conocidas |
| gunicorn | 21.2.0 | CVE-2024-1135, CVE-2024-6827 | 22.0.0 | PR #7 | #7, sin vulnerabilidades conocidas |
| pytest | 8.3.4 | CVE-2025-71176 | 9.0.3 | PR #7 | #7, sin vulnerabilidades conocidas |
| prometheus-client | 0.17.1 | Ninguno | 0.26.0 | PR #2 | #7, sin vulnerabilidades conocidas |

Dependabot quedó habilitado mediante `.github/dependabot.yml`, alertas y actualizaciones de seguridad. Generó siete PR. Se revisaron los cambios del PR agrupado #7 y se fusionó (`5fc4c30`); después se resolvió el conflicto del PR #2 conservando las versiones corregidas y se fusionó (`104f7d8`). Se comprobaron `requirements.txt` y `requirements-dev.txt` y la sincronización con `origin/main`. El pipeline final ejecutó pytest, Bandit, pip-audit y ZAP antes de desplegar. No fue necesario fusionar los PR duplicados. La auditoría no garantiza que no existan vulnerabilidades desconocidas.

## 6. Trazabilidad

| Actividad | Hallazgo | Build detección | Commit / PR | Build verificación | Revisión de producción |
|---|---|---|---|---|---|
| Revisión SAST | 5 hallazgos | #3 | `dcc9706`, `04e5ee9`, `bc57712` y otros VULN | #7: 0 | `104f7d8` |
| DAST | 7 tipos de alerta de riesgo | #3 | `2b3a794`, `04e5ee9`, `2a50c6f`, `bc57712` | #7: 0 altas/medias/bajas | `104f7d8` |
| Gestión de dependencias | 20 vulnerabilidades / 5 paquetes | #3 | PR #7 (`5fc4c30`) y PR #2 (`104f7d8`) | #7: 0 conocidas | `104f7d8` |
| Pruebas | 9 pruebas originales | #3 | `344f954` | #7: pipeline exitoso; 12 pruebas en tendencia de Jenkins | `104f7d8` |
| Monitoreo | Intentos de acceso anómalos | Después de #7 | `ea1479a` y alerta Grafana | Simulación: 26 bloqueos, up=1 | Revisión final del código `104f7d8` |

Historial relevante: `37ab196` base vulnerable; `85e4336` CI de seguridad; `2b3a794`, `04e5ee9`, `dcc9706`, `ea1479a`, `2a50c6f`, `bc57712` mitigaciones; `344f954` pruebas; `5db904e` registro preliminar; `5fc4c30` y `104f7d8` fusiones de Dependabot. Jenkins conserva artefactos por build, incluido `TRAZABILIDAD.md`. La revisión de código corresponde al HEAD final reportado; la cadena exacta devuelta por `/version` debe comprobarse directamente. Registro automático: [artefacto de trazabilidad del build #7](http://localhost:8080/job/SecureDev-EV3/7/artifact/). El enlace es local al laboratorio.

## 7. Política de seguridad del SDLC

- Diseño y desarrollo: revisión de cambios y amenazas; secretos fuera de Git; commits individuales VULN-xx.
- Integración: pytest verifica funcionalidad y regresiones; Bandit analiza código; pip-audit comprueba dependencias; Dependabot propone actualizaciones por PR.
- Staging: OWASP ZAP genera informes; hallazgos High/Medium dejan el build inestable. Se archivan los resultados reales.
- Producción: se despliega solo tras superar los controles; se comprueban disponibilidad y versión. No se ocultan hallazgos.
- Operación: Prometheus y Grafana permiten detectar fallos de login y solicitudes sospechosas; se analiza, clasifica, contiene y verifica cada incidente. Las simulaciones son exclusivamente locales y autorizadas.
- Parcheo: revisar PR y CVE, verificar pruebas y auditorías, documentar versiones anterior y final y riesgos residuales.
- Auditoría: conservar reportes, SHA, PR y evidencias numeradas; no divulgar credenciales. El repositorio permanece privado y debe concederse acceso de lectura al evaluador cuando corresponda.

**Conclusión:** los análisis finales observados no reportaron hallazgos Bandit, vulnerabilidades conocidas de dependencias ni alertas ZAP de riesgo alto, medio o bajo. El pipeline permitió el despliegue y la simulación demostró bloqueo de intentos y detección de actividad anómala sin pérdida de disponibilidad observada. Los hallazgos informativos y las limitaciones de monitorización se mantienen explícitamente documentados.
