# Sintonía PID de un motor DC como articulación robótica

Proyecto de investigación del curso MEC223 Metodología de la Investigación, Escuela Profesional de Ingeniería Mecánica Eléctrica (FIMES), Universidad Nacional del Altiplano Puno, 2026.

**Autores:** Mamani Galindo, Renzo Gabriel; Ramos Yapo, Aquiles Taylor
**Docente:** Salinas Mena, Mateo Alejandro

Experimento por simulación: diseño factorial 2³ (Kp, Ki, Kd) con réplicas y puntos centrales, ANOVA, regresión múltiple y comparación con la sintonía de Ziegler–Nichols, más un análisis de robustez con 100 plantas.

## Archivos

- `Proyecto_Investigacion_PID_Mamani_Ramos.pdf` y `.docx`: versión final del proyecto.
- `texto_final.md`: el mismo texto en Markdown.
- `articulo-latex/`: el trabajo en formato de artículo científico a doble columna (`articulo_pid_motor_dc.tex` y su PDF compilado, 6 páginas). Las figuras salen de `figs.py`. Se compila con `pdflatex` o subiendo la carpeta a Overleaf.
- `simulacion/pid_doe.py`: modelo, diseño factorial, ANOVA, regresión, optimización y comparación.
- `simulacion/robustez.py`: prueba de las dos sintonías en 100 plantas con K y τ variados en ±30 %.
- `simulacion/*.csv`, `simulacion/*.json`: resultados que generan los scripts.
- `referencias_ieee.md`: lista de referencias en formato IEEE (el proyecto usa APA 7).

## Cómo reproducir los resultados

Requiere Python 3.10 o superior.

```
pip install numpy scipy pandas statsmodels
cd simulacion
python pid_doe.py
python robustez.py
```

Las semillas son fijas (2026 y 7), así que los resultados salen iguales a los del documento.
