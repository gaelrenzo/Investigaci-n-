# Metodología de la Investigación: trabajos del curso

Curso: MEC223 Metodología de la Investigación · FIMES · Universidad Nacional del Altiplano Puno, 2026
Integrantes: Mamani Galindo Renzo Gabriel · Ramos Yapo Aquiles Taylor
Docente asesor: Ing. Salinas Mena Mateo Alejandro (nombrado, Ing. Mecánico Electricista)

## Trabajos

| # | Trabajo | Documento principal | Diapositivas |
|---|---|---|---|
| 1 | MSR aplicada a calefacción por piso radiante | `pdf/MSR_piso_radiante_completo.pdf` | `diapositivas/optimizacion-msr/` |
| 2 | Sintonía PID de un motor DC como articulación robótica | `articulo-pid-motor-dc/Proyecto_Investigacion_PID_Mamani_Ramos.pdf` | `diapositivas/robotica-pid/` |
| 3 | Resolución de un grupo de problemas de optimización (MSOP) | `pdf/Resolucion_grupo_problemas_MSOP.pdf` (pendiente de subir) | (pendiente) |

### 1. MSR aplicada a calefacción por piso radiante

Modelo de superficie de respuesta de segundo orden para la temperatura operativa interior de una vivienda en Puno, en función de la temperatura de entrada del agua y la temperatura exterior (945 registros de campo).

- `pdf/MSR_piso_radiante_completo.pdf`: documento unificado (informe + artículo + anexo con el proyecto de Octave).
- `pdf/Informe_investigacion_MSR_piso_radiante.pdf`: informe de investigación (carátula, índice, problema, objetivos, hipótesis, marco teórico, metodología, resultados, discusión, conclusiones, recomendaciones y anexos).
- `pdf/Articulo_cientifico_MSR_piso_radiante.pdf`: artículo científico (formato para revista indexada en Scopus).
- `proyecto_octave/`: proyecto original (datos, script `superficie_respuesta.m`, resultados y figuras de Octave).
- `analisis/analisis_msr.py`: verificación del modelo en Python, diagnósticos adicionales y figuras para publicación (`figuras/`).
- `documentos/`: plantillas HTML/CSS y `construir_pdfs.py`, que genera los PDF.

Regenerar:
```bash
pip install numpy pandas scipy matplotlib openpyxl playwright pypdf
python3 analisis/analisis_msr.py
python3 documentos/construir_pdfs.py
```

### 2. Sintonía PID de un motor DC como articulación robótica

Experimento por simulación: diseño factorial 2³ (Kp, Ki, Kd) con réplicas y puntos centrales, ANOVA, regresión y comparación con Ziegler–Nichols, más un análisis de robustez con 100 plantas. Todo está en `articulo-pid-motor-dc/` (proyecto en PDF y DOCX, artículo en LaTeX a doble columna y scripts de simulación); ver su `README.md`.

### 3. Resolución de problemas de optimización (MSOP)

`pdf/Resolucion_grupo_problemas_MSOP.pdf` (pendiente de subir).

### Temperatura interior con piso radiante (trabajo aparte)

`analisis/analisis_temperatura_con_sistema.py` analiza las dos semanas del Excel `proyecto_octave/datos/HORARIOS_DATOS_CONSISTEMA_2_semanas.xlsx` (puntos del piso, interior frente a exterior, un modelo por semana y uno conjunto, confort). Resultados en `analisis/resultados_temperatura_con_sistema.txt` y `.json`; diapositivas en `diapositivas/temperatura/`.

## Diapositivas

En `diapositivas/` (ver su `README.md`). Para verlas, abre `presentacion.html` en el navegador; flechas ← → o clic para avanzar. Para PDF: Imprimir → Guardar como PDF.
