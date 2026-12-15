#!/usr/bin/env python3
"""Genera el PDF diario del seeker de residencias de HARTO desde data/*.json.

Uso: python3 build_pdf.py [--muse-link URL] [--date YYYY-MM-DD]
Salida: dashboard/HARTO-residencias-<fecha>.pdf y por stdout un JSON con
asunto sugerido (según urgencia), resumen y ruta del PDF.
"""
import argparse, json, os, sys
from datetime import date, datetime

BASE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.expanduser("~/workspace/.pylibs"))

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer, Table,
                                TableStyle, KeepTogether, HRFlowable)

INK = colors.HexColor("#16130e"); MUT = colors.HexColor("#6b6455")
ACC = colors.HexColor("#b3402a"); AMB = colors.HexColor("#9a6a00")
GRN = colors.HexColor("#2e6b34"); BG = colors.HexColor("#f6f2e9")
LINE = colors.HexColor("#ddd5c4")

ESTADO = {"urgente": ("URGENTE", ACC), "por_cerrar": ("POR CERRAR", AMB),
          "vigente": ("VIGENTE", GRN), "nueva": ("NUEVA", GRN),
          "pendiente_verificar": ("PENDIENTE DE VERIFICAR", AMB)}
TIPO = {"administracion_publica": "Administraciones públicas",
        "institucion": "Museos y centros", "fundacion_privada": "Fundaciones privadas y banca",
        "ong_red": "ONGs y redes europeas", "agregador": "Agregadores"}

def st(name, **kw):
    base = dict(fontName="Helvetica", textColor=INK, leading=13, fontSize=9.5)
    base.update(kw); return ParagraphStyle(name, **base)

S = {"h1": st("h1", fontName="Helvetica-Bold", fontSize=22, leading=24),
     "sub": st("sub", textColor=MUT, fontSize=10),
     "h2": st("h2", fontName="Helvetica-Bold", fontSize=13, leading=16, spaceBefore=14, spaceAfter=6),
     "h3": st("h3", fontName="Helvetica-Bold", fontSize=10.5, leading=13, spaceBefore=10, spaceAfter=3),
     "p": st("p", spaceAfter=4), "small": st("small", fontSize=8.5, textColor=MUT, leading=11),
     "kpi": st("kpi", fontName="Helvetica-Bold", fontSize=17, leading=19, alignment=1),
     "kpil": st("kpil", fontSize=8, textColor=MUT, alignment=1, leading=10),
     "call": st("call", fontName="Helvetica-Bold", fontSize=11, leading=14)}

def esc(t): return str(t or "").replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")

def fmt_deadline(c):
    d = c.get("deadline")
    if not d: return "Sin deadline (permanente)"
    try:
        dt = datetime.fromisoformat(d)
        return dt.strftime("%d/%m/%Y %H:%M")
    except ValueError:
        return d

def days_left(c, today):
    d = c.get("deadline")
    if not d: return None
    try: return (datetime.fromisoformat(d).date() - today).days
    except ValueError: return None

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--muse-link", default="")
    ap.add_argument("--date", default=date.today().isoformat())
    a = ap.parse_args()
    today = date.fromisoformat(a.date)
    calls = [c for c in json.load(open(os.path.join(BASE, "data/calls.json")))["calls"]
             if c.get("estado") not in ("cerrada", "descartada")]
    sources = [s for s in json.load(open(os.path.join(BASE, "data/sources.json")))["fuentes"] if s.get("activa")]
    calls.sort(key=lambda c: c.get("deadline") or "9999")
    urg = [c for c in calls if c["estado"] == "urgente"]
    por = [c for c in calls if c["estado"] == "por_cerrar"]
    pend = [c for c in calls if c["estado"] == "pendiente_verificar"]
    nxt = next((c for c in calls if c.get("deadline")), None)

    if urg:
        c = urg[0]; dl = days_left(c, today)
        cuando = "cierra HOY" if dl == 0 else ("cierra mañana" if dl == 1 else f"cierra en {dl} días")
        subject = f"🔴 URGENTE HARTO · {c['titulo'].split('·')[0].strip()} {cuando} ({fmt_deadline(c)}) · {len(calls)} calls en seguimiento"
    elif por:
        c = por[0]
        subject = f"🟠 HARTO · {c['titulo'].split('·')[0].strip()} cierra en {days_left(c, today)} días · {len(calls)} calls en seguimiento"
    else:
        subject = f"HARTO · Seguimiento de residencias {today.strftime('%d/%m/%Y')} · {len(calls)} calls, sin urgencias"

    out = os.path.join(BASE, "dashboard", f"HARTO-residencias-{a.date}.pdf")
    doc = SimpleDocTemplate(out, pagesize=A4, leftMargin=16*mm, rightMargin=16*mm,
                            topMargin=14*mm, bottomMargin=14*mm,
                            title="HARTO · Seguimiento de residencias y open calls",
                            author="MuseAli para HARTO")
    E = []
    E.append(Paragraph("HARTO · Residencias y open calls", S["h1"]))
    E.append(Paragraph(f"Seguimiento diario · {today.strftime('%d/%m/%Y')} · Barcelona / Europa · arte, estudio y arte digital", S["sub"]))
    E.append(Spacer(1, 4*mm))
    kpis = [[Paragraph(str(len(calls)), S["kpi"]), Paragraph(str(len(urg)), S["kpi"]),
             Paragraph(str(len(pend)), S["kpi"]), Paragraph(str(len(sources)), S["kpi"])],
            [Paragraph("calls en seguimiento", S["kpil"]), Paragraph("urgentes (≤48 h)", S["kpil"]),
             Paragraph("pendientes de verificar", S["kpil"]), Paragraph("fuentes en vigilancia", S["kpil"])]]
    t = Table(kpis, colWidths=[42*mm]*4)
    t.setStyle(TableStyle([("BACKGROUND", (0,0), (-1,-1), BG), ("BOX", (0,0), (-1,-1), .6, LINE),
                           ("INNERGRID", (0,0), (-1,-1), .4, LINE), ("TOPPADDING", (0,0), (-1,0), 6),
                           ("BOTTOMPADDING", (0,1), (-1,1), 6)]))
    E.append(t)
    resumen = []
    if urg: resumen.append(f"<b>Urgente:</b> {esc(urg[0]['titulo'])} — deadline {fmt_deadline(urg[0])}.")
    if pend: resumen.append(f"<b>Por confirmar:</b> {esc(pend[0]['titulo'])} (cierre indicado {fmt_deadline(pend[0])}, aún sin confirmar en la web oficial).")
    if nxt and not urg: resumen.append(f"<b>Próximo cierre:</b> {esc(nxt['titulo'])} — {fmt_deadline(nxt)}.")
    E.append(Spacer(1, 3*mm))
    for r in resumen: E.append(Paragraph(r, S["p"]))
    if a.muse_link:
        E.append(Paragraph(f'Dashboard interactivo en Muse: <link href="{esc(a.muse_link)}" color="#b3402a">{esc(a.muse_link)}</link>', S["small"]))

    E.append(Paragraph("Calls en seguimiento", S["h2"]))
    for c in calls:
        label, col = ESTADO.get(c["estado"], (c["estado"].upper(), MUT))
        dl = days_left(c, today)
        falta = "" if dl is None else (" · cierra hoy" if dl == 0 else f" · quedan {dl} días" if dl > 0 else " · vencida")
        rows = [[Paragraph(esc(c["titulo"]), S["call"]),
                 Paragraph(f'<font color="{col.hexval()}"><b>{label}</b></font>', st("e", alignment=2, fontSize=9))],
                [Paragraph(f"<b>Deadline:</b> {fmt_deadline(c)}{falta} &nbsp;·&nbsp; {esc(c.get('ciudad',''))}, {esc(c.get('pais',''))} &nbsp;·&nbsp; {esc(c.get('tipo',''))}", S["p"]), ""],
                [Paragraph(f"<b>Dotación:</b> {esc(c.get('dotacion',''))}", S["p"]), ""],
                [Paragraph(f"<b>Periodo:</b> {esc(c.get('periodo_residencia',''))}", S["p"]), ""],
                [Paragraph(f"<b>Elegibilidad:</b> {esc(c.get('elegibilidad',''))}", S["p"]), ""],
                [Paragraph(f"<b>Dónde postular:</b> {esc(c.get('donde_postular',''))}", S["p"]), ""],
                [Paragraph(f'Call oficial: <link href="{esc(c.get("link_call",""))}" color="#b3402a">{esc(c.get("link_call",""))}</link>', S["small"]), ""]]
        if c.get("notas"):
            rows.append([Paragraph(f"<b>Nota:</b> {esc(c['notas'])}", S["small"]), ""])
        ct = Table(rows, colWidths=[138*mm, 40*mm])
        ct.setStyle(TableStyle([("SPAN", (0,1), (-1,1)), ("SPAN", (0,2), (-1,2)), ("SPAN", (0,3), (-1,3)),
                                ("SPAN", (0,4), (-1,4)), ("SPAN", (0,5), (-1,5)), ("SPAN", (0,6), (-1,6)),
                                ("SPAN", (0,7), (-1,7)), ("LINEBELOW", (0,-1), (-1,-1), .5, LINE),
                                ("LEFTPADDING", (0,0), (-1,-1), 0), ("RIGHTPADDING", (0,0), (-1,-1), 0),
                                ("TOPPADDING", (0,0), (-1,-1), 2), ("BOTTOMPADDING", (0,0), (-1,-1), 2)]))
        E.append(KeepTogether(ct))

    E.append(Paragraph(f"Fuentes en vigilancia ({len(sources)})", S["h2"]))
    E.append(Paragraph("Cada fuente se revisa según su frecuencia; toda call nueva se verifica en la web oficial del convocante antes de entrar en seguimiento.", S["small"]))
    groups = {}
    for s in sources: groups.setdefault(s.get("tipo", "institucion"), []).append(s)
    for tipo in ["administracion_publica", "institucion", "fundacion_privada", "ong_red", "agregador"]:
        if tipo not in groups: continue
        E.append(Paragraph(f"{TIPO.get(tipo, tipo)} ({len(groups[tipo])})", S["h3"]))
        for s in sorted(groups[tipo], key=lambda x: x["nombre"]):
            E.append(Paragraph(f'• <link href="{esc(s["url"])}" color="#16130e">{esc(s["nombre"])}</link> '
                               f'<font color="#6b6455">— revisión {esc(s.get("frecuencia_revision",""))}</font>', S["small"]))
    E.append(Spacer(1, 5*mm)); E.append(HRFlowable(color=LINE))
    E.append(Paragraph("Generado automáticamente cada mañana por MuseAli para HARTO. "
                       "Las calls marcadas como pendientes de verificar no están confirmadas en la fuente oficial: confirmar bases antes de postular.", S["small"]))
    doc.build(E)
    print(json.dumps({"pdf": out, "subject": subject, "calls": len(calls),
                      "urgentes": len(urg), "pendientes": len(pend), "fuentes": len(sources)},
                     ensure_ascii=False))

if __name__ == "__main__":
    main()
