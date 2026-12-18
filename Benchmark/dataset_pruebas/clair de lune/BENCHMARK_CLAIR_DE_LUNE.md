# Análisis Técnico — Claude Debussy: *Clair de Lune* (`dataset_pruebas/clair de lune/`)

Evaluación técnica detallada de la transcripción de `clair de lune original.mp3` comparando la partitura de referencia (`clair de lune original.mid`), la salida oficial de Spotify en Python (`clair de lune_python.mid`) y la salida nativa en Rust (`clair de lune_rust.mid`).

https://youtu.be/WNcsUNKlAKw <- cancion que se parseo

---

## 1. Inventario y propiedades estructurales de los archivos

| Archivo | Rol en la prueba | Tamaño | Duración efectiva | Notas | Eventos extra | Formato / Parámetros MIDI |
|---|---|---:|---:|---:|---:|---|
| `clair de lune original.mp3` | Audio de entrada | 10.87 MB (11,401,965 B) | 285.05 s (4m 45s) | — | — | MP3 estéreo, 48,000 Hz, 320 kbps |
| `clair de lune original.mid` | Partitura secuenciada | 12.20 KB (12,492 B) | 306.20 s (0.75 → 306.20 s) | 1,558 | 61 CC, 0 pitch bends | SMF Tipo 1, 6 pistas, 480 TPQ, 27 cambios de tempo (15–270 BPM), GM 0 |
| `clair de lune_python.mid` | Inferencia Python | 13.29 KB (13,612 B) | 284.99 s (0.06 → 284.99 s) | 2,079 | 0 CC, 291 pitch bends | SMF Tipo 1, 2 pistas, 220 TPQ, 120 BPM fijos, GM 4 (*Electric Piano 1*) |
| `clair de lune_rust.mid` | Inferencia Rust | 15.28 KB (15,646 B) | 285.01 s (0.08 → 285.01 s) | 2,086 | 0 CC, 291 pitch bends | SMF Tipo 1, 1 pista, 220 TPQ, 120 BPM fijos, GM 0 (*Acoustic Grand Piano*) |

### Distribución acústica y dinámica de notas

| Estadística | `clair de lune original.mid` | `clair de lune_python.mid` | `clair de lune_rust.mid` (Rust) |
|---|---:|---:|---:|
| **Rango tonal (MIDI / Nota)** | 27 (`D#1`) – 97 (`C#7`) | 27 (`D#1`) – 93 (`A6`) | 27 (`D#1`) – 93 (`A6`) |
| **Duración media de nota** | 844.2 ms | 517.6 ms | 516.1 ms |
| **Duración mediana de nota** | 373.4 ms | **372.7 ms** | **372.7 ms** |
| **Velocity media (0–127)** | 62.2 | **61.6** | **61.6** |
| **Eventos Pitch Bend** | 0 | **291** | **291** |

---

## 2. Rendimiento computacional (ejecución end-to-end sobre 285.05 s)

En esta obra de casi 5 minutos se midió el tiempo completo desde línea de comandos (incluyendo arranque del ejecutable y carga de pesos):

| Métrica | `basic-pitch.exe` (Python CLI) | `basic-pitch-rs` (Rust CLI) | Diferencia (Rust vs. Python) |
|---|---:|---:|---:|
| **Tiempo total de comando (`Measure-Command` / parseo)** | **12.76 s** | **15.83 s** | +3.07 s (**1.24x**, prácticamente a la par) |
| **RTF (*Real-Time Factor* efectivo)** | **0.0448** | **0.0555** | Diferencia de apenas 0.011 |
| **Factor vs. tiempo real** | **22.34x** | **18.01x** | Mejor RTF de Rust en todo el dataset |
| **Bytes por nota emitida** | 6.55 B/nota | 7.50 B/nota | +0.95 B/nota |

> **Amortización en piezas largas:** Al ser la obra más extensa del benchmark (`285.05 s` / 4m 45s), el tiempo fijo de inicialización se diluye y Rust alcanza su mejor rendimiento relativo hasta ahora: **18.01x más rápido que tiempo real** (`RTF = 0.0555`), quedando a solo **3.07 segundos** de `basic-pitch.exe`.

---

## 3. Benchmark 1: Control relativo contra `clair de lune original.mid`

Métricas calculadas bajo el estándar `mir_eval.transcription` (ventana de ataque **±50 ms**, altura exacta y tolerancia de apagado de **$\max(0.2 \cdot d_{\text{ref}}, 50\text{ ms})$**).

> **Contexto de duración entre partitura e interpretación:** El archivo `clair de lune original.mid` termina alrededor del **minuto 5:06 (`306.20 s`)** (incluyendo una redonda final sostenida de ~10 segundos y 27 cambios de tempo expresivos en la secuencia), mientras que la grabación humana `clair de lune original.mp3` dura **4:45 (`285.05 s`)** (~21.15 s menos). Esa diferencia de tempo y cierre desplaza las notas fuera de la ventana estricta de ±50 ms en ambos motores; aun así, con alineación global Rust supera a Python en precisión y F1 frente a la partitura.

### 3.1. Sin alineación temporal (`shift = 0.00 s`)

| Métrica | Python vs. Original | Rust vs. Original | Delta (Rust − Python) |
|---|---:|---:|---:|
| **True Positives (`TP` onset)** | 96 | 79 | −17 notas |
| **False Positives (`FP` onset)** | 1,983 | 2,007 | +24 notas |
| **False Negatives (`FN` onset)** | 1,462 | 1,479 | +17 notas |
| **Precision (onset)** | 4.62 % | 3.79 % | −0.83 % |
| **Recall (onset)** | 6.16 % | 5.07 % | −1.09 % |
| **F1-score (onset)** | **5.28 %** | **4.34 %** | −0.94 % |
| **Precision / Recall / F1 (on+off)** | 0.82 % / 1.09 % / **0.93 %** | 0.58 % / 0.77 % / **0.66 %** | −0.27 % F1 |

### 3.2. Con desplazamiento global óptimo (`shift = −3.11 s`)

| Métrica | Python vs. Original | Rust vs. Original | Delta (Rust − Python) |
|---|---:|---:|---:|
| **True Positives (`TP` onset)** | 122 | **145** | **+23 notas más en Rust** |
| **False Positives (`FP` onset)** | 1,957 | **1,941** | **−16 notas menos en Rust** |
| **False Negatives (`FN` onset)** | 1,436 | **1,413** | −23 notas |
| **Precision (onset)** | 5.87 % | **6.95 %** | **+1.08 %** |
| **Recall (onset)** | 7.83 % | **9.31 %** | **+1.48 %** |
| **F1-score (onset)** | **6.71 %** | **7.96 %** | **+1.25 %** |
| **Precision / Recall / F1 (on+off)** | 1.20 % / 1.60 % / **1.37 %** | **1.25 % / 1.67 % / 1.43 %** | **+0.06 % F1** |

---

## 4. Benchmark 2: Paridad exacta (`clair de lune_rust.mid` vs. Python)

Evaluación directa tomando `clair de lune_python.mid` como referencia sobre `clair de lune original.mp3` (`shift = 0.00 s`). Pese a ser la pieza más exigente en **pedal de sustain, dinámica *pianissimo* y arpegios impresionistas**, registra la **paridad más alta de todo el dataset**: **98.39 % F1 onset** y **96.81 % F1 on+off**.

### 4.1. Métricas de detección (`mir_eval.transcription`)

| Criterio | True Positives (`TP`) | False Positives (`FP`) | False Negatives (`FN`) | Precision | Recall | **F1-score** |
|---|---:|---:|---:|---:|---:|---:|
| **Solo Onset (±50 ms)** | 2,049 | 37 | 30 | **98.23 %** | **98.56 %** | **98.39 %** |
| **Onset + Offset** | 2,016 | 70 | 63 | **96.64 %** | **96.97 %** | **96.81 %** |

### 4.2. Análisis de deriva temporal (*Drift* a 300 ms de tolerancia)

- **Error medio en el primer tercio de la obra:** `+23.2 ms`
- **Error medio en el último tercio de la obra:** `+22.5 ms`
- **Deriva acumulada total (`final − inicio`):** **`−0.7 ms`**

A lo largo de casi 5 minutos de música con *rubato* lento y acordes sostenidos, el desfase entre Rust y Python varía menos de **1 milisegundo** (`−0.7 ms`), manteniendo un offset constante de ~2 frames (`+22.5` a `+23.2 ms`).

### 4.3. Taxonomía de las 37 notas no emparejadas en Rust

De las **2,086 notas** emitidas por Rust, solo **37** (1.77 %) quedaron fuera de la ventana estricta de ±50 ms respecto a Python:

| Categoría | Cantidad | % del total de notas Rust (2,086) | Causa técnica |
|---|---:|---:|---|
| `reataque_en_nota` | 16 | 0.77 % | Subdivisión puntual en notas largas mantenidas con pedal de sustain. |
| `tras_el_final` | 8 | 0.38 % | Cola de resonancia con pedal ≤ 0.5 s después del cierre en Python. |
| `mismo_pitch_cerca` | 7 | 0.34 % | Misma nota detectada entre 50 ms y 100 ms de diferencia (2–4 frames). |
| `armonico_superior` | 4 | 0.19 % | Activación puntual en armónicos superiores resonantes (+12, +19 o +24 st). |
| `octava_abajo` | 1 | 0.05 % | 1 evento grave a −12 semitonos. |
| `otra_nota_sonando` | 1 | 0.05 % | Variación mínima en acorde arpegiado. |
| `semitono_vecino` / `sin_relacion` | **0** | **0.00 %** | **Cero errores de semitono y cero notas inventadas fuera de contexto.** |
