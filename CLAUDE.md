@AGENTS.md

## Flujo de trabajo obligatorio: revisión antes de entregar

Cada vez que escribas o modifiques código, antes de entregárselo al usuario:

1. **Escritura**: implementá el cambio y verificalo vos mismo (compilar, probar los escenarios de la HU).
2. **Revisión**: invocá al subagente `revisor-codigo` (definido en `admin/.claude/agents/revisor-codigo.md`). Pasale la HU completa (reglas y criterios de aceptación), qué implementaste y la lista de archivos tocados.
3. **¿Hay mejoras?**
   - Veredicto **CAMBIOS REQUERIDOS** (hay hallazgos BLOQUEANTES o IMPORTANTES) → volvé al paso 1 y corregilos. Si no estás de acuerdo con un hallazgo, no lo apliques, pero explicá por qué en la entrega.
   - Veredicto **APROBADO** → entregá el código.
4. **Entrega**: resumí lo implementado, qué rondas de revisión hubo y qué se corrigió en cada una, y las SUGERENCIAS que quedaron sin aplicar.

Límite: como máximo **3 rondas** de revisión. Si después de la tercera sigue habiendo hallazgos, entregá igual e indicá claramente lo que quedó pendiente.

No hace falta revisar cambios que no son código (documentación, este archivo, respuestas a preguntas).
