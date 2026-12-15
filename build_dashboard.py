#!/usr/bin/env python3
"""Genera dashboard/index.html (estatico, listo para desplegar) desde data/*.json.

Uso: python3 build_dashboard.py
El HTML es autocontenido (datos incrustados) y no incluye notas internas
de las fuentes; muestra las calls ordenadas por deadline con filtros.
"""
import json
import pathlib
from datetime import date

BASE = pathlib.Path(__file__).resolve().parent
calls = json.loads((BASE / "data/calls.json").read_text(encoding="utf-8"))["calls"]
sources = json.loads((BASE / "data/sources.json").read_text(encoding="utf-8"))["fuentes"]

# Vista cliente: sin campos internos
public_calls = []
for c in calls:
    public_calls.append({k: c.get(k) for k in (
        "id", "titulo", "organizacion", "ciudad", "pais", "disciplina", "tipo",
        "deadline", "periodo_residencia", "dotacion", "fee_postulacion",
        "elegibilidad", "requisitos", "link_call", "donde_postular",
        "estado", "fecha_detectada", "ultima_verificacion", "notas")})
public_sources = [{"nombre": s["nombre"], "url": s["url"],
                   "ultima_revision": s.get("ultima_revision")}
                  for s in sources if s.get("activa", True)]

data = {"actualizado": date.today().isoformat(),
        "calls": public_calls, "fuentes": public_sources}

html = """<!DOCTYPE html>
<html lang="es"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Open calls · Residencias de artistas en Europa</title>
<style>
:root{--bg:#111418;--card:#1a1f26;--txt:#e8ebef;--mut:#9aa5b1;--acc:#e8b34b;--bad:#e4572e;--ok:#3fa46a;--warn:#d9a441}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--txt);font:16px/1.5 system-ui,sans-serif}
.wrap{max-width:980px;margin:0 auto;padding:24px 16px 64px}
h1{font-size:26px;margin:8px 0 4px}.sub{color:var(--mut);margin:0 0 20px}
.kpis{display:flex;gap:12px;flex-wrap:wrap;margin-bottom:20px}
.kpi{background:var(--card);border-radius:12px;padding:12px 16px;min-width:130px}
.kpi b{font-size:24px;display:block}.kpi span{color:var(--mut);font-size:13px}
.filters{display:flex;gap:8px;flex-wrap:wrap;margin-bottom:16px}
select,input{background:var(--card);color:var(--txt);border:1px solid #2c333d;border-radius:8px;padding:8px 10px}
.card{background:var(--card);border-radius:14px;padding:18px;margin-bottom:14px;border-left:4px solid var(--acc)}
.card.urgente{border-left-color:var(--bad)}.card.pendiente_verificar{border-left-color:var(--warn)}
.badge{display:inline-block;font-size:12px;font-weight:700;letter-spacing:.04em;text-transform:uppercase;
 padding:2px 8px;border-radius:99px;background:#2c333d;color:var(--txt)}
.badge.urgente{background:var(--bad);color:#fff}.badge.pendiente_verificar{background:var(--warn);color:#111}
.badge.vigente,.badge.nueva{background:var(--ok);color:#fff}
h2{font-size:19px;margin:8px 0 4px}.meta{color:var(--mut);font-size:14px}
dl{display:grid;grid-template-columns:150px 1fr;gap:4px 12px;margin:12px 0;font-size:14px}
dt{color:var(--mut)}dd{margin:0;white-space:pre-wrap}
a{color:var(--acc)} .btn{display:inline-block;background:var(--acc);color:#111;font-weight:700;
 padding:8px 14px;border-radius:8px;text-decoration:none;margin-right:8px}
.btn.ghost{background:transparent;color:var(--acc);border:1px solid var(--acc)}
footer{color:var(--mut);font-size:13px;margin-top:28px}footer li{margin:2px 0}
@media(max-width:560px){dl{grid-template-columns:1fr}dt{margin-top:6px}}
</style></head><body><div class="wrap">
<h1>Open calls · Residencias de artistas</h1>
<p class="sub">Barcelona / Europa · arte, estudio de arte y arte digital · Actualizado: __FECHA__</p>
<div class="kpis" id="kpis"></div>
<div class="filters">
 <input id="q" type="search" placeholder="Buscar…" aria-label="Buscar">
 <select id="estado" aria-label="Estado"><option value="">Todos los estados</option></select>
 <select id="disc" aria-label="Disciplina"><option value="">Todas las disciplinas</option></select>
</div>
<div id="list"></div>
<footer><p>Fuentes vigiladas a diario (cada call se verifica en la web oficial del convocante antes de postular):</p>
<ul id="fuentes"></ul></footer>
</div>
<script>
const DATA = __DATA__;
const esc = s => String(s ?? "").replace(/[&<>"']/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
const fmtDeadline = d => {
  if (!d) return "Por confirmar en bases oficiales";
  const dt = new Date(d);
  const dias = Math.ceil((dt - new Date()) / 864e5);
  const f = dt.toLocaleString("es-ES",{day:"numeric",month:"long",year:"numeric",hour:"2-digit",minute:"2-digit"});
  return f + (dias >= 0 ? ` (quedan ${dias} día${dias===1?"":"s"})` : " (vencida)");
};
const order = c => c.deadline ? new Date(c.deadline) : new Date("2999-01-01");
const calls = [...DATA.calls].sort((a,b) => order(a) - order(b));
const vig = calls.filter(c => !["cerrada","descartada"].includes(c.estado));
document.getElementById("kpis").innerHTML = [
 [vig.length, "calls en seguimiento"],
 [calls.filter(c => c.estado === "urgente").length, "urgentes (≤48 h)"],
 [calls.filter(c => c.deadline && (new Date(c.deadline)-new Date())/864e5 <= 14 && (new Date(c.deadline)-new Date()) >= 0).length, "cierran en ≤14 días"],
 [DATA.fuentes.length, "fuentes vigiladas"],
].map(([n,t]) => `<div class="kpi"><b>${n}</b><span>${t}</span></div>`).join("");
const estados = [...new Set(calls.map(c => c.estado))];
const discs = [...new Set(calls.flatMap(c => c.disciplina || []))];
for (const e of estados) document.getElementById("estado").insertAdjacentHTML("beforeend", `<option>${esc(e)}</option>`);
for (const d of discs) document.getElementById("disc").insertAdjacentHTML("beforeend", `<option>${esc(d)}</option>`);
function render(){
  const q = document.getElementById("q").value.toLowerCase();
  const es = document.getElementById("estado").value;
  const di = document.getElementById("disc").value;
  const rows = calls.filter(c =>
    (!es || c.estado === es) && (!di || (c.disciplina||[]).includes(di)) &&
    (!q || JSON.stringify(c).toLowerCase().includes(q)));
  document.getElementById("list").innerHTML = rows.length ? rows.map(c => `
   <article class="card ${esc(c.estado)}">
    <span class="badge ${esc(c.estado)}">${esc(c.estado.replaceAll("_"," "))}</span>
    <h2>${esc(c.titulo)}</h2>
    <p class="meta">${esc(c.organizacion)} · ${esc(c.ciudad)}, ${esc(c.pais)} · ${(c.disciplina||[]).map(esc).join(", ")}</p>
    <dl>
     <dt>Deadline</dt><dd><strong>${esc(fmtDeadline(c.deadline))}</strong></dd>
     <dt>Residencia</dt><dd>${esc(c.periodo_residencia)}</dd>
     <dt>Dotación</dt><dd>${esc(c.dotacion)}</dd>
     ${c.fee_postulacion ? `<dt>Fee postulación</dt><dd>${esc(c.fee_postulacion)}</dd>` : ""}
     <dt>Elegibilidad</dt><dd>${esc(c.elegibilidad)}</dd>
     <dt>Requisitos</dt><dd>${esc(c.requisitos)}</dd>
     <dt>Dónde postular</dt><dd>${esc(c.donde_postular)}</dd>
     ${c.notas ? `<dt>Notas</dt><dd>${esc(c.notas)}</dd>` : ""}
    </dl>
    <a class="btn" href="${esc(c.link_call)}" target="_blank" rel="noopener">Ver convocatoria oficial</a>
   </article>`).join("")
  : "<p>Sin calls para ese filtro.</p>";
}
for (const id of ["q","estado","disc"]) document.getElementById(id).addEventListener("input", render);
render();
document.getElementById("fuentes").innerHTML = DATA.fuentes.map(s =>
 `<li><a href="${esc(s.url)}" target="_blank" rel="noopener">${esc(s.nombre)}</a> · última revisión ${esc(s.ultima_revision || "—")}</li>`).join("");
</script></body></html>
"""

out = BASE / "dashboard"
out.mkdir(exist_ok=True)
(out / "index.html").write_text(
    html.replace("__FECHA__", data["actualizado"])
        .replace("__DATA__", json.dumps(data, ensure_ascii=False)),
    encoding="utf-8")
print(f"dashboard/index.html generado con {len(public_calls)} calls y {len(public_sources)} fuentes")
