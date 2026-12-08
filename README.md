# Bombeo en los embalses de Madrid sin hidroeléctrica

Estudio de prefactibilidad: potencial de almacenamiento por bombeo en los **7 embalses de Madrid sin central hidroeléctrica** (de los 14 del parte semanal de MITECO en OpenInfraES).

**Informe en vivo:** https://ntizar.github.io/bombeo-madrid/

## Resultados (supuestos declarados)
- 7 embalses · 341 hm³ de capacidad · 68,2 hm³ utilizables (20 %)
- **7,01 GWh/ciclo** · **1.169 MW** (descarga 6 h) · **2.559 GWh/año** (1 ciclo/día)
- CAPEX **1.402 M€** (935–1.870) · ~200 €/kWh (6 h) · ingresos 166 M€/año · payback bruto 8,4 años
- η ida-vuelta 0,783

## Método
1. Inventario: capa `agua-embalsada` de OpenInfraES (MITECO) → filtro espacial NUTS3 → 14 en Madrid.
2. Cruce con registro de plantas REE/ELECTRA + aprovechamientos MITECO → 7 con central, 7 sin. (El flag `hidroelectrico` de la capa NO es fiable.)
3. Cabezas: cota de cauce (Wikipedia/SEPREM) donde existe; altura de presa − 5 m si no; DEM a escala de presa (estimación) para Aceña y La Jarosa.
4. Física: E = ρ·g·V·h·η. V útil = 20 % capacidad. η turbina 0,90, bomba 0,87.
5. Economía: CAPEX 800–1.600 €/kW (ancla La Muela II 412 €/kW, 2013); margen neto de captura 40–90 €/MWh.

## Datos
- `datos/bombeo_madrid.json` — resultado completo por embalse + supuestos.
- `datos/bombeo_madrid.csv` — tabla.
- `scripts/` — cálculo y generador del informe.

## Fuentes
MITECO (Boletín Hidrológico), OpenInfraES, embalses.net (superficies), Wikipedia/SEPREM (presas), Open-Meteo/Copernicus GLO-90 (DEM), OMIE (precios), Público 2013 y El Mundo 2025 (costes), IRENA 2017.

Prefactibilidad con supuestos declarados; no sustituye a un proyecto de ingeniería. Cabezas de Aceña y La Jarosa estimadas por DEM (±40 %).
