# AGENTS.md · N8 Audiodescripción y subtítulos como subcontratista

| Qué | Dónde / comando |
|---|---|
| Muestras (3 clips × EN/ES) desde PP6 | `python scripts/muestras.py` → `web/muestras/` |
| Tarifas, plazos y costo interno | `ad/tarifas.py`, `python scripts/costo_interno.py` |
| Página para socios | `python scripts/build_site.py` → `site/` (Vercel `n08-audiodescripcion-subcontratista`, Root Directory `site`) |
| Verificación | `python scripts/verify_site.py` → `verificacion/resultados.json` |
| Pruebas | `python -m unittest discover -s tests -t .` |
| Proveedores a contactar (investigados) | `negocio/PROVEEDORES.md` |

## Reglas
- **Prohibido sin aprobación de Jeremy:** enviar mensajes, registrarse en portales, aceptar términos, firmar.
- El material de los clientes nunca se publica ni se usa para entrenar modelos; se borra a los 30 días.
- Sin clonar voces de personas reales sin consentimiento escrito. Si un cliente prohíbe IA o voces sintéticas, se respeta.
- Atribución CC BY 3.0 de Sintel en todas las muestras.
