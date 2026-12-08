import json, os, urllib.request, math, time, csv
SCR='/home/nan/.hermes/profiles/tauro/cache/scratch'
base=json.load(open(f'{SCR}/madrid_base.json')); emb={e['nombre']:e for e in base['embalses_madrid']}
# ---- datos verificados (MITECO cap; embalses.net superficie; Wikipedia/SEPREM presa y cota cauce) ----
V={
 'Valmayor':   dict(n='Embalse de Valmayor', cap=124, area=755, dam=60,   cauce=None, rio='Aulencia',  fuente_presa='Wikipedia (60 m, 1976)'),
 'Santillana': dict(n='Embalse de Santillana', cap=91, area=1044, dam=40, cauce=863,  rio='Manzanares',fuente_presa='Wikipedia (40 m, cota cauce 863, 1969)'),
 'El Pardo':   dict(n='Embalse de Pardo, El', cap=43, area=537, dam=35,   cauce=None, rio='Manzanares',fuente_presa='Wikipedia (35 m, 1970)'),
 'El Vellón':  dict(n='Embalse de Vellón,El-(Pedrezuela)', cap=41, area=393, dam=52.5, cauce=781, rio='Guadalix', fuente_presa='Wikipedia (52,5 m, cota cauce 781, 1967)'),
 'Aceña':      dict(n='Embalse de Aceña', cap=24, area=None, dam=None,   cauce=None, rio='Cofio (río de La Aceña)', fuente_presa='sin dato; cabeza estimada por DEM'),
 'Navacerrada':dict(n='Embalse de Navacerrada', cap=11, area=93, dam=47,  cauce=1115, rio='Guadarrama',fuente_presa='Wikipedia/SEPREM (47 m, cota cauce 1115, 1968)'),
 'La Jarosa':  dict(n='Embalse de Jarosa, La', cap=7, area=93, dam=None,  cauce=None, rio='Jarosa (Guadarrama)', fuente_presa='sin dato; cabeza estimada por DEM'),
}
# ---- DEM a escala de presa (toe) para los que no tienen cota cauce ni altura ----
ctx=None
import ssl
ctx=ssl.create_default_context(cafile='/etc/ssl/certs/ca-certificates.crt')
def dem(pts):
    out=[]
    for s in range(0,len(pts),45):
        ch=pts[s:s+45]
        la=','.join(f'{p[0]:.5f}' for p in ch); lo=','.join(f'{p[1]:.5f}' for p in ch)
        u=f'https://api.open-meteo.com/v1/elevation?latitude={la}&longitude={lo}'
        for k in range(4):
            try: out+=json.load(urllib.request.urlopen(u,timeout=50,context=ctx))['elevation']; break
            except Exception: time.sleep(2+k*2)
        time.sleep(0.3)
    return out
def toe(nom):
    e=emb[V[nom]['n']]; m=e.get('presa_muro') or [e['lon'],e['lat']]
    clat,clon=m[1],m[0]; pts=[]
    for r in [250,500,750]:
        for k in range(12):
            a=2*math.pi*k/12
            pts.append((clat+r*math.cos(a)/111320, clon+r*math.sin(a)/(111320*math.cos(clat*math.pi/180))))
    zs=dem(pts); sup=e['cota_superficie']
    cand=[z for z in zs if z is not None and z<sup-2]
    return round(sup-min(cand),1) if cand else None
for nom in ['Aceña','La Jarosa','Valmayor','El Pardo']:
    t=toe(nom); V[nom]['dem_toe']=t
    print(f'DEM toe {nom}: {t} m')
# ---- precio OMIE real (hoy) ----
omie=json.load(open(os.path.expanduser('~/Projects/OpenInfraES/datos/omie_precio.json')))
hs=omie['horas']; precios=[h['es'] for h in hs]
pmin,pmax=min(precios),max(precios); spread_hoy=round(pmax-pmin,1)
print(f'\nOMIE {omie["fecha"]}: min={pmin} max={pmax} spread_hoy={spread_hoy} €/MWh')
# ---- constantes físicas y supuestos DECLARADOS ----
RHO=1000; G=9.81; ETA_T=0.90; ETA_P=0.87; ETA_RT=round(ETA_T*ETA_P,3)
FRAC=0.20            # volumen utilizable = 20% de la capacidad (rango 10-30%)
D_TURB=6.0           # horas de descarga (dimensionado de potencia)
D_BOMB=8.0           # horas de bombeo (valle)
CICLOS=365           # ciclos/año (1/día; rango 250-500)
CAPEX={'bajo':800,'central':1200,'alto':1600}  # €/kW (rango declarado, ver fuentes)
SPREAD={'bajo':40,'central':65,'alto':90}      # €/MWh capturado (rango declarado)
J_TO_GWH=1/3.6e12
rows=[]
for nom,d in V.items():
    e=emb[d['n']]; sup=e['cota_superficie']
    if d['cauce'] is not None: head=round(sup-d['cauce'],1); hmet='cota cauce (medida)'
    elif d['dam'] is not None: head=round(d['dam']-5,1); hmet='altura presa − 5 m (aprox.)'
    else: head=d['dem_toe']; hmet='DEM escala presa (estimación)'
    Vusable=d['cap']*FRAC                      # hm3
    Vm3=Vusable*1e6
    Ebruta=RHO*G*Vm3*head*J_TO_GWH             # GWh potencial
    Egen=Ebruta*ETA_T                          # GWh generados/ciclo
    Ebomb=Ebruta/ETA_P                         # GWh consumidos/bombeo
    P=Egen*1000/D_TURB                         # MW turbina
    Pbomb=Ebomb*1000/D_BOMB                    # MW bomba
    capex_c=P*1000*CAPEX['central']/1e6        # M€ central
    capex_b=P*1000*CAPEX['bajo']/1e6; capex_a=P*1000*CAPEX['alto']/1e6
    Eanual=Egen*CICLOS                         # GWh/año
    ing_c=Eanual*1000*SPREAD['central']/1e6    # M€/año central
    ing_b=Eanual*1000*SPREAD['bajo']/1e6; ing_a=Eanual*1000*SPREAD['alto']/1e6
    eur_kwh=capex_c*1e6/(Egen*1e6)             # €/kWh almacenado (central)
    drawdown=Vm3/(d['area']*1e4) if d['area'] else None
    rows.append(dict(nombre=nom, rio=d['rio'], cap_hm3=d['cap'], area_ha=d['area'], sup_m=sup,
        presa_m=d['dam'], cota_cauce=d['cauce'], head_m=head, head_met=hmet, dem_toe=d.get('dem_toe'),
        Vutil_hm3=round(Vusable,2), drawdown_m=round(drawdown,2) if drawdown else None,
        Ebruta_GWh=round(Ebruta,3), Egen_GWh=round(Egen,3), Ebomb_GWh=round(Ebomb,3), eta_rt=ETA_RT,
        P_MW=round(P,1), Pbomb_MW=round(Pbomb,1), capex_bajo_M=round(capex_b,1), capex_M=round(capex_c,1), capex_alto_M=round(capex_a,1),
        Eanual_GWh=round(Eanual,1), ing_bajo_M=round(ing_b,2), ing_M=round(ing_c,2), ing_alto_M=round(ing_a,2),
        eur_kwh=round(eur_kwh,2), fuente_presa=d['fuente_presa'], lat=e['lat'], lon=e['lon'],
        agua_actual_hm3=e['agua_actual_hm3'], slug=e['slug']))
# totales
tot={k:round(sum(r[k] for r in rows),2) for k in ['cap_hm3','Vutil_hm3','Ebruta_GWh','Egen_GWh','Ebomb_GWh','P_MW','capex_bajo_M','capex_M','capex_alto_M','Eanual_GWh','ing_bajo_M','ing_M','ing_alto_M']}
out=dict(fecha='2026-12-08', supuestos=dict(frac=FRAC,eta_t=ETA_T,eta_p=ETA_P,eta_rt=ETA_RT,d_turb=D_TURB,d_bomb=D_BOMB,ciclos=CICLOS,capex=CAPEX,spread=SPREAD,rho=RHO,g=G),
         omie=dict(fecha=omie['fecha'],min=pmin,max=pmax,spread_hoy=spread_hoy), rows=rows, totales=tot)
json.dump(out,open(f'{SCR}/bombeo_madrid.json','w'),ensure_ascii=False,indent=1)
with open(f'{SCR}/bombeo_madrid.csv','w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
print(f'\n{"embalse":13s}{"cap":>5s}{"cabeza":>7s}{"Vútil":>7s}{"Egen":>7s}{"MW":>7s}{"CAPEX":>8s}{"GWh/a":>7s}{"ing/M":>7s}{"€/kWh":>7s}')
for r in rows:
    print(f"{r['nombre']:13s}{r['cap_hm3']:5d}{r['head_m']:7.1f}{r['Vutil_hm3']:7.2f}{r['Egen_GWh']:7.3f}{r['P_MW']:7.1f}{r['capex_M']:8.1f}{r['Eanual_GWh']:7.1f}{r['ing_M']:7.2f}{r['eur_kwh']:7.2f}")
print(f"\nTOTAL cap={tot['cap_hm3']} hm3  Vútil={tot['Vutil_hm3']} hm3  Egen/ciclo={tot['Egen_GWh']} GWh  P={tot['P_MW']} MW  CAPEX={tot['capex_M']} M€ ({tot['capex_bajo_M']}-{tot['capex_alto_M']})  Eanual={tot['Eanual_GWh']} GWh  ing={tot['ing_M']} M€/año")
print('eta_rt=',ETA_RT,' spread_hoy=',spread_hoy)
