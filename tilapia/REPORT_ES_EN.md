# L03 — Predicción de descensos de oxígeno / Prediction of dissolved-oxygen drops
**Ricardo Rubio Albacete · DATUM LAB** · 2026-12-17 · Draft / borrador exploratorio.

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

### Discusión y limitaciones
Anticipar descensos y predecir la concentración con bajo error son objetivos distintos. En E03 persistencia tiene menor MAE que OLS en los tres horizontes; la tendencia produce falsas alarmas frecuentes y errores grandes. Se conserva el resultado desfavorable sin reajuste. Los límites de la fuente (fechas y conteos discrepantes, apertura de estanque vs fase controlada, cobertura limitada, una instalación y distinta especie) impiden afirmar validez ecológica o predictiva para trucha. No hay etiquetas de bienestar ni hipoxia biológica. No se propone umbral operativo, ni se afirma reproducir LightGBM o Random Forest del artículo original.

### Reproducción
E01 y E02 conservan código, tablas y evidencia en directorios separados de la rama. Para E03, las URL y hashes originales constan en `results/evidence.json`. Descargar los tres archivos exactos en un directorio existente `originals`; no se redistribuyen aquí ni las medidas ni las previsiones individuales. Ejecutar:

```bash
python tilapia_e03.py --source-dir originals --output-root .
python verify_tilapia.py originals results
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

### Reproduction and references
Two E03 runs produced identical output SHA-256s. Independent reconstruction of source-grid aggregation, QR model fits, 17,073 forecasts and 18 metric rows passed. Source bytes/hashes, environment and protocol are in `results/evidence.json`; full raw and individual derived data retained privately, not redistributed. No Arrow/DuckDB check of E03. Use the commands above.

- Royer (2022), dataset [10.5281/zenodo.7309038](https://doi.org/10.5281/zenodo.7309038), related article [10.1007/s10499-022-01028-w](https://doi.org/10.1007/s10499-022-01028-w).
- Al-Khaldi, Ahmed M.; Dhandapani, Ragavesh; Al-Badri, Mohammed A. (2026). *Preliminary Field Evaluation of a Low-Cost IoT Workflow for Dissolved Oxygen Monitoring and Short-Horizon Forecasting in Nile Tilapia Aquaculture*. Sensors, 26, 4242. [10.3390/s26134242](https://doi.org/10.3390/s26134242). Authors' dataset: [DO-Forecasting-Tilapia-Dataset](https://github.com/AhmedTheNetCoder/DO-Forecasting-Tilapia-Dataset), CC BY 4.0, pinned source commit in manifest.
