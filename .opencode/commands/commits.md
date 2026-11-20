---
description: Propone commits atómicos con sus archivos para stagear
---

Revisá los cambios pendientes del repositorio y proponé commits atómicos que dejen el trabajo trazable. Seguí la convención de `AGENTS.md` (sección «Commit Types Cheatsheet»): `type(scope): descripción` en español y minúsculas, con `feat`, `fix`, `refactor`, `test`, `docs`, `chore`, `style`, `build` o `ci` según lo que realmente hace cada cambio; no uses `feat` por defecto.

Reglas:

- Un commit por cambio lógico y cohesivo: no mezcles refactor, tests, documentación ni temas distintos.
- Para cada commit, indicá el mensaje exacto y la lista de archivos a stagear.
- Si un archivo contiene hunks de temas distintos, señalalo y explicá qué hunk corresponde a cada commit y cuál conviene separar antes de stagear.
- Si hay archivos que no deberían versionarse, cambios ajenos a la tarea o artefactos ignorados, mencionalo aparte.
- No ejecutes `git add`, `git commit` ni ningún otro comando de Git, y no des los comandos: entregá solo mensajes y archivos.
- No inventes datos, hashes ni archivos: verificá el estado real antes de proponer.

$ARGUMENTS
