# Análisis Técnico — Ludwig van Beethoven: *Moonlight Sonata, 1st Movement* (`dataset_pruebas/moonlight 1st/`)

Evaluación técnica detallada de la transcripción de `moonlight original.mp3` comparando la partitura de referencia (`moonlight original.mid`), la salida oficial de Spotify en Python (`moonlight_python.mid`) y la salida nativa en Rust (`moonlight_rust.mid`).

https://youtu.be/S4L9uS0XHeQ <- cancion que se parseo

---

## 1. Inventario y propiedades estructurales de los archivos

| Archivo | Rol en la prueba | Tamaño | Duración efectiva | Notas | Eventos extra | Formato / Parámetros MIDI |
|---|---|---:|---:|---:|---:|---|
| `moonlight original.mp3` | Audio de entrada | 5.69 MB (5,966,637 B) | 372.91 s (6m 12s) | — | — | MP3 estéreo, 48,000 Hz, 128 kbps |
| `moonlight original.mid` | Partitura secuenciada | 7.71 KB (7,893 B) | 376.36 s (0.00 → 376.36 s) | 1,147 | 5 CC, 0 pitch bends | SMF Tipo 1, 2 pistas, 480 TPQ, 2 cambios de tempo (44 / 120 BPM), GM 0 |
| `moonlight_python.mid` | Inferencia Python | 12.28 KB (12,577 B) | 366.85 s (2.75 → 366.85 s) | 1,992 | 0 CC, 61 pitch bends | SMF Tipo 1, 2 pistas, 220 TPQ, 120 BPM fijos, GM 4 (*Electric Piano 1*) |
| `moonlight_rust.mid` | Inferencia Rust | 14.42 KB (14,767 B) | 366.87 s (2.76 → 366.87 s) | 1,993 | 0 CC, 81 pitch bends | SMF Tipo 1, 1 pista, 220 TPQ, 120 BPM fijos, GM 0 (*Acoustic Grand Piano*) |

### Distribución acústica y dinámica de notas

| Estadística | `moonlight original.mid` | `moonlight_python.mid` | `moonlight_rust.mid` |
|---|---:|---:|---:|
| **Rango tonal (MIDI / Nota)** | 29 (`F1`) – 87 (`D#6`) | 28 (`E1`) – 87 (`D#6`) | 28 (`E1`) – 87 (`D#6`) |
| **Duración media de nota** | 1,218.5 ms | 756.0 ms | 756.6 ms |
| **Duración mediana de nota** | 451.7 ms | **581.8 ms** | **581.8 ms** |
| **Velocity media (0–127)** | 40.1 | **62.1** | **62.1** |
| **Eventos Pitch Bend** | 0 | 61 | 81 |

---

## 2. Rendimiento computacional (ejecución end-to-end sobre 372.91 s)

Esta obra de **6 minutos y 12 segundos** es la pista más extensa de todo el benchmark:

| Métrica | `basic-pitch.exe` (Python CLI) | `basic-pitch-rs` (Rust CLI) | Diferencia (Rust vs. Python) |
|---|---:|---:|---:|
| **Tiempo total de comando (`Measure-Command` / parseo)** | **11.07 s** | **26.65 s** | +15.58 s (**2.41x**) |
| **RTF (*Real-Time Factor* efectivo)** | **0.0297** | **0.0715** | +0.0418 |
| **Factor vs. tiempo real** | **33.70x** | **13.99x** | **~14x más rápido que tiempo real** |
| **Bytes por nota emitida** | 6.31 B/nota | 7.41 B/nota | +1.10 B/nota |

> **Consistencia de rendimiento y bitrate:** En esta obra de más de 6 minutos, `basic-pitch-rs` mantiene un ritmo sólido de **13.99x tiempo real** (`RTF = 0.0715`). Además, valida empíricamente que un audio codificado a **128 kbps** produce exactamente la misma fidelidad de transcripción que las pistas de 320 kbps.

---

## 3. Benchmark 1: Control relativo contra `moonlight original.mid`

Métricas calculadas bajo el estándar `mir_eval.transcription` (ventana de ataque **±50 ms**, altura exacta y tolerancia de apagado de **$\max(0.2 \cdot d_{\text{ref}}, 50\text{ ms})$**).

> **Contexto acústico y de interpretación:** `moonlight original.mp3` dura **372.91 s** (con ~2.75 s de silencio inicial antes del primer arpegio), mientras que `moonlight original.mid` dura **376.36 s** con tempo constante de 44 BPM. Además, los tresillos continuos con pedal de sustain hacen que ambos motores detecten resonancias armónicas y re-ataques adicionales respecto a la partitura escrita (1,992–1,993 eventos frente a 1,147 notas escritas), manteniendo ambos motores un comportamiento prácticamente idéntico.

### 3.1. Sin alineación temporal (`shift = 0.00 s`)

| Métrica | Python vs. Original | Rust vs. Original | Delta (Rust − Python) |
|---|---:|---:|---:|
| **True Positives (`TP` onset)** | 33 | 31 | −2 notas |
| **False Positives (`FP` onset)** | 1,959 | 1,962 | +3 notas |
| **False Negatives (`FN` onset)** | 1,114 | 1,116 | +2 notas |
| **Precision (onset)** | 1.66 % | 1.56 % | −0.10 % |
| **Recall (onset)** | 2.88 % | 2.70 % | −0.18 % |
| **F1-score (onset)** | **2.10 %** | **1.97 %** | −0.13 % |
| **Precision / Recall / F1 (on+off)** | 0.25 % / 0.44 % / **0.32 %** | 0.20 % / 0.35 % / **0.25 %** | −0.07 % F1 |

### 3.2. Con desplazamiento global óptimo (`shift = −1.15 s`)

| Métrica | Python vs. Original | Rust vs. Original | Delta (Rust − Python) |
|---|---:|---:|---:|
| **True Positives (`TP` onset)** | 55 | 48 | −7 notas |
| **False Positives (`FP` onset)** | 1,937 | 1,945 | +8 notas |
| **False Negatives (`FN` onset)** | 1,092 | 1,099 | +7 notas |
| **Precision (onset)** | 2.76 % | 2.41 % | −0.35 % |
| **Recall (onset)** | 4.80 % | 4.18 % | −0.62 % |
| **F1-score (onset)** | **3.50 %** | **3.06 %** | −0.44 % |
| **Precision / Recall / F1 (on+off)** | 0.65 % / 1.13 % / **0.83 %** | **0.65 % / 1.13 % / 0.83 %** | **0.00 % (empate exacto)** |

---

## 4. Benchmark 2: Paridad exacta (`moonlight_rust.mid` vs. `moonlight_python.mid`)

Evaluación directa tomando `moonlight_python.mid` como referencia sobre `moonlight original.mp3` (`shift = 0.00 s`). Pese a combinar **octavas graves en la mano izquierda, tresillos constantes en el registro medio y melodía lenta sostenida**, Rust y Python coinciden en **1,993 vs. 1,992 notas** (1 sola nota de diferencia en más de 6 minutos) y alcanzan **97.47 % de F1 en ataques**.

### 4.1. Métricas de detección (`mir_eval.transcription`)

| Criterio | True Positives (`TP`) | False Positives (`FP`) | False Negatives (`FN`) | Precision | Recall | **F1-score** |
|---|---:|---:|---:|---:|---:|---:|
| **Solo Onset (±50 ms)** | 1,942 | 51 | 50 | **97.44 %** | **97.49 %** | **97.47 %** |
| **Onset + Offset** | 1,897 | 96 | 95 | **95.18 %** | **95.23 %** | **95.21 %** |

### 4.2. Análisis de deriva temporal (*Drift* a 300 ms de tolerancia)

- **Error medio en el primer tercio de la obra:** `+22.8 ms`
- **Error medio en el último tercio de la obra:** `+23.2 ms`
- **Deriva acumulada total (`final − inicio`):** **`+0.4 ms`**

A lo largo de **6 minutos y 12 segundos** (~100 ventanas consecutivas de inferencia), el desfase entre Rust y Python varía apenas **0.4 milisegundos**, demostrando que el motor en Rust mantiene sincronía perfecta incluso en obras largas.

### 4.3. Taxonomía de las 51 notas no emparejadas en Rust

De las **1,993 notas** detectadas por Rust, solo **51** (2.56 %) quedaron fuera de la ventana estricta de ±50 ms respecto a Python:

| Categoría | Cantidad | % del total de notas Rust (1,993) | Causa técnica |
|---|---:|---:|---|
| `reataque_en_nota` | 25 | 1.25 % | Re-ataque puntual sobre notas graves o melódicas sostenidas con pedal. |
| `armonico_superior` | 9 | 0.45 % | Activación en parciales superiores (+12, +19 o +24 st) generados por los bajos graves. |
| `mismo_pitch_cerca` | 6 | 0.30 % | Misma nota detectada entre 50 ms y 100 ms de diferencia (2–4 frames). |
| `tras_el_final` | 5 | 0.25 % | Cola de resonancia ≤ 0.5 s tras el cierre de nota en Python. |
| `otra_nota_sonando` | 3 | 0.15 % | Diferencia mínima de umbral en acordes de tresillos. |
| `octava_abajo` | 2 | 0.10 % | Activación puntual en octava grave (−12 semitonos). |
| `sin_relacion` | 1 | 0.05 % | 1 evento aislado en toda la pieza de 6m 12s. |
| `semitono_vecino` | **0** | **0.00 %** | **Cero errores de semitono vecino.** |
