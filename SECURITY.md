# Seguridad

## Cómo reportar un problema

No abras un issue público. Usa el reporte privado de GitHub:
[Report a vulnerability](https://github.com/JacoboJacome/groundwork/security/advisories/new).
Incluye qué archivo, cómo se reproduce y qué impacto tiene. Intento responder en una semana.

## Qué cuenta

Groundwork se ejecuta dentro de Claude Code y deja archivos en repositorios ajenos, así que importa todo
lo que pueda terminar en el equipo o en el repo de quien la usa:

- `scripts/sembrar.py` y los ganchos de `.githooks/`: escritura fuera del destino, ejecución de
  comandos inesperados, archivos que se cuelan en git.
- Las plantillas de CI: permisos de más, acciones sin fijar, secretos expuestos.
- Las instrucciones de `SKILL.md` y `references/`: cualquier texto que lleve al agente a filtrar
  secretos o datos, desactivar controles o ejecutar algo que la persona no pidió.

Solo se mantiene la última versión de `main`.

## Contribuciones

Los PR son bienvenidos. Antes de fusionar uno, se revisa el diff completo, con especial cuidado en
scripts, ganchos, flujos de CI e instrucciones para el agente, y el CI debe estar en verde.

---

**English:** please report vulnerabilities privately through
[GitHub's private reporting](https://github.com/JacoboJacome/groundwork/security/advisories/new), not in
public issues. Only the latest `main` is supported.
