# -*- coding: utf-8 -*-
import json, os, html
SCR='/home/nan/.hermes/profiles/tauro/cache/scratch'
OUT=os.path.expanduser('~/Projects/bombeo-madrid')
os.makedirs(OUT,exist_ok=True)
d=json.load(open(f'{SCR}/bombeo_madrid.json'))
base=json.load(open(f'{SCR}/madrid_base.json'))
rows=d['rows']; T=d['totales']; S=d['supuestos']; OM=d['omie']
conhidro=[e for e in base['embalses_madrid'] if e.get('con_hidro')]

def f(x,dec=1):
    if x is None: return '—'
    s=f'{x:,.{dec}f}'
    return s.replace(',','X').replace('.',',').replace('X','.')
def esc(s): return html.escape(str(s))

CONF_COL={'alta':'#0e7c7b','media':'#d98c57','baja':'#8a94a6'}
PROT_COL={'alto':'#c0392b','medio':'#d98c57','bajo':'#0e7c7b'}

# ---------- SVG: barras horizontales ----------
def bar_chart(items, unit, color, maxv=None, w=620, bh=30, gap=10):
    # items: list (label, value, sublabel)
    maxv=maxv or max(v for _,v,_ in items) or 1
    lw=150; vw=w-lw-90; n=len(items)
    h=n*(bh+gap)+30
    s=[f'<svg viewBox="0 0 {w} {h}" width="100%" style="max-width:{w}px" role="img">']
    for i,(lab,v,sub) in enumerate(items):
        y=i*(bh+gap)+10
        bw=max(2,v/maxv*vw)
        s.append(f'<text x="{lw-8}" y="{y+bh*0.68}" text-anchor="end" font-size="13" fill="#1a2230" font-weight="600">{esc(lab)}</text>')
        s.append(f'<rect x="{lw}" y="{y}" width="{bw:.1f}" height="{bh}" rx="4" fill="{color}"/>')
        s.append(f'<text x="{lw+bw+8:.1f}" y="{y+bh*0.68}" font-size="12.5" fill="#1a2230" font-family="ui-monospace,monospace">{f(v,2 if v<10 else 1)} {esc(unit)}</text>')
        if sub: s.append(f'<text x="{lw}" y="{y+bh+gap-1}" font-size="10" fill="#8a94a6">{esc(sub)}</text>')
    s.append('</svg>')
    return ''.join(s)

egen_items=[(r['nombre'],r['Egen_GWh'],f"{f(r['head_m'],0)} m · {f(r['P_MW'],0)} MW") for r in rows]
capex_items=[(r['nombre'],r['capex_M'],f"{f(r['capex_bajo_M'],0)}–{f(r['capex_alto_M'],0)} M€") for r in rows]
cap_items=[(r['nombre'],r['cap_hm3'],f"{f(r['Vutil_hm3'],1)} hm³ útiles") for r in rows]

# ---------- tabla maestra ----------
def tabla():
    head=['Embalse','Río','Cap.<br>hm³','Cabeza<br>m','V.útil<br>hm³','E/ciclo<br>GWh','Pot.<br>MW','CAPEX<br>M€','GWh/año','Ing.<br>M€/a','€/kWh','Conf.','Proteg.']
    th=''.join(f'<th>{c}</th>' for c in head)
    trs=[]
    for r in rows:
        cc=CONF_COL[r['confianza']]; pc=PROT_COL[r['protegido']]
        trs.append('<tr>'
          f'<td class="nom">{esc(r["nombre"])}</td>'
          f'<td class="rio">{esc(r["rio"])}</td>'
          f'<td class="num">{f(r["cap_hm3"],0)}</td>'
          f'<td class="num">{f(r["head_m"],0)}</td>'
          f'<td class="num">{f(r["Vutil_hm3"],1)}</td>'
          f'<td class="num strong">{f(r["Egen_GWh"],2)}</td>'
          f'<td class="num">{f(r["P_MW"],0)}</td>'
          f'<td class="num">{f(r["capex_M"],0)}</td>'
          f'<td class="num">{f(r["Eanual_GWh"],0)}</td>'
          f'<td class="num">{f(r["ing_M"],1)}</td>'
          f'<td class="num">{f(r["eur_kwh"],0)}</td>'
          f'<td><span class="pill" style="background:{cc}1a;color:{cc};border-color:{cc}55">{r["confianza"]}</span></td>'
          f'<td><span class="pill" style="background:{pc}1a;color:{pc};border-color:{pc}55">{r["protegido"]}</span></td>'
          '</tr>')
    tf=('<tr class="tot"><td>TOTAL (7)</td><td></td>'
        f'<td class="num">{f(T["cap_hm3"],0)}</td><td>—</td>'
        f'<td class="num">{f(T["Vutil_hm3"],1)}</td>'
        f'<td class="num strong">{f(T["Egen_GWh"],2)}</td>'
        f'<td class="num">{f(T["P_MW"],0)}</td>'
        f'<td class="num">{f(T["capex_M"],0)}</td>'
        f'<td class="num">{f(T["Eanual_GWh"],0)}</td>'
        f'<td class="num">{f(T["ing_M"],1)}</td>'
        f'<td class="num">200</td><td></td><td></td></tr>')
    return f'<div class="tablewrap"><table><thead><tr>{th}</tr></thead><tbody>{"".join(trs)}{tf}</tbody></table></div>'

# ---------- sensibilidad ----------
def sens_frac():
    trs=[]
    for fr in [0.10,0.20,0.30]:
        eg=T['Egen_GWh']*fr/0.20; ca=T['capex_M']*fr/0.20; an=T['Eanual_GWh']*fr/0.20
        tag=' (base)' if fr==0.20 else ''
        trs.append(f'<tr{" class=base" if fr==0.20 else ""}><td>{f(fr*100,0)} %{tag}</td><td class="num">{f(T["Vutil_hm3"]*fr/0.20,1)}</td><td class="num">{f(eg,2)}</td><td class="num">{f(ca,0)}</td><td class="num">{f(an,0)}</td></tr>')
    return '<table class="sens"><thead><tr><th>Fracción útil</th><th>V.útil hm³</th><th>E/ciclo GWh</th><th>CAPEX M€</th><th>GWh/año</th></tr></thead><tbody>'+''.join(trs)+'</tbody></table>'
def sens_dur():
    trs=[]
    for hh in [6,10,15]:
        ek=1200/hh; p=T['Egen_GWh']*1000/hh
        tag=' (base)' if hh==6 else ''
        trs.append(f'<tr{" class=base" if hh==6 else ""}><td>{hh} h{tag}</td><td class="num">{f(p,0)}</td><td class="num">{f(ek,0)}</td></tr>')
    return '<table class="sens"><thead><tr><th>Duración descarga</th><th>Potencia total MW</th><th>€/kWh (a 1.200 €/kW)</th></tr></thead><tbody>'+''.join(trs)+'</tbody></table>'
def sens_margin():
    trs=[]
    for sp in [40,65,90]:
        ing=T['Eanual_GWh']*1000*sp/1e6; pb=T['capex_M']/ing
        tag=' (base)' if sp==65 else ''
        trs.append(f'<tr{" class=base" if sp==65 else ""}><td>{sp} €/MWh{tag}</td><td class="num">{f(ing,1)}</td><td class="num">{f(pb,1)}</td></tr>')
    return '<table class="sens"><thead><tr><th>Margen neto captura</th><th>Ingresos M€/año</th><th>Payback bruto años</th></tr></thead><tbody>'+''.join(trs)+'</tbody></table>'

# ---------- fichas por embalse ----------
def fichas():
    out=[]
    for r in rows:
        cc=CONF_COL[r['confianza']]
        src=f'https://es.wikipedia.org/wiki/{esc(r["nombre"])}'
        out.append(f'''<div class="ficha">
        <div class="ficha-h"><span class="dot" style="background:{cc}"></span><h3>{esc(r['nombre'])}</h3><span class="rio">{esc(r['rio'])}</span></div>
        <div class="ficha-grid">
          <div><b>{f(r['cap_hm3'],0)} hm³</b><span>capacidad total</span></div>
          <div><b>{f(r['head_m'],0)} m</b><span>cabeza ({esc(r['head_met'])})</span></div>
          <div><b>{f(r['Egen_GWh'],2)} GWh</b><span>generados / ciclo</span></div>
          <div><b>{f(r['P_MW'],0)} MW</b><span>potencia (6 h)</span></div>
          <div><b>{f(r['capex_M'],0)} M€</b><span>CAPEX ({f(r['capex_bajo_M'],0)}–{f(r['capex_alto_M'],0)})</span></div>
          <div><b>{f(r['Q_m3s'],0)} m³/s</b><span>caudal de diseño</span></div>
        </div>
        <p class="nota">{esc(r['nota'])} <span class="conf" style="color:{cc}">Confianza de cabeza: {r['confianza']}.</span> Presa: {esc(r['fuente_presa'])}.</p>
        </div>''')
    return ''.join(out)

DATA_JS=json.dumps([{k:r[k] for k in ['nombre','lat','lon','Egen_GWh','head_m','cap_hm3','P_MW','capex_M','confianza','rio','Eanual_GWh','Vutil_hm3','Q_m3s','protegido']} for r in rows],ensure_ascii=False)
CON_JS=json.dumps([{'nombre':e['nombre'],'lat':e['lat'],'lon':e['lon'],'cap':e['capacidad_hm3']} for e in conhidro],ensure_ascii=False)

HTML=f'''<!DOCTYPE html><html lang="es"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Bombeo en embalses de Madrid sin hidroeléctrica · OpenInfraES</title>
<meta name="description" content="Prefactibilidad de almacenamiento por bombeo en los 7 embalses de Madrid sin central hidroeléctrica: 7 GWh/ciclo, 1.169 MW, ~1.400 M€. Datos OpenInfraES (MITECO).">
<link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css">
<style>
:root{{--ink:#1a2230;--mut:#5b6675;--line:#e3e7ee;--bg:#f5f7fa;--card:#fff;--teal:#0e7c7b;--amber:#d98c57;--red:#c0392b;--dark:#111a26}}
*{{box-sizing:border-box}}
body{{margin:0;font-family:system-ui,-apple-system,'Segoe UI',Roboto,sans-serif;color:var(--ink);background:var(--bg);line-height:1.55}}
.wrap{{max-width:1080px;margin:0 auto;padding:0 20px}}
header{{background:linear-gradient(135deg,#111a26,#1c2c3a);color:#f2f5f8;padding:42px 0 34px}}
header .kick{{font-size:12.5px;letter-spacing:.14em;text-transform:uppercase;color:#7fd4d0;font-weight:700}}
header h1{{font-size:clamp(26px,4vw,40px);margin:8px 0 6px;line-height:1.12;font-weight:800}}
header p.sub{{color:#aeb9c6;margin:0;font-size:15px}}
.metrics{{display:grid;grid-template-columns:repeat(6,1fr);gap:12px;margin-top:26px}}
.metric{{background:#ffffff10;border:1px solid #ffffff22;border-radius:12px;padding:12px 12px 10px}}
.metric b{{display:block;font-size:22px;font-family:ui-monospace,monospace;color:#fff;line-height:1.1}}
.metric span{{font-size:11px;color:#9fb0bf}}
section{{padding:30px 0;border-bottom:1px solid var(--line)}}
h2{{font-size:22px;margin:0 0 4px;font-weight:800}}
h2 .n{{color:var(--teal);font-family:ui-monospace,monospace;margin-right:8px}}
.lead{{color:var(--mut);margin:0 0 18px;font-size:14.5px}}
.card{{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:20px;box-shadow:0 1px 3px #0000000a}}
.grid2{{display:grid;grid-template-columns:1fr 1fr;gap:18px}}
#map{{height:460px;border-radius:12px;border:1px solid var(--line);background:#dfe6ec}}
.legend{{display:flex;gap:16px;flex-wrap:wrap;margin-top:10px;font-size:12.5px;color:var(--mut)}}
.legend span{{display:inline-flex;align-items:center;gap:6px}}
.legend i{{width:12px;height:12px;border-radius:50%;display:inline-block}}
.tablewrap{{overflow-x:auto;border:1px solid var(--line);border-radius:12px}}
table{{border-collapse:collapse;width:100%;font-size:13px;background:#fff}}
th{{background:#eef2f6;text-align:left;padding:9px 10px;font-size:11.5px;color:var(--mut);border-bottom:2px solid var(--line);white-space:nowrap}}
td{{padding:8px 10px;border-bottom:1px solid var(--line)}}
td.num{{text-align:right;font-family:ui-monospace,monospace}}
td.strong{{font-weight:700;color:var(--teal)}}
td.nom{{font-weight:700}} td.rio{{color:var(--mut);font-size:12px}}
tr.tot td{{background:#f0f6f6;font-weight:800;border-top:2px solid var(--teal)}}
.pill{{font-size:10.5px;padding:2px 8px;border-radius:20px;border:1px solid;font-weight:700;text-transform:capitalize}}
.sens{{margin-top:6px}} .sens td,.sens th{{font-size:12.5px}} .sens tr.base td{{background:#f0f6f6;font-weight:700}}
.chart-card h3{{margin:0 0 10px;font-size:15px}}
.fichas{{display:grid;grid-template-columns:1fr 1fr;gap:16px}}
.ficha{{background:#fff;border:1px solid var(--line);border-radius:12px;padding:16px}}
.ficha-h{{display:flex;align-items:center;gap:8px;margin-bottom:12px}}
.ficha-h h3{{margin:0;font-size:16px}} .ficha-h .rio{{color:var(--mut);font-size:12px;margin-left:auto}}
.dot{{width:10px;height:10px;border-radius:50%}}
.ficha-grid{{display:grid;grid-template-columns:repeat(3,1fr);gap:10px}}
.ficha-grid div{{background:#f7f9fb;border-radius:8px;padding:8px}}
.ficha-grid b{{display:block;font-size:15px;font-family:ui-monospace,monospace}}
.ficha-grid span{{font-size:10.5px;color:var(--mut)}}
.nota{{font-size:12px;color:var(--mut);margin:12px 0 0}} .conf{{font-weight:700}}
.callout{{border-left:4px solid var(--amber);background:#fdf6ef;padding:14px 16px;border-radius:0 10px 10px 0;font-size:13.5px;margin:14px 0}}
.callout.red{{border-color:var(--red);background:#fdf0ee}}
.callout.teal{{border-color:var(--teal);background:#eef7f6}}
ul.tight{{margin:8px 0;padding-left:20px}} ul.tight li{{margin:5px 0;font-size:13.5px}}
.src{{font-size:12.5px;color:var(--mut)}} .src li{{margin:6px 0}}
.src a{{color:var(--teal)}}
footer{{padding:26px 0 40px;color:var(--mut);font-size:12.5px}}
.kpi-row{{display:flex;gap:10px;flex-wrap:wrap;margin:10px 0}}
.kpi{{background:#f0f6f6;border:1px solid #cfe3e2;border-radius:10px;padding:8px 14px;font-size:13px}}
.kpi b{{font-family:ui-monospace,monospace;color:var(--teal)}}
@media(max-width:820px){{.metrics{{grid-template-columns:repeat(3,1fr)}}.grid2,.fichas{{grid-template-columns:1fr}}.ficha-grid{{grid-template-columns:repeat(2,1fr)}}}}
</style></head><body>
<header><div class="wrap">
<div class="kick">OpenInfraES · Estudio de prefactibilidad · 08/12/2026</div>
<h1>Bombeo en los embalses de Madrid sin hidroeléctrica</h1>
<p class="sub">¿Cuánta energía se almacenaría, qué potencia y qué coste tendría convertir los 7 embalses madrileños sin central en ciclos de bombeo?</p>
<div class="metrics">
<div class="metric"><b>7</b><span>embalses sin central</span></div>
<div class="metric"><b>{f(T['cap_hm3'],0)}</b><span>hm³ de capacidad</span></div>
<div class="metric"><b>{f(T['Egen_GWh'],1)}</b><span>GWh / ciclo</span></div>
<div class="metric"><b>{f(T['P_MW'],0)}</b><span>MW de potencia</span></div>
<div class="metric"><b>{f(T['Eanual_GWh'],0)}</b><span>GWh / año</span></div>
<div class="metric"><b>{f(T['capex_M'],0)}</b><span>M€ CAPEX central</span></div>
</div></div></header>

<div class="wrap">

<section><h2><span class="n">01</span>Resumen</h2>
<p class="lead">De los <b>14 embalses de Madrid</b> en OpenInfraES (parte semanal de MITECO), <b>7 no tienen central hidroeléctrica</b> en la presa. Este estudio cuantifica su potencial como almacenamiento por bombeo (vaso superior existente + nuevo vaso inferior).</p>
<div class="card">
<div class="kpi-row">
<div class="kpi">Energía por ciclo: <b>{f(T['Egen_GWh'],2)} GWh</b></div>
<div class="kpi">Potencia (6 h): <b>{f(T['P_MW'],0)} MW</b></div>
<div class="kpi">Energía anual (1 ciclo/día): <b>{f(T['Eanual_GWh'],0)} GWh</b></div>
<div class="kpi">CAPEX: <b>{f(T['capex_M'],0)} M€</b> ({f(T['capex_bajo_M'],0)}–{f(T['capex_alto_M'],0)})</div>
<div class="kpi">Coste: <b>~200 €/kWh</b> (6 h)</div>
<div class="kpi">Ingresos: <b>{f(T['ing_M'],0)} M€/año</b></div>
<div class="kpi">Payback bruto: <b>{f(T['payback_bruto_a'],1)} años</b></div>
<div class="kpi">η ida-vuelta: <b>{f(S['eta_rt']*100,0)} %</b></div>
</div>
<p style="font-size:13.5px;margin:12px 0 0">El conjunto almacenaría <b>{f(T['Egen_GWh'],1)} GWh por ciclo</b> — el <b>{f(T['Egen_GWh']/24*100,0)} %</b> de la mayor gigabatería de Europa (Cortes-La Muela, 24 GWh). Con {f(T['Eanual_GWh'],0)} GWh/año cubriría el consumo de ~{f(T['Eanual_GWh']*1e6/3500/1000,0)} mil hogares (3.500 kWh/año).</p>
</div>
<div class="callout red"><b>El matiz que lo cambia todo:</b> las cabezas son modestas (25–57 m), lo que obliga a caudales enormes ({f(T['Q_total_m3s'],0)} m³/s en total) y encarece la obra civil. Y los 7 son embalses de <b>abastecimiento</b> (Canal de Isabel II); varios están en <b>espacios protegidos</b> (Santillana y La Pedriza, El Pardo, Navacerrada, La Jarosa). El potencial técnico es real, pero la viabilidad ambiental y de uso del agua es el verdadero cuello de botella. Esto es prefactibilidad, no un proyecto de ingeniería.</div>
</section>

<section><h2><span class="n">02</span>Mapa</h2>
<p class="lead">Los 7 sin central (círculos, tamaño ∝ energía por ciclo, color = confianza de la cabeza) y los 7 con central (gris, contexto). Base IGN. Pincha para la ficha.</p>
<div id="map"></div>
<div class="legend">
<span><i style="background:#0e7c7b"></i>Confianza alta (cota de cauce medida)</span>
<span><i style="background:#d98c57"></i>Media (altura de presa)</span>
<span><i style="background:#8a94a6"></i>Baja (estimación DEM)</span>
<span><i style="background:#b8c0cc"></i>Con hidroeléctrica (contexto)</span>
</div>
</section>

<section><h2><span class="n">03</span>Tabla maestra</h2>
<p class="lead">Por embalse: capacidad, cabeza, volumen utilizable (20 %), energía por ciclo, potencia, coste, energía anual e ingresos. €/kWh a 6 h y 1.200 €/kW.</p>
{tabla()}
</section>

<section><h2><span class="n">04</span>Gráficos</h2>
<div class="grid2">
<div class="card chart-card"><h3>Energía generada por ciclo (GWh)</h3>{bar_chart(egen_items,'GWh','#0e7c7b')}</div>
<div class="card chart-card"><h3>CAPEX central (M€)</h3>{bar_chart(capex_items,'M€','#d98c57')}</div>
</div>
<div class="card chart-card" style="margin-top:18px"><h3>Capacidad total vs volumen utilizable (hm³)</h3>{bar_chart(cap_items,'hm³','#3a6ea5')}</div>
</section>

<section><h2><span class="n">05</span>Fichas por embalse</h2>
<div class="fichas">{fichas()}</div>
</section>

<section><h2><span class="n">06</span>Metodología y supuestos</h2>
<div class="grid2">
<div class="card"><h3 style="margin-top:0">Inventario (verificado)</h3>
<ul class="tight">
<li>Capa <code>agua-embalsada</code> de OpenInfraES = parte semanal de MITECO (402 embalses nacionales).</li>
<li>Filtro espacial con polígono provincial (NUTS3, <code>nuts3_es.geojson</code>) → <b>14 en Madrid</b>.</li>
<li>Cruce con el registro de plantas (REE/ELECTRA) + aprovechamientos MITECO → <b>7 con central</b>, 7 sin.</li>
<li><b>El flag <code>hidroelectrico</code> de la capa NO es fiable</b> (sale falso en los 14, incluidos 7 con central). El cruce válido es plantas + MITECO.</li>
<li>Matiz: Santillana tiene la central fluyente de Navallar (3,6 MW) aguas abajo, no en la presa.</li>
<li>OpenInfraES recoge los embalses grandes del parte; ~25 presas menores de Madrid quedan fuera.</li>
</ul></div>
<div class="card"><h3 style="margin-top:0">Cabeza (salto)</h3>
<ul class="tight">
<li><b>Alta:</b> cota de superficie (DEM) − cota del cauce (Wikipedia/SEPREM). Santillana 25 m, El Vellón 44 m, Navacerrada 33 m.</li>
<li><b>Media:</b> altura de presa − 5 m (resguardo + cola). Valmayor 55 m, El Pardo 30 m.</li>
<li><b>Baja:</b> mínimo del DEM a escala de presa (≤750 m). Aceña 56 m, La Jarosa 57 m (±40 %).</li>
<li>Superficie por Open-Meteo (Copernicus GLO-90). Validado contra los 7 saltos brutos medidos por MITECO.</li>
</ul></div>
</div>
<div class="card" style="margin-top:18px"><h3 style="margin-top:0">Física y supuestos declarados</h3>
<ul class="tight">
<li><b>Energía:</b> E = ρ·g·V·h·η. ρ=1.000 kg/m³, g=9,81 m/s². η turbina=0,90; η bomba=0,87; <b>η ida-vuelta=0,783</b>.</li>
<li><b>Volumen utilizable = 20 % de la capacidad</b> (rango 10–30 %). Equivale a descensos de 1,5–3,3 m, realistas para abastecimiento.</li>
<li><b>Potencia:</b> descarga de 6 h (P = E/6). Bombeo en 8 h de valle.</li>
<li><b>Ciclos:</b> 1/día → 365/año (rango 250–500).</li>
<li><b>CAPEX: 800–1.600 €/kW</b> (central 1.200). Ancla: La Muela II 350 M€/850 MW = 412 €/kW (2013, brownfield); proyectos recientes 800–1.500 M€ (El Mundo 2025). Margen por baja cabeza, escala pequeña, nuevo vaso inferior, acceso a red.</li>
<li><b>OPEX:</b> 1,5 % del CAPEX/año.</li>
<li><b>Ingresos:</b> margen NETO de captura 40–90 €/MWh (central 65), ya descontadas las pérdidas de bombeo. No es el diferencial bruto.</li>
</ul></div>
</section>

<section><h2><span class="n">07</span>Sensibilidad</h2>
<div class="grid2">
<div class="card"><h3 style="margin-top:0">Fracción de volumen utilizable</h3>{sens_frac()}</div>
<div class="card"><h3 style="margin-top:0">Duración de descarga → €/kWh</h3>{sens_dur()}<p class="src" style="margin:8px 0 0">€/kWh = €/kW ÷ horas. Más duración abarata el kWh pero baja la potencia.</p></div>
</div>
<div class="card" style="margin-top:18px"><h3 style="margin-top:0">Margen neto de captura (el gran uncertainty)</h3>{sens_margin()}
<div class="callout" style="margin-bottom:0"><b>Dato real OMIE hoy ({OM['fecha']}):</b> valle {f(OM['min'],1)} €/MWh, punta {f(OM['max'],1)} €/MWh → diferencial bruto {f(OM['spread_hoy'],1)} €/MWh, pero <b>margen neto solo {f(OM['margen_neto_hoy'],1)} €/MWh</b> (punta − valle/η). En días solares (valle ~0–10) el margen neto supera 100 €/MWh. La rentabilidad depende del régimen de precios, no de un diferencial fijo.</div>
</div>
</section>

<section><h2><span class="n">08</span>Restricciones y viabilidad</h2>
<div class="card">
<ul class="tight">
<li><b>Abastecimiento prioritario:</b> los 7 son del Canal de Isabel II. El bombeo no puede comprometer el suministro ni la calidad del agua; el volumen utilizable real sería menor que el 20 % teórico.</li>
<li><b>Espacios protegidos:</b> Santillana (P. N. Sierra de Guadarrama / La Pedriza), El Pardo (Monte de El Pardo), Navacerrada y La Jarosa (Sierra de Guadarrama). Nuevo vaso inferior + conducciones = impacto ambiental alto, evaluación de impacto estratégica probable.</li>
<li><b>Baja cabeza → caudal masivo:</b> {f(T['Q_total_m3s'],0)} m³/s totales (Valmayor {f(rows[0]['Q_m3s'],0)} m³/s). Tuberías/túneles de gran diámetro → obra civil cara. €/kWh ~200 (6 h), comparable o peor que baterías, pero con vida útil de 50–100 años sin degradación.</li>
<li><b>Acceso a red:</b> nueva subestación y conexión por sitio (coste y plazos no incluidos en el CAPEX electromecánico).</li>
<li><b>Confianza:</b> Aceña y La Jarosa con cabeza estimada por DEM (baja); requieren levantamiento topográfico y dato de presa real.</li>
</ul>
<div class="callout teal" style="margin-bottom:0"><b>Veredicto:</b> hay ~7 GWh/ciclo y ~1.170 MW técnicamente aprovechables, con payback bruto ~8–9 años al margen central. Pero <b>Valmayor y El Vellón</b> (menor protección, cabezas de 44–55 m) son los candidatos más razonables; Santillana, El Pardo, Navacerrada y La Jarosa chocan con protección ambiental; Aceña y La Jarosa son pequeños y de baja confianza. El bombeo aquí es almacenamiento de larga vida, no la opción más barata por kWh.</div>
</div>
</section>

<section><h2><span class="n">09</span>Contexto: la referencia europea</h2>
<div class="card">
<p style="font-size:13.5px;margin-top:0"><b>Cortes-La Muela</b> (Júcar, Valencia): 7 grupos reversibles, <b>1.800 MW</b> turbina / 1.300 bombeo, <b>24 GWh</b> de almacenamiento — la mayor gigabatería de Europa. Usa el embalse existente de Cortes como vaso superior. Los 7 embalses de Madrid sumarían {f(T['Egen_GWh'],1)} GWh/ciclo ({f(T['Egen_GWh']/24*100,0)} % de Cortes) y {f(T['P_MW'],0)} MW ({f(T['P_MW']/1800*100,0)} %).</p>
<p style="font-size:13.5px"><b>Coste de referencia:</b> La Muela II (2006–2013) invirtió <b>350 M€</b> para 850 MW → <b>412 €/kW</b> (brownfield). Proyectos recientes (El Mundo, ago-2025): El Naranjero 800–1.000 M€; Conso II (Sil, Bao/Cenza) 1.500 M€. La inflación y el alcance (nuevo vaso, túneles, subestación) suben el €/kW respecto a 2013.</p>
</div>
</section>

<section><h2><span class="n">10</span>Fuentes</h2>
<div class="card"><ul class="src">
<li><b>Inventario y capacidades:</b> OpenInfraES, capa <code>agua-embalsada</code> = Boletín Hidrológico semanal de MITECO. Filtro provincial NUTS3 (IGN).</li>
<li><b>Centrales existentes:</b> registro de plantas REE/ELECTRA + capa MITECO <code>agua-aprov-hidro-central</code> (7 saltos brutos medidos).</li>
<li><b>Superficies:</b> embalses.net (fichas de cada embalse).</li>
<li><b>Alturas de presa y cotas de cauce:</b> Wikipedia es (citando MITECO/SEPREM): Valmayor 60 m, Santillana 40 m/863, El Pardo 35 m, El Vellón 52,5 m/781, Navacerrada 47 m/1115.</li>
<li><b>Cotas de superficie y cabeza DEM:</b> Open-Meteo Elevation API (Copernicus GLO-90).</li>
<li><b>Precios:</b> OMIE mercado diario (MARGINALPDBC), {OM['fecha']} — vía OpenInfraES <code>omie_precio.json</code>.</li>
<li><b>Costes:</b> Público (14/10/2013, La Muela II 350 M€); El Mundo (23/08/2025, Cortes-La Muela 24 GWh/1.800 MW, El Naranjero, Conso II); IRENA (2017) costes de almacenamiento.</li>
<li><b>Protección:</b> Parque Nacional de la Sierra de Guadarrama; Monte de El Pardo.</li>
</ul>
<p class="src" style="margin-bottom:0"><b>Reproducibilidad:</b> cálculo en un script único (filtrado espacial → cruce plantas → DEM → física → economía). Los 7 con central y sus saltos MITECO validan el método de cabeza. Cifras de prefactibilidad con supuestos declarados; no sustituyen a un proyecto de ingeniería.</p>
</div>
</section>

<footer><div class="wrap" style="padding:0">
OpenInfraES · datos abiertos de infraestructuras de España · estudio generado el 08/12/2026 · Tauro<br>
Prefactibilidad con supuestos declarados. Cabezas de Aceña y La Jarosa estimadas por DEM (±40 %). El margen de captura varía con el régimen de precios OMIE.
</div></footer>
</div>

<script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script>
<script>
const DATA={DATA_JS};
const CON={CON_JS};
const CC={{alta:'#0e7c7b',media:'#d98c57',baja:'#8a94a6'}};
const map=L.map('map',{{scrollWheelZoom:false}}).setView([40.62,-3.95],9);
L.tileLayer('https://www.ign.es/wmts/ign-base?request=GetTile&service=WMTS&version=1.0.0&layer=IGNBaseTodo-nofondo&style=default&tilematrixset=GoogleMapsCompatible&tilematrix={{z}}&tilerow={{y}}&tilecol={{x}}&format=image/png',
 {{attribution:'© IGN España · OpenInfraES',maxZoom:18}}).addTo(map);
CON.forEach(e=>{{L.circleMarker([e.lat,e.lon],{{radius:5,color:'#8a94a6',weight:1,fillColor:'#b8c0cc',fillOpacity:.7}}).addTo(map).bindPopup('<b>'+e.nombre+'</b><br>Con central hidroeléctrica<br>'+e.cap+' hm³');}});
DATA.forEach(r=>{{
 const rad=6+Math.sqrt(r.Egen_GWh)*9;
 const m=L.circleMarker([r.lat,r.lon],{{radius:rad,color:CC[r.confianza],weight:2,fillColor:CC[r.confianza],fillOpacity:.45}}).addTo(map);
 m.bindPopup('<div style="font-size:13px;min-width:190px"><b style="font-size:15px">'+r.nombre+'</b> · '+r.rio+'<hr style="margin:6px 0;border:0;border-top:1px solid #ddd">'
  +'Capacidad: <b>'+r.cap_hm3+' hm³</b><br>Cabeza: <b>'+r.head_m+' m</b> ('+r.confianza+')<br>V. útil: <b>'+r.Vutil_hm3+' hm³</b><br>'
  +'Energía/ciclo: <b>'+r.Egen_GWh+' GWh</b><br>Potencia: <b>'+r.P_MW+' MW</b><br>CAPEX: <b>'+r.capex_M+' M€</b><br>GWh/año: <b>'+r.Eanual_GWh+'</b><br>Caudal: <b>'+r.Q_m3s+' m³/s</b><br>Protección: '+r.protegido+'</div>');
 m.bindTooltip(r.nombre+' · '+r.Egen_GWh+' GWh',{{direction:'top',offset:[0,-rad]}});
}});
</script>
</body></html>'''
open(f'{OUT}/index.html','w').write(HTML)
print('index.html escrito:',len(HTML),'bytes ->',OUT)
print('con_hidro contexto:',len(conhidro),'| sin hidro:',len(rows))
