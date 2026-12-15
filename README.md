# Harto · Seeker de open calls — Residencias de artistas en Europa

Estado: **37 fuentes activas en vigilancia y 7 calls en seguimiento**
(2026-12-13, tras ampliar el scope a petición de Sergio: administraciones
públicas, museos/centros de Barcelona y Cataluña, fundaciones privadas y
bancos, y ONGs/redes europeas, además de las fuentes que pasó Sergio).
Calls: ARCHAIVE `urgente` (2026-12-14), Lluerna 2027 `pendiente_verificar`
(cierre indicado 2026-12-21, sin confirmar en la web oficial), Narva NART
(2026-12-28), Hangar 2027-28 (2027-01-24), Culture Moves Europe movilidad
individual (corte 2027-01-31, rodante), SAC curatorial (2027-01-31, no
artistas) y MACBA investigación permanente. Chequeo diario programado sobre
las 08:00 Europe/Madrid. No se inventará ninguna call: cada fila del
dashboard debe venir de una fuente verificable con su link.
Descartadas tras verificar: VidaCaixa (sin convocatorias de arte; cubierta
vía Fundación la Caixa), Fundación Juan March, Fundación Repsol, Museu
Picasso y ACVic para vigilancia diaria.

## Objetivo

Dashboard que se actualiza **una vez al día** con las open calls vigentes de residencias
de artistas en **Barcelona / Europa**, para arte, estudio de arte y arte digital,
con el link de la convocatoria y dónde postular.

## Alcance (filtros de inclusión)

- Tipo: residencia de artista (con o sin estudio), programa de estudio/producción,
  residencia de arte digital / new media. Becas o premios solo si incluyen residencia.
- Geografía: Barcelona y Cataluña primero; resto de España y Europa después.
- Disciplinas: arte contemporáneo, artes visuales, estudio de arte, arte digital,
  new media, arte + tecnología/IA si encaja con el perfil.
- Vigencia: solo calls con deadline futuro o convocatoria permanente/rodante.
  Las vencidas pasan a estado `cerrada` y salen de la vista principal.
- Excluir: cursos pagos sin beca, residencias con fee alto sin dotación
  (marcarlas aparte si aparecen, no mezclarlas con las financiadas).

## Fuentes a vigilar

Se cargan en `data/sources.json` a medida que Sergio pase archivos y links.
Cada fuente se registra con: nombre, URL, tipo, frecuencia de revisión,
última revisión y notas. Tipos previstos:

1. **Fuentes de Sergio** (prioridad): links y archivos que pase por WhatsApp —
   se registran tal cual en `incoming/` y se extraen sus URLs a `sources.json`.
2. **Agregadores de open calls** de residencias (los que traigan sus fuentes;
   se añaden solo tras verificarlos, no de memoria).
3. **Instituciones y centros de arte/residencia** en Barcelona, Cataluña y Europa
   (páginas de convocatorias de cada centro).
4. **Boletines / newsletters** si Sergio pasa alguno (se revisa el archivo o el link).

Regla: ninguna fuente entra al seeker sin URL verificada abriéndola.

## Campos por call (registro del dashboard)

| Campo | Descripción |
|---|---|
| `id` | Identificador estable (slug organización + año) para deduplicar |
| `titulo` | Título de la convocatoria |
| `organizacion` | Quién convoca |
| `ciudad` / `pais` | Dónde es la residencia |
| `disciplina` | Arte / estudio / arte digital / new media (puede ser múltiple) |
| `tipo` | Residencia, estudio, producción, investigación… |
| `deadline` | Fecha límite (con hora y zona si la fuente la da) |
| `periodo_residencia` | Fechas o duración de la estancia |
| `dotacion` | Beca, honorarios, alojamiento, estudio, viajes, producción — lo que incluya |
| `fee_postulacion` | Costo de postular, si existe |
| `elegibilidad` | Quién puede postular (edad, nacionalidad/residencia, trayectoria, idioma) |
| `requisitos` | Portfolio, proyecto, cartas, etc. (resumen) |
| `link_call` | URL oficial de la convocatoria |
| `donde_postular` | URL o vía exacta de postulación (formulario, plataforma, email) |
| `fuente` | De qué fuente salió (nombre + URL) |
| `estado` | `nueva` · `vigente` · `por_cerrar` (≤14 días) · `urgente` (≤48 h) · `pendiente_verificar` (detectada vía agregador, sin bases oficiales confirmadas) · `cerrada` · `postulada` · `descartada` |
| `fecha_detectada` | Cuándo la vio el seeker por primera vez |
| `ultima_verificacion` | Cuándo se comprobó por última vez que sigue abierta |
| `notas` | Observaciones (encaje con el perfil, dudas, etc.) |

Plantilla vacía en `data/calls.json` y cabecera CSV en `data/calls.csv`.

## Seeker diario (automatización propuesta, a activar con las fuentes)

1. Revisar cada fuente activa de `sources.json` una vez al día.
2. Extraer convocatorias nuevas y cambios (deadline, cierre) de las ya conocidas.
3. Deduplicar por `id` + `link_call`: la misma call en dos fuentes = una sola fila,
   conservando la fuente oficial como principal.
4. Verificar vigencia: deadline pasado → `cerrada`; ≤14 días → `por_cerrar`.
5. Actualizar el dashboard y avisar solo de novedades: calls nuevas y cierres próximos.
6. Si una fuente falla o cambia de estructura, anotarlo en su registro y avisar,
   sin rellenar huecos con datos inventados.

Criterio estratégico (del PDF del Institut Ramon Llull que pasó Sergio):
presentarse a convocatorias también expone la obra a programadores y
comisarios aunque no se gane; valorar formatos viajables y su logística, y
priorizar relaciones a largo plazo con instituciones. No descartar una call
solo por baja probabilidad si da visibilidad ante programadores relevantes.

Dashboard visible para el cliente: HTML estático generado por
`build_dashboard.py` en `dashboard/index.html`, listo para desplegar gratis
(ver `DEPLOY.md`: Cloudflare Pages recomendado, con deploy hook/webhook para
republicar tras cada chequeo diario; alternativas Netlify, Vercel Hobby y
GitHub Pages).

## Dashboard (vistas previstas)

- **Resumen**: nº de calls vigentes, nuevas hoy, cierran en ≤14 días, por país/disciplina.
- **Tabla principal**: ordenada por deadline; filtros por ciudad/país, disciplina,
  estado y dotación; cada fila con link a la call y botón/enlace de postulación.
- **Ficha por call**: todos los campos, requisitos y notas.
- **Fuentes**: lista de fuentes vigiladas, última revisión y estado de cada una.
- **Archivo**: cerradas, postuladas y descartadas (no se borran, para no re-detectarlas).

## Cómo cargar lo que Sergio pase

1. Archivos y links que lleguen por WhatsApp se guardan/registran en `incoming/`
   con fecha y origen.
2. De cada archivo/link se extraen las URLs → se verifican abriéndolas →
   entran a `data/sources.json` (tipo, frecuencia, notas).
3. Primera corrida del seeker sobre esas fuentes → primeras filas reales en
   `data/calls.json` → se levanta el dashboard con datos reales.
4. Recién entonces se programa la corrida diaria.
