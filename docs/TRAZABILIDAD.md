# Registro de trazabilidad - Sistema Alumnos

Cada fila la agrega Jenkins al terminar un build (`scripts/trazabilidad.py`).

| Build | Fecha (UTC) | Versión | Commit | Mensaje del commit | Pruebas | Bandit H/M/L | pip-audit | ZAP H/M/L | Resultado | Producción |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 2026-12-04 19:41 | 1.0.1+85e4336 | `85e4336` | CI: integrar Bandit, pip-audit, ZAP, staging, gate y Dependabot | n/a | n/a | n/a | n/a | ABORTED | no desplegado |
| 2 | 2026-12-04 19:42 | 1.0.2+85e4336 | `85e4336` | CI: integrar Bandit, pip-audit, ZAP, staging, gate y Dependabot | 9/9 OK | 2/2/1 | 20 vuln. | n/a | FAILURE | no desplegado |
| 3 | 2026-12-04 19:52 | 1.0.3+85e4336 | `85e4336` | CI: integrar Bandit, pip-audit, ZAP, staging, gate y Dependabot | 9/9 OK | 2/2/1 | 20 vuln. | 3/3/1 | UNSTABLE | no desplegado |
| 4 | 2026-12-04 20:02 | 1.0.4+5db904e | `5db904e` | DOCS: registrar hallazgos preliminares y politica SDLC | 12/12 OK | 0/0/0 | 20 vuln. | 0/0/0 | UNSTABLE | no desplegado |
| 5 | 2026-12-04 20:11 | 1.0.5+5fc4c30 | `5fc4c30` | Merge pull request #7 from AguantelBarcelona/dependabot/pip/pip-46d05f | 12/12 OK | 0/0/0 | 0 vuln. | 0/0/0 | SUCCESS | 1.0.5+5fc4c30 |
| 6 | 2026-12-04 20:14 | 1.0.6+104f7d8 | `104f7d8` | Merge pull request #2 from AguantelBarcelona/dependabot/pip/prometheus | 12/12 OK | 0/0/0 | 0 vuln. | 0/0/0 | SUCCESS | 1.0.6+104f7d8 |
| 7 | 2026-12-04 20:23 | 1.0.7+104f7d8 | `104f7d8` | Merge pull request #2 from AguantelBarcelona/dependabot/pip/prometheus | 12/12 OK | 0/0/0 | 0 vuln. | 0/0/0 | SUCCESS | 1.0.7+104f7d8 |
