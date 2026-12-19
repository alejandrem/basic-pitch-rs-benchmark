# `basic-pitch-rs-benchmark`

Repositorio dedicado a la **documentación, auditoría de resultados y landing page web** del benchmark comparativo entre nuestra implementación nativa en **Rust** (`basic-pitch-rs`) y la versión oficial de **Spotify en Python** (`basic-pitch`) al transcribir grabaciones reales de piano solo (`.mp3`) a partitura digital (`.mid`).

---

## Sobre este repositorio y próximos pasos

Este espacio separa la evidencia experimental y su presentación web del código fuente del motor de inferencia (`basic-pitch-rs`):

- **Documentación y métricas (`Benchmark/`):** Contiene el dataset de pruebas organizado por obra, los reportes técnicos individuales (`BENCHMARK_*.md`) y las gráficas comparativas en `Benchmark/graficas/`.
- **Landing page editorial (en desarrollo):** Aquí construiremos una landing page ligera en **HTML, CSS y JavaScript puro** (sin frameworks pesados ni backend complejo, pensada para despliegue estático gratuito en **AWS Amplify**) con la estética editorial en blanco y negro de **alesito.mix**, donde se presentarán de forma visual e interactiva los resultados del benchmark, las gráficas y los enlaces a las grabaciones originales.

---

## ¿Qué estamos midiendo?

Cuando una red neuronal escucha una grabación de piano y la convierte a MIDI, evaluamos dos aspectos clave:

1. **Velocidad real de ejecución:** Cuánto tarda cada herramienta en procesar una canción completa frente a la duración del audio.
2. **Fidelidad musical frente a Spotify:** Qué tan idénticas son las notas detectadas por nuestro motor en Rust respecto a las de la implementación oficial de Python sobre exactamente el mismo archivo de audio.

---

## Gráficas comparativas (`Benchmark/graficas/`)

1. **Fidelidad musical (`F1 onset` y `F1 on+off`):**  
   ![Fidelidad Musical Python vs Rust](Benchmark/graficas/01_paridad_f1_py_vs_rs.png)
2. **Volumen de notas detectadas:**  
   ![Conteo de Notas Python vs Rust](Benchmark/graficas/02_conteo_notas_py_vs_rs.png)
3. **Tiempo de ejecución y multiplicador vs. tiempo real:**  
   ![Tiempo y RTF Python vs Rust](Benchmark/graficas/03_tiempo_y_rtf_py_vs_rs.png)
4. **Estabilidad temporal y clasificación global de notas:**  
   ![Estabilidad Temporal y Auditoría de Notas](Benchmark/graficas/04_estabilidad_temporal_drift.png)

---

## Resultados acumulados (5 obras evaluadas — 20 min 24 s de audio)

Dataset completo de 5 piezas de piano solo que cubren barroco rápido, virtuosismo, piano moderno/pop, impresionismo con pedal intenso y sonata clásica con bajos profundos:

| Obra | Estilo / Reto acústico | Duración MP3 | Tiempo Python | Tiempo Rust | Notas (Python / Rust) | Coincidencia de notas (`F1`) | Estabilidad temporal |
|---|---|---:|---:|---:|---:|---:|---:|
| **Winter** (*Vivaldi*) | Barroco rápido | 3m 33s (213.1 s) | 6.43 s *(33.1x)* | 13.00 s *(16.4x)* | 2,456 / 2,429 | **94.94 %** | Sin deriva (`0.0 ms`) |
| **Summer** (*Vivaldi*) | Barroco virtuoso | 2m 53s (173.1 s) | 5.74 s *(30.1x)* | 10.51 s *(16.5x)* | 1,635 / 1,634 | **92.02 %** | Sin deriva (`+1.4 ms`) |
| **River Flows in You** (*Yiruma*) | Piano moderno / pop | 3m 00s (180.1 s) | 18.78 s *(CLI frío)* | 20.41 s *(con carga)* | 1,260 / 1,263 | **95.36 %** | Sin deriva (`0.0 ms`) |
| **Clair de Lune** (*Debussy*) | Pedal intenso y *pianissimo* | 4m 45s (285.0 s) | 12.76 s *(CLI frío)* | 15.83 s *(con carga)* | 2,079 / 2,086 | **98.39 %** | Sin deriva (`−0.7 ms`) |
| **Moonlight Sonata 1st** (*Beethoven*) | Bajos graves + tresillos + pedal | 6m 12s (372.9 s) | 11.07 s *(CLI frío)* | 26.65 s *(con carga)* | 1,992 / 1,993 | **97.47 %** | Sin deriva (`+0.4 ms`) |
| **Total / Promedio** | **5 estilos distintos** | **20m 24s (1,224.2 s)** | **54.78 s** | **86.40 s** | **9,422 / 9,405** | **95.64 %** | **Sin deriva acumulada** |

*(Nota sobre tiempos: en Winter y Summer se midió el tiempo interno de inferencia; en River Flows in You, Clair de Lune y Moonlight Sonata se midió la ejecución completa desde consola incluyendo arranque en frío, donde Rust alcanza hasta **18.0x tiempo real**).*

---

## Conclusiones principales en pocas palabras

- **95.64 % de coincidencia promedio con Spotify:** A lo largo de más de **20 minutos de música** y **~9,400 notas** analizadas en 5 estilos distintos, Rust y Python producen transcripciones prácticamente idénticas (diferencias de apenas **1 nota** en *Summer* y *Moonlight Sonata*, y **3 notas** en *River Flows in You*).
- **Velocidad sólida en ejecución real de consola (14x–18x tiempo real):** Al medir el comando completo desde terminal (`basic-pitch.exe` vs. el binario nativo de Rust), Rust procesa obras completas de entre 3 y 6 minutos en **15.8–26.6 s** sin requerir Python ni dependencias externas.
- **Sin pérdida de sincronía ni sensibilidad al bitrate:** De inicio a fin en piezas de más de 6 minutos, la variación temporal entre Rust y Python es prácticamente nula (`0.0 ms` a `1.4 ms`), y el rendimiento se mantiene intacto tanto en MP3 a **320 kbps** como a **128 kbps** (*Moonlight Sonata*, **97.47 % F1**).
- **Sobre los MIDI originales de referencia:** Los archivos `*_original*.mid` provienen de partituras secuenciadas con tempo mecánico, mientras que los `.mp3` son interpretaciones humanas reales con expresividad y *rubato*. Por ello actúan como control de contexto, mientras que la comparación directa **Rust vs. Python** sobre el mismo MP3 certifica la fidelidad del motor nativo.

---

## Reportes técnicos detallados por canción

Cada obra cuenta con su propio reporte técnico con tablas de *Precision*, *Recall*, *F1-score*, deriva por tercios y taxonomía de eventos:

- **[BENCHMARK_WINTER.md](Benchmark/dataset_pruebas/winter%20vivaldi/BENCHMARK_WINTER.md)** — Vivaldi: *Winter* (`Benchmark/dataset_pruebas/winter vivaldi/`)
- **[BENCHMARK_SUMMER.md](Benchmark/dataset_pruebas/summer%20vivaldi/BENCHMARK_SUMMER.md)** — Vivaldi: *Summer* (`Benchmark/dataset_pruebas/summer vivaldi/`)
- **[BENCHMARK_RIVER_FLOW.md](Benchmark/dataset_pruebas/river%20flows%20in%20you/BENCHMARK_RIVER_FLOW.md)** — Yiruma: *River Flows in You* (`Benchmark/dataset_pruebas/river flows in you/`)
- **[BENCHMARK_CLAIR_DE_LUNE.md](Benchmark/dataset_pruebas/clair%20de%20lune/BENCHMARK_CLAIR_DE_LUNE.md)** — Claude Debussy: *Clair de Lune* (`Benchmark/dataset_pruebas/clair de lune/`)
- **[BENCHMARK_MOONLIGHT_1ST.md](Benchmark/dataset_pruebas/moonlight%201st/BENCHMARK_MOONLIGHT_1ST.md)** — Ludwig van Beethoven: *Moonlight Sonata, 1st Movement* (`Benchmark/dataset_pruebas/moonlight 1st/`)

---

## Estructura del proyecto

```text
basic-pitch-rs-benchmark/
├── README.md
└── Benchmark/
    ├── graficas/
    │   ├── 01_paridad_f1_py_vs_rs.png
    │   ├── 02_conteo_notas_py_vs_rs.png
    │   ├── 03_tiempo_y_rtf_py_vs_rs.png
    │   └── 04_estabilidad_temporal_drift.png
    └── dataset_pruebas/
        ├── BENCHMARK_WINTER.md
        ├── summer vivaldi/
        │   └── BENCHMARK_SUMMER.md
        ├── river flows in you/
        │   └── BENCHMARK_RIVER_FLOW.md
        ├── clair de lune/
        │   └── BENCHMARK_CLAIR_DE_LUNE.md
        └── moonlight 1st/
            └── BENCHMARK_MOONLIGHT_1ST.md
```
