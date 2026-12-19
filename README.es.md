# DATUM LAB — Predicción temprana de descensos de oxígeno disuelto en trucha arcoíris (L03)

**Zenodo · v0.2.3** [10.5281/zenodo.25421573](https://doi.org/10.5281/zenodo.25421573)

## Preprint ilustrado v0.2.3 · 2026-12-18

[English PDF](manuscript/DATUM_L03_Article_EN_v0.2.3.pdf) · [PDF español](manuscript/DATUM_L03_Article_ES_v0.2.3.pdf) · [Suplemento / Supplement](manuscript/DATUM_L03_Supplement_ES_EN_v0.2.3.pdf)

Ediciones separadas por idioma. Investigación exploratoria sin validación de campo ni revisión por pares. Versiones anteriores a continuación.

[English](README.md)

**Autor:** Ricardo Rubio Albacete · DATUM LAB · [ORCID](https://orcid.org/0009-0000-2425-584X)

## Preprint exploratorio v0.2.1 — 17-12-2026

[PDF bilingüe](manuscript/DATUM_L03_Preprint_ES_EN_v0.2.1.pdf) · [Texto fuente](manuscript/DATUM_L03_Preprint_ES_EN_v0.2.1.md) · [Derechos y difusión](publication/RIGHTS_AND_RELEASE.md) · [Manifiesto SHA-256](publication/PUBLICATION_MANIFEST.json).

El autor autorizó su difusión como preprint exploratorio el 17-12-2026. No revisado por pares ni validado en campo; no es una consigna operacional. El texto original está bajo CC BY 4.0, el software MIT; los datos de terceros conservan sus derechos.

## Candidato editorial histórico v0.2 (17-12-2026)

[Manuscrito bilingüe revisado](manuscript/DATUM_L03_Candidate_ES_EN_v0.2.md) · [Revisión crítica](review/REVIEW_ES_EN.md) · [Manifiesto de auditoría](review/REVIEW_MANIFEST.json).

Sensibilidad posterior con 24 h continuas: 7/7 cruces elegibles de 16 observados a 6 h, 189 grupos sin cruce, 71 previsiones negativas. Sin política de alarmas ni validación en trucha. Los resultados previos quedan intactos; el candidato actual sustituye interpretaciones editoriales anteriores, no las evidencias congeladas. Candidato histórico, sustituido por v0.2.1 arriba.

## Pregunta y hallazgos preliminares

Comparar persistencia, tendencia lineal y mínimos cuadrados ordinarios (OLS) a 1, 3 y 6 h. Piloto **sintético** L03-E01: 60 series de entrenamiento y 90 de prueba independientes, siete días cada una a intervalos de 15 minutos, con descensos graduales, abruptos y condiciones limpias simuladas. La tendencia detectó todos los episodios graduales elegibles del generador sintético; ningún modelo anticipó los abruptos elegibles. No son resultados de campo. Véase [resumen sintético](pilot/L03_summary.csv).

## Exploración externa (Royer E02)

696 observaciones horarias de julio de 2019; división cronológica: 417 primeras para entrenamiento y 279 restantes para prueba. Solo se emplean observaciones presentes y pasadas de salida; los objetivos de entrenamiento preceden al corte. OLS usa retardos 0,1,2,3,6,12,24 h y seno/coseno diario. El umbral relativo de valores bajos, 8,888 mg/L, corresponde al percentil 5 del entrenamiento. No se registraron observaciones bajo el umbral ilustrativo independiente de 6 mg/L.

| Horizonte | Método | MAE | RMSE | Detectados / elegibles | Antelación media (h) | Grupos falsos |
|---|---|---:|---:|---:|---:|---:|
| 1 h | Persistencia | 0,515 | 0,755 | 0/30 | — | 0 |
| 1 h | Tendencia | 0,839 | 1,225 | 4/30 | 1,000 | 23 |
| 1 h | OLS | 0,514 | 0,707 | 0/30 | — | 5 |
| 3 h | Persistencia | 0,723 | 0,953 | 0/29 | — | 0 |
| 3 h | Tendencia | 1,871 | 2,747 | 18/29 | 2,056 | 22 |
| 3 h | OLS | 0,703 | 0,913 | 2/29 | 2,000 | 3 |
| 6 h | Persistencia | 0,867 | 1,120 | 0/29 | — | 0 |
| 6 h | Tendencia | 3,467 | 4,996 | 27/29 | 4,667 | 16 |
| 6 h | OLS | 0,828 | 1,054 | 8/29 | 2,625 | 2 |

Umbral 8,888 mg/L, errores en mg/L; exposición a 6 h: 1,625 semanas (tendencia ~9,85 y OLS ~1,23 grupos falsos/semana). La alarma exige valor actual >= umbral y pronóstico < umbral; la persistencia no puede avisar anticipadamente por construcción. Un grupo falso es una secuencia contigua de alarmas sin cruce descendente real dentro del horizonte de cualquiera de sus orígenes. El denominador de episodios varía según horizonte por la exigencia de ventanas previas completas. Exposición breve, sin intervalos de incertidumbre ni prueba externa ni etiquetas de hipoxia biológica. A 6 mg/L la sensibilidad no está definida, no es cero. No se acepta ningún modelo para despliegue operativo. Los resultados apuntan a un compromiso entre precisión numérica y sensibilidad de detección, no a una política de alarmas seleccionada.

## Dataset Royer: reproducción

Para nuevas ejecuciones, [variante portátil](royer/royer_exploratory_portable.py) con `--source` y `--output-root` obligatorios. Se conserva el script histórico por trazabilidad; la variante portátil no se ha vuelto a ejecutar con el ZIP fuente.

Obtener el ZIP original de Edouard Royer (2022), *Royer & Pastres, Kalman Filter applied to Oxygen estimation in Land-based Aquaculture*, Zenodo v1: [10.5281/zenodo.7309038](https://doi.org/10.5281/zenodo.7309038) (MD5 publicado `f7571e6edc47bb8421205ce2161b0f20`; CC BY 4.0 según procedencia original). Artículo relacionado [10.1007/s10499-022-01028-w](https://doi.org/10.1007/s10499-022-01028-w). No se redistribuyen el ZIP fuente, las filas emparejadas ni los pronósticos individuales. El resumen incluido es un derivado de DATUM LAB, no un resultado original de los autores.

Ejecutar en un entorno con NumPy, pandas, pyarrow y DuckDB (Python normal, no optimizado):

```bash
python royer/royer_exploratory_v02.py --source /ruta/al/royer.zip --output-root /ruta/a/directorio-existente
python royer/audit_royer.py /ruta/al/directorio-de-ejecucion --code royer/royer_exploratory_v02.py
```

Se conserva el código exacto v0.2, incluidos sus valores por defecto históricos, para mantener su huella SHA-256; especificar siempre las rutas explícitamente. Véanse la [evidencia original](royer/evidence.json), la [auditoría independiente del CSV](royer/audit_royer.json) y los [18 casos agregados](royer/summary.csv). La ejecución del 2026-12-16 registró equivalencia Arrow y DuckDB; el 2026-12-17 se verificaron las seis huellas CSV/Parquet y se recalcularon todas las predicciones y métricas a partir de los CSV aportados (diferencia máxima de predicción: 4,88e-11 mg/L). El ZIP original no se aportó a esta revisión, Parquet no se decodificó independientemente aquí y las versiones de dependencias de la ejecución original no constan en su evidencia; no se declara reproducibilidad externa.

## Contraste exploratorio externo adicional (tilapia E03)

Fuente independiente de acuicultura de tilapia en agua dulce (Al-Khaldi et al., 2026, DOI 10.3390/s26134242). El entrenamiento se limitó a fechas estrictamente anteriores a la validación; se excluyeron 6.359 filas offline en ese límite. Hubo 17 agregados válidos de cinco minutos por debajo de 6 mg/L. A 6 h, la tendencia detectó 7/7 episodios elegibles con 228 grupos de falsa alarma; persistencia y OLS detectaron 0/7 sin grupos de falsa alarma. Son cruces de concentración, no etiquetas de hipoxia biológica ni validación en trucha. Véanse [informe bilingüe](tilapia/REPORT_ES_EN.md), [protocolo](tilapia/PROTOCOL_L03_E03_ES_EN.md), [resumen](tilapia/results/summary.csv), [evidencia](tilapia/results/evidence.json) y [verificación independiente](tilapia/verification.json).

## Reproducción y evidencias

Se preservan el [protocolo congelado del piloto sintético conjunto](pilot/PROTOCOL_ES_EN.md), las [fuentes](pilot/SOURCES_ES_EN.md), el [código](pilot/run.py) y el [manifiesto de ejecución](pilot/evidence.json). Ejecutar los tres pilotos conjuntamente con `python pilot/run.py --output-root <directorio-existente>` en un entorno con NumPy, pandas y matplotlib. Arrow/DuckDB solo se usan si están disponibles. La ejecución original registró repetición determinista; el 2026-12-17 se cotejaron las huellas de las nueve tablas CSV y seis figuras. Este borrador contiene las tablas de resumen/escenarios pertinentes; el resto se puede regenerar y el archivo original completo permanece en DATUM LAB. No se utilizan datos empresariales.

## Estado científico

Investigación exclusivamente exploratoria. No se declara aceptación científica, consigna operativa, despliegue ni validación de campo independiente. La autorización de publicación se limita al preprint v0.2.1. Las fuentes de terceros conservan sus derechos respectivos. El software original se rige por la licencia MIT del repositorio.

[L01 — Biometric sampling](https://github.com/p0p1as71/datum-trout-biometric-sampling) · [L01 preprint](https://doi.org/10.5281/zenodo.25167461)
