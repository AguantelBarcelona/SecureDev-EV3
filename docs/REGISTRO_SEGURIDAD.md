# Registro de seguridad · Sistema Alumnos

Estudiante: ____________________   Repositorio: ____________________   Fecha: __________

Completa este registro a medida que avanzas. Cada fila debe poder seguirse hasta un **build de Jenkins**
y un **commit** (usa el identificador `VULN-xx` en el mensaje del commit).

## 1. Revisiones de seguridad realizadas

| # | Etapa del SDLC | Herramienta / técnica | Build | Resultado (resumen) |
|---|---|---|---|---|
| R1 | Código (SAST) | Bandit en el pipeline | #__ | __ hallazgos High / __ Medium / __ Low |
| R2 | Dependencias (SCA) | pip-audit en el pipeline | #__ | __ vulnerabilidades en __ paquetes |
| R3 | Pruebas dinámicas (DAST) | OWASP ZAP sobre staging | #__ | __ High / __ Medium / __ Low |
| R4 | Revisión manual | Lectura de `app.py` | — | Se identificaron los hallazgos preliminares VULN-01 a VULN-06 de la sección 2. |
| R5 | Producción | Grafana + Prometheus | — | |

## 2. Vulnerabilidades identificadas y corregidas

| ID | Vulnerabilidad (CWE) | Detectada por | Ubicación | Riesgo | Corrección aplicada | Commit | Build que lo verifica |
|---|---|---|---|---|---|---|---|
| VULN-01 | XSS reflejado (CWE-79) | Revisión manual; confirmar con ZAP | `/hello` | Alto | Plantilla Jinja fija con escape automático de `name` | [SHA] | #__ |
| VULN-02 | Inyección SQL y fuga de errores (CWE-89, CWE-209) | Revisión manual; confirmar Bandit/ZAP | `/alumnos/buscar` | Alto | Consulta parametrizada y respuesta genérica ante errores | [SHA] | #__ |
| VULN-03 | Secretos fijos y MD5 (CWE-798, CWE-327) | Revisión manual; confirmar Bandit | Configuración y `/login` | Alto | Secretos aleatorios por entorno, hash de Werkzeug y verificación segura | [SHA] | #__ |
| VULN-04 | Intentos de login ilimitados (CWE-307) | Revisión manual | `/login` | Alto | Límite de cinco fallos por IP en 60 s; HTTP 429, métricas y registro | [SHA] | #__ |
| VULN-05 | Ausencia de protección CSRF (CWE-352) | Revisión manual; confirmar ZAP | Formulario `/login` | Medio | Token de sesión validado en servidor; cookies HttpOnly y SameSite Strict | [SHA] | #__ |
| VULN-06 | Cabeceras ausentes y modo debug (CWE-693, CWE-489) | Revisión manual; confirmar ZAP/Bandit | Respuestas HTTP, arranque | Medio/alto | CSP, X-Frame-Options, nosniff, Referrer-Policy, no-store y debug desactivado | [SHA] | #__ |

Los riesgos anteriores son una clasificación preliminar por revisión manual, no resultados de los escáneres. Completar los SHA y builds después de ejecutar. El laboratorio usa HTTP local: la cookie Secure se activa con HTTPS_ENABLED=1 cuando exista TLS; no se simula HTTPS. El rate limit es en memoria de un único worker, según el despliegue del anexo. Para producción real usar almacenamiento distribuido y gestión de secretos dedicada.

## 3. Resultados de OWASP ZAP

| Alerta de ZAP | Riesgo | URL de ejemplo | VULN relacionada | Cómo se mitiga | ¿Mitigada? Build |
|---|---|---|---|---|---|
| | | | | | |

## 4. Monitoreo e incidentes

| Hora | Panel / métrica de Grafana | Qué se observó | Entorno | Clasificación | Acción de respuesta | Verificación |
|---|---|---|---|---|---|---|
| | | | | | | |

## 5. Gestión de dependencias

| Paquete | Versión inicial | Vulnerabilidades (IDs) | Versión final | Origen del cambio (PR de Dependabot / manual) | ¿Pruebas, pip-audit y ZAP siguen OK? Build |
|---|---|---|---|---|---|
| Flask | 2.2.2 | | | | |
| Werkzeug | 2.2.2 | | | | |
| Jinja2 | 3.1.2 | | | | |
| gunicorn | 21.2.0 | | | | |
| prometheus-client | 0.17.1 | | | | |

## 6. Trazabilidad

Pega aquí (o adjunta) el `TRAZABILIDAD.md` del último build y completa un recorrido por cada actividad del pipeline:

| Actividad | Hallazgo | Build que lo detectó | Commit / PR que lo resolvió | Build que lo verificó | Versión en producción |
|---|---|---|---|---|---|
| Revisión de seguridad (Bandit) | | #__ | | #__ | |
| Prueba automatizada (OWASP ZAP) | | #__ | | #__ | |
| Gestión de dependencias (Dependabot) | | #__ | PR #__ | #__ | |

## 7. Política de seguridad del SDLC

- Diseño y desarrollo: revisión de cambios y amenazas; secretos fuera de Git; commits individuales VULN-xx.
- Integración: pytest verifica funcionalidad y regresiones; Bandit analiza código; pip-audit comprueba dependencias directas y transitivas; Dependabot propone PR para actualizaciones.
- Staging: OWASP ZAP genera informes de escaneo dinámico; los hallazgos High/Medium dejan el build inestable. Los resultados reales se archivan en Jenkins.
- Producción: solo se despliega cuando todas las etapas anteriores terminan con SUCCESS; se valida /health y /version. No se aprueba ni se oculta un hallazgo pendiente.
- Operación: Prometheus recolecta métricas cada cinco segundos; Grafana permite detectar fallos de login y solicitudes sospechosas. Se analiza, clasifica, contiene y verifica cada incidente. Las simulaciones son exclusivamente locales y autorizadas.
- Parcheo: revisar PR y CVE, ejecutar las pruebas y auditorías, documentar versión anterior y final, y verificar el build antes de considerar el riesgo mitigado. Registrar excepciones y riesgos residuales, si existen.
- Auditoría: conservar los reportes de Jenkins, los SHA, PR, versión de producción y evidencias numeradas. No publicar credenciales ni capturas que las contengan.

**Pendiente de ejecución:** completar los datos en blanco con resultados reales de Jenkins, GitHub, ZAP y Grafana. No afirmar que un hallazgo está mitigado sin evidencia de verificación.
