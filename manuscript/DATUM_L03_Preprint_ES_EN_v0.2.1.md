# L03 — Predicción de descensos de oxígeno / Prediction of dissolved-oxygen drops
**Ricardo Rubio Albacete · DATUM LAB** · 2026-12-17 · Preprint exploratorio v0.2.1 — difusión autorizada, sin validación de campo / release-authorized exploratory preprint, no field validation.

**ORCID:** [0009-0000-2425-584X](https://orcid.org/0009-0000-2425-584X) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) (texto original / original manuscript).

## Español

### Resumen
Se comparan persistencia, extrapolación lineal y mínimos cuadrados ordinarios (OLS) en horizontes 1, 3 y 6 horas. Se conservan tres ejercicios distintos: simulación (E01), exploración horaria de trucha con Royer (E02), y contraste metodológico externo de tilapia con datos reales de alta frecuencia (E03). No se entrenó en el conjunto de prueba ni se ajustaron umbrales tras evaluar los resultados. El objetivo es explorar el compromiso entre precisión numérica y anticipación de descensos; no validar una alarma biológica ni un producto de control.

### Método
E01: 60 series sintéticas de entrenamiento y 90 de prueba, de siete días, a intervalos de 15 min, con descensos graduales/abruptos y series limpias. E02: 696 registros horarios de Royer, 417 para entrenamiento, 279 para prueba cronológica; umbral 6 mg/L ilustrativo y percentil 5 de entrenamiento 8,888 mg/L. E03: datos de Al-Khaldi et al. (2026) de un estanque de tilapia y una instalación controlada de validación; refit independiente del modelo, no transferencia de coeficientes Royer ni reproducción de los modelos de los autores.

E03 adquirió los archivos originales y verificó sus hashes Git. El archivo agregado publicado tiene 897 filas y fechas hasta 27 de abril, no las 3.041 ventanas descritas; quedó fuera del cálculo. Archivo preliminar bruto: 41.663 lecturas, 6.359 con fechas a partir del inicio de la fase de validación (excluidas), 539 duplicados exactos y 4 filas de marcas temporales conflictivas (excluidas); 34.761 lecturas usadas. Archivo de validación bruto: 102.670 lecturas únicas. Media de bloques de 5 minutos con >=30 observaciones válidas; registro de la media al cierre, sin imputación. 750/1.329 ventanas elegibles preliminares y 2.276/2.519 de validación. Cada horizonte usa las mismas ventanas para los tres modelos, con objetivos completos antes de corte y regresión ajustada solo en datos preliminares.

Nota sobre el protocolo congelado: la expresión "gaps in history" se implementó como validez de las posiciones de los retardos requeridos, no como exigencia de las 288 celdas históricas completas. Las celdas intermedias no utilizadas pueden estar ausentes; sí se exige continuidad completa entre origen y objetivo. Esta precisión de alcance no cambió ningún cálculo después de ver resultados. Los coeficientes OLS se estiman con retardos 0,1,2,3,6,12,24 h y ciclo diario seno/coseno. Tendencia lineal basada en diferencia de la última hora. Persistencia replica la medida actual. Solo se permite alarma si el valor presente está en o sobre el umbral y la previsión por debajo; por construcción persistencia no emite avisos previos.

### Resultados
E01: la tendencia anticipó todos los episodios graduales elegibles en simulación; ningún método anticipó los abruptos. E02: no hubo medidas por debajo de 6 mg/L. Con el umbral relativo de 8,888 mg/L a 6 h, tendencia detectó 27/29 episodios con 16 grupos falsos, MAE 3,467 mg/L; OLS detectó 8/29, 2 grupos falsos y MAE 0,828 mg/L; persistencia, 0/29 y MAE 0,867 mg/L.

E03: 17 medias válidas de cinco minutos por debajo de 6 mg/L en el período de validación; mínimo 4,906 mg/L. No son diagnósticos de hipoxia. Umbral relativo preliminar P05 = 7,033696 mg/L. Modelos OLS ajustados con 212/188/152 orígenes para horizontes 1/3/6 h, rank 10; evaluación 1.953/1.905/1.833 orígenes respectivos.

| Horizonte | Método | MAE mg/L | RMSE mg/L | Episodios bajo 6 detectados/elegibles | Grupos falsos |
|---|---|---:|---:|---:|---:|
| 1 h | Persistencia | 0,562 | 0,728 | 0/12 | 0 |
| 1 h | Tendencia | 0,971 | 1,305 | 10/12 | 86 |
| 1 h | OLS | 0,868 | 1,113 | 0/12 | 0 |
| 3 h | Persistencia | 0,623 | 0,828 | 0/11 | 0 |
| 3 h | Tendencia | 2,088 | 2,864 | 11/11 | 215 |
| 3 h | OLS | 0,688 | 0,869 | 0/11 | 0 |
| 6 h | Persistencia | 0,730 | 0,939 | 0/7 | 0 |
| 6 h | Tendencia | 3,881 | 5,319 | 7/7 | 228 |
| 6 h | OLS | 0,764 | 0,956 | 0/7 | 0 |

La tendencia anticipó los 7 episodios elegibles a 6 h (media 5,702 h hasta el cruce entre detectados), con 250,763 grupos falsos por semana equivalente de orígenes evaluables. A umbral relativo 7,033696 detectó 109/109 con 101 grupos falsos. No comparar directamente tasas entre E02 y E03 sin tener en cuenta resolución, esquema de elegibilidad y contexto. Consultar todos los resultados en `results/summary.csv`.

### Sensibilidad posterior y cobertura

Se observan 16 cruces descendentes a través de 6 mg/L entre ventanas válidas adyacentes, pero solo siete son elegibles a 6 h. Exigir 24 horas completas reduce orígenes evaluados de 1.833 a 1.573: tendencia detecta 7/7 con 189 grupos sin cruce, MAE 3,737 mg/L y 71 predicciones negativas, frente a 228, 3,881 y 83 originalmente. No se modifican los resultados originales ni se seleccionan parámetros. La cobertura de futuro completo condiciona la evaluación y no representa cobertura en operación.

### Discusión y limitaciones
Anticipar descensos y predecir la concentración con bajo error son objetivos distintos. En E03 persistencia tiene menor MAE que OLS en los tres horizontes; la tendencia produce falsas alarmas frecuentes y errores grandes. Se conserva el resultado desfavorable sin reajuste. Los límites de la fuente (fechas y conteos discrepantes, apertura de estanque vs fase controlada, cobertura limitada, una instalación y distinta especie) impiden afirmar validez ecológica o predictiva para trucha. No hay etiquetas de bienestar ni hipoxia biológica. No se propone umbral operativo, ni se afirma reproducir LightGBM o Random Forest del artículo original.

### Reproducción
E01 y E02 conservan código, tablas y evidencia en directorios separados de la rama. Para E03, las URL y hashes originales constan en `results/evidence.json`. Descargar los tres archivos exactos en un directorio existente `originals`; no se redistribuyen aquí ni las medidas ni las previsiones individuales. Ejecutar:

```bash
python tilapia_e03.py --source-dir originals --output-root .
python verify_tilapia.py originals <nuevo-directorio-de-ejecucion>
```

La repetición produce exactamente las cuatro tablas (huellas SHA-256 iguales), y el verificador independiente reproduce las 1.329 y 2.519 celdas de la rejilla, 17.073 previsiones y 18 filas de métricas mediante agregación independiente y ajuste QR. No se comprobó Parquet/Arrow o DuckDB en E03. El expediente privado completo queda conservado; resultado exploratorio, no aceptación científica ni autorización editorial.

## English

### Abstract
Three simple forecast methods (persistence, linear extrapolation, direct ordinary least squares) are compared at 1, 3 and 6 h across a synthetic pilot (E01), hourly trout data (Royer, E02), and a separate observed tilapia dataset (E03). The exercises assess forecast errors versus advance warning and report unfavorable results; no operational or biological hypoxia validation is claimed.

### Methods
E01: 60 synthetic independent training series and 90 independent test series, 15-min resolution, seven days, gradual, abrupt and clean conditions. E02: 696 hourly observations, first 417 train, remaining 279 test; illustrative 6 mg/L and training P05 8.888 mg/L. E03: raw published dataset of Al-Khaldi et al. (2026), open pond development versus controlled tilapia deployment. This replicates the method family with independently fitted coefficients, not the fitted Royer model or the original authors' ML workflow.

The source aggregate file (897 rows through April 27 versus documented 3,041) was excluded. Of 41,663 offline raw records, 6,359 timestamps at/after live start, 539 exact duplicate rows and four conflicting timestamp rows were excluded; 34,761 observations used. Live file: 102,670 unique rows. Valid 5-min means require at least 30 unique valid observations, available only at window close; no imputation. 750/1,329 offline and 2,276/2,519 live valid windows. The implementation requires exact valid values at lag positions, not complete 24-h history between them; only origin-to-target intervals must be complete. This clarifies the frozen protocol phrase about history gaps; calculations were not changed after scoring. Lag durations 0,1,2,3,6,12,24 h plus daily sine/cosine; trend uses the most recent 1-h change. No live observations used in fitting or threshold selection. Persistence cannot generate a pre-crossing alarm by construction.

### Results and discussion
E01: trend detected all eligible gradual events in the generator; no model anticipated eligible abrupt events. E02: no measurements <6 mg/L. At relative threshold 8.888 mg/L and 6 h, trend 27/29 with 16 false groups and 3.467 mg/L MAE; OLS 8/29 with 2 false groups, 0.828 MAE; persistence 0/29, 0.867 MAE.

E03: 17 valid 5-min means below 6 mg/L, minimum 4.906; offline P05 7.033696. At 1, 3, 6 h, evaluated 1,953, 1,905, 1,833 origins; fitted 212, 188, 152 training origins, rank 10. The full numerical table appears above. At 6 h, trend detected 7/7 eligible crossings, with 228 false groups and 3.881 mg/L MAE (mean lead 5.702 h among detections, 250.763 false groups per evaluable origin-week). Persistence and OLS detected none; MAE 0.730 and 0.764 mg/L. At relative threshold, trend 109/109 with 101 false groups. Persistence had lower MAE than OLS at all tested horizons. Precision and warning sensitivity diverge. No retuning was applied. Different sampling frequency, eligibility, environment and species limit comparison; no biological outcomes, no aquaculture trout field validation, no operational threshold.

### Post-hoc sensitivity and coverage
Across valid adjacent windows, 16 downward crossings of 6 mg/L were observed but only seven are eligible at six hours. Full 24-h history reduces evaluated origins to 1,573 from 1,833; trend detects 7/7 with 189 unmatched groups, MAE 3.737 mg/L, and 71 negative predictions (228, 3.881 and 83 originally). Complete future is an evaluation criterion only; operational coverage not established. Original results remain intact.

### Reproduction and references
Two E03 runs produced identical output SHA-256s. Independent reconstruction of source-grid aggregation, QR model fits, 17,073 forecasts and 18 metric rows passed. Source bytes/hashes, environment and protocol are in `results/evidence.json`; full raw and individual derived data retained privately, not redistributed. No Arrow/DuckDB check of E03. Use the commands above; the independent verifier needs all regenerated output files, not the aggregate-only repository results directory.

- Royer (2022), dataset [10.5281/zenodo.7309038](https://doi.org/10.5281/zenodo.7309038), related article [10.1007/s10499-022-01028-w](https://doi.org/10.1007/s10499-022-01028-w).
- Al-Khaldi, Ahmed M.; Dhandapani, Ragavesh; Al-Badri, Mohammed A. (2026). *Preliminary Field Evaluation of a Low-Cost IoT Workflow for Dissolved Oxygen Monitoring and Short-Horizon Forecasting in Nile Tilapia Aquaculture*. Sensors, 26, 4242. [10.3390/s26134242](https://doi.org/10.3390/s26134242). Authors' dataset: [DO-Forecasting-Tilapia-Dataset](https://github.com/AhmedTheNetCoder/DO-Forecasting-Tilapia-Dataset), CC BY 4.0, pinned source commit in manifest.


## Reproducción portátil / Portable reproduction

La variante `royer/royer_exploratory_portable.py` exige rutas explícitas para entrada y salida, sin cambiar cálculos, y la ejecución nueva registra su propia huella. La versión histórica v0.2 y su evidencia conservan sus hashes originales. / The portable runner requires explicit input and output paths; only CLI defaults changed, and new runs record their own code hash. Historical v0.2 and its evidence remain unchanged.

## Declaración editorial / Editorial statement

Trabajo exploratorio de DATUM LAB, con asistencia de IA en diseño, código, ejecución, revisión y redacción. El autor autorizó su difusión como preprint exploratorio el 17 de diciembre de 2026. No ha pasado revisión por pares ni aceptación científica de campo. No contiene datos empresariales privados; las observaciones originales de terceros no se incluyen en el documento. Texto original: CC BY 4.0; código: MIT. Los datos de terceros conservan sus propios derechos y no se redistribuyen. / AI assisted design, code, execution, review and drafting. The author authorized distribution as an exploratory preprint on 17 December 2026. Not peer-reviewed or scientifically accepted for field use. No private employer data; third-party observations are not included. Original manuscript: CC BY 4.0; code: MIT. Third-party data retain their own rights and are not redistributed.

---

## Anexo histórico / Historical appendix

El dictamen de revisión v0.2 se conserva sin alterar como evidencia del estado previo a la autorización de difusión. Las referencias a aprobación o licencia pendientes en ese dictamen son históricas, no el estado editorial de v0.2.1. No se modifican cálculos ni limitaciones. / The v0.2 review is preserved unchanged as evidence of pre-release status. Its pending authorization and licensing statements are historical, not the editorial status of v0.2.1. Calculations and scientific limitations are unchanged.

## L03 — Revisión crítica v0.2 / Critical review v0.2

17 de diciembre de 2026 · DATUM LAB · Revisión asistida por IA, no revisión por pares ni aprobación del autor. / AI-assisted review, neither peer review nor author approval.

## Español
- **Integridad:** se verificaron las cuatro huellas de las rejillas y resultados de E03; una nueva implementación QR reproduce las 18 filas de métricas originales. SQLite confirma 750/1.329 ventanas válidas de entrenamiento, 2.276/2.519 de validación. 7 y 17 medias válidas bajo 6 mg/L, respectivamente. Sin reentrenar con validación ni ajustar regla.
- **Sensibilidad post hoc:** se exige ahora historial continuo de 24 h, además de futuro completo para evaluar; se mantiene intacto el análisis original de retardos exactos. El número de orígenes para entrenamiento permanece 212/188/152; para evaluación desciende a 1.633/1.609/1.573 desde 1.953/1.905/1.833. A seis horas, la tendencia conserva 7/7 cruces elegibles, pero 189 grupos sin cruce y MAE 3,737 mg/L (original 228 y 3,881). OLS y persistencia 0/7; MAE 0,757 y 0,753. No hay mejora que justifique selección operacional.
- **Cobertura:** se observan 16 cruces descendentes a través de 6 mg/L entre ventanas válidas adyacentes; solo 7 satisfacen elegibilidad a 6 h (ambos criterios). No equivale a detectar 100% de todos los episodios. Con retardos exactos, 1.905 orígenes a 6 h disponen de variables causales pero solo 1.833 tienen futuro completo (72 excluidos), además de restricciones por borde de serie e historial. El futuro completo es criterio de evaluación, no variable de predicción, y limita la representatividad; no reportar estos resultados como cobertura operativa en vivo.
- **Plausibilidad:** tendencia produce 83 predicciones negativas en 1.833 orígenes a 6 h, y 71/1.573 con historial continuo. No se recortan retrospectivamente; queda explícito que son físicamente imposibles. Persistencia no emite alarmas por construcción. Las métricas de grupos y episodios tienen unidades distintas; no son matriz de confusión biológica. No estimar intervalos iid a partir de orígenes solapados ni seleccionar modelos con el conjunto de prueba.
- **Dictamen:** apto como candidato exploratorio de comparación de métodos y resultado desfavorable. No valida predicción de hipoxia en trucha. Fuente de tilapia, discrepancias de fechas/conteos y E02 sin cruces de 6 mg/L. Originales E01–E03 inalterados. No operación. No se dispone de Arrow/DuckDB en este entorno; SQLite no los sustituye como verificación Parquet. Pendientes: autoría, derechos, autorización de difusión y datos independientes con suficientes episodios y control biológico/operativo. La primera ejecución del control post hoc falló al serializar un entero NumPy; se corrigió la exportación, no las ecuaciones ni el resultado anterior.

## English
Four E03 output hashes checked. New QR implementation reproduced all 18 original score rows; SQLite checks 750/1,329 valid offline and 2,276/2,519 live five-minute windows, 7 and 17 respectively below 6 mg/L. A post-hoc continuous 24-hour history requirement reduces evaluation origins from 1,953/1,905/1,833 to 1,633/1,609/1,573; training counts remain 212/188/152. Six-hour trend: 7/7 eligible crossings, 189 unmatched alert groups, MAE 3.737 mg/L versus 228 and 3.881 originally; OLS and persistence 0/7, MAE 0.757 and 0.753. Across adjacent observed valid windows there are 16 downward crossings; only 7 qualify at six hours. At exact-lag criterion 1,905 candidate origins have causal features and lie within the horizon boundary, of which 72 lack complete future coverage and are excluded. This conditional evaluation is not real-time coverage. Trend yields 83/1,833 physically impossible negative forecasts (71/1,573 with continuous history); these were deliberately not clipped. Persistence cannot generate pre-crossing alarms by construction. Overlapping origins preclude naive iid inference; no model/threshold retuning. Initial audit export error (NumPy integer JSON serialization) fixed without altering original calculations. Exploratory negative results candidate only, not biological hypoxia or trout validation. No Arrow/DuckDB execution; SQLite is supplementary. Author/rights review and release authorization pending.

## Reproducción / Reproduction
From `tilapia/`, obtain exact sources in `originals/` as listed in `results/evidence.json`; run `python tilapia_e03.py --source-dir originals --output-root .`. With its NEW directory `<run>`, run `python verify_tilapia.py originals <run>` and, from repository root, `python review/check_l03.py tilapia/<run>`. The repository `tilapia/results/` intentionally contains aggregate data only: it is NOT sufficient as input for the independent verifier. Full output CSVs must be regenerated from pinned originals. See `review/check_l03.json` and manifest. Retain the original protocol without edits.
