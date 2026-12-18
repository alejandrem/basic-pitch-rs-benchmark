# Análisis Técnico — Vivaldi: *Winter* (`dataset_pruebas/`)

Evaluación técnica detallada de la transcripción de `winter_original.mp3` comparando la partitura de referencia (`winter_original.mid`), la implementación oficial de Spotify en Python (`winter_python.mid`) y la implementación nativa en Rust (`winter_rust.mid`).

https://youtu.be/6El8B8hJ4Sg <- cancion que se parseo

---

## 1. Inventario y propiedades estructurales de los archivos

| Archivo | Rol en la prueba | Tamaño | Duración efectiva | Notas | Eventos extra | Formato / Parámetros MIDI |
|---|---|---:|---:|---:|---:|---|
| `winter_original.mp3` | Audio de entrada | 8.13 MB (8,523,369 B) | 213.08 s (3m 33s) | — | — | MP3 estéreo, 44,100 Hz, 320 kbps |
| `winter_original.mid` | Partitura secuenciada | 19.80 KB (20,275 B) | 222.25 s (0.00 → 222.25 s) | 3,092 | 112 CC, 0 pitch bends | SMF Tipo 1, 2 pistas, 480 TPQ, 10 cambios de tempo (20–154 BPM), GM 0 |
| `winter_python.mid` | Inferencia Python | 14.83 KB (15,182 B) | 212.68 s (1.11 → 212.68 s) | 2,456 | 0 CC, 102 pitch bends | SMF Tipo 1, 2 pistas, 220 TPQ, 120 BPM fijos, GM 4 (*Electric Piano 1*) |
| `winter_rust.mid` | Inferencia Rust | 17.71 KB (18,136 B) | 212.70 s (1.15 → 212.70 s) | 2,429 | 0 CC, 192 pitch bends | SMF Tipo 1, 1 pista, 220 TPQ, 120 BPM fijos, GM 0 (*Acoustic Grand Piano*) |

### Distribución acústica y dinámica de notas

| Estadística | `winter_original.mid` | `winter_python.mid` | `winter_rust.mid` |
|---|---:|---:|---:|
| **Rango tonal (MIDI / Nota)** | 29 (`F1`) – 91 (`G6`) | 29 (`F1`) – 91 (`G6`) | 29 (`F1`) – 91 (`G6`) |
| **Duración media de nota** | 154.3 ms | 288.2 ms | 289.1 ms |
| **Duración mediana de nota** | 103.9 ms | 220.5 ms | 220.5 ms |
| **Velocity media (0–127)** | 69.4 | 63.1 | 63.3 |

---

## 2. Rendimiento computacional (inferencia sobre 213.08 s)

| Métrica | `basic-pitch` (Python) | `basic-pitch-rs` (Rust) | Diferencia (Rust vs. Python) |
|---|---:|---:|---:|
| **Tiempo total de ejecución** | **6.43 s** | 13.00 s | +6.57 s (Python 2.02x más rápido) |
| **RTF (*Real-Time Factor*)** | **0.0302** | 0.0610 | +0.0308 |
| **Factor vs. tiempo real** | **33.14x** | 16.39x | −16.75x |
| **Bytes por nota emitida** | 6.18 B/nota | 7.47 B/nota | +1.29 B/nota (mayor densidad de pitch bends) |

---

## 3. Benchmark 1: Control relativo contra `winter_original.mid`

Métricas calculadas bajo el estándar `mir_eval.transcription` (ventana de ataque **±50 ms**, altura exacta y tolerancia de apagado de **$\max(0.2 \cdot d_{\text{ref}}, 50\text{ ms})$**).

> **Nota metodológica:** `winter_original.mp3` es una grabación humana real (`213.08 s`, con ~1.1 s de silencio inicial y *rubato* expresivo), mientras que `winter_original.mid` (`222.25 s`) es la partitura secuenciada con valores de tempo exactos. La divergencia de duración (~9.17 s acumulados) desplaza la mayoría de las notas fuera de la ventana estricta de ±50 ms en ambos motores; este bloque sirve para verificar que Rust y Python se comportan de forma equivalente frente a audio humano real.

### 3.1. Sin alineación temporal (`shift = 0.00 s`)

| Métrica | Python vs. Original | Rust vs. Original | Delta (Rust − Python) |
|---|---:|---:|---:|
| **True Positives (`TP` onset)** | 244 | 215 | −29 notas |
| **False Positives (`FP` onset)** | 2,212 | 2,214 | +2 notas |
| **False Negatives (`FN` onset)** | 2,848 | 2,877 | +29 notas |
| **Precision (onset)** | 9.93 % | 8.85 % | −1.08 % |
| **Recall (onset)** | 7.89 % | 6.95 % | −0.94 % |
| **F1-score (onset)** | **8.80 %** | **7.79 %** | **−1.01 %** |
| **Precision / Recall / F1 (on+off)** | 2.28 % / 1.81 % / **2.02 %** | 1.56 % / 1.23 % / **1.38 %** | −0.64 % F1 |
| **Deriva (1.er → 3.er tercio, tol. 300 ms)** | −14.2 ms → +6.1 ms (+20.2 ms) | −8.1 ms → +4.1 ms (+12.3 ms) | −7.9 ms menos deriva en Rust |

### 3.2. Con desplazamiento global óptimo (`shift = −4.72 s`)

| Métrica | Python vs. Original | Rust vs. Original | Delta (Rust − Python) |
|---|---:|---:|---:|
| **True Positives (`TP` onset)** | 490 | **490** | 0 notas (empate exacto) |
| **False Positives (`FP` onset)** | 1,966 | **1,939** | **−27 notas menos en Rust** |
| **False Negatives (`FN` onset)** | 2,602 | 2,602 | 0 notas |
| **Precision (onset)** | 19.95 % | **20.17 %** | **+0.22 %** |
| **Recall (onset)** | 15.85 % | 15.85 % | 0.00 % |
| **F1-score (onset)** | **17.66 %** | **17.75 %** | **+0.09 %** |
| **Precision / Recall / F1 (on+off)** | 4.19 % / 3.33 % / **3.71 %** | 3.33 % / 2.62 % / **2.93 %** | −0.78 % F1 |

---

## 4. Benchmark 2: Paridad exacta (`winter_rust.mid` vs. `winter_python.mid`)

Evaluación directa tomando `winter_python.mid` como referencia del comportamiento esperado del modelo de Spotify sobre `winter_original.mp3` (`shift = 0.00 s`).

### 4.1. Métricas de detección (`mir_eval.transcription`)

| Criterio | True Positives (`TP`) | False Positives (`FP`) | False Negatives (`FN`) | Precision | Recall | **F1-score** |
|---|---:|---:|---:|---:|---:|---:|
| **Solo Onset (±50 ms)** | 2,319 | 110 | 137 | **95.47 %** | **94.42 %** | **94.94 %** |
| **Onset + Offset** | 2,193 | 236 | 263 | **90.28 %** | **89.29 %** | **89.79 %** |

### 4.2. Análisis de deriva temporal (*Drift* a 300 ms de tolerancia)

- **Error medio en el primer tercio de la obra:** `+25.4 ms`
- **Error medio en el último tercio de la obra:** `+25.4 ms`
- **Deriva acumulada total (`final − inicio`):** **`0.0 ms`**

El desplazamiento fijo de `+25.4 ms` equivale exactamente a ~2.2 frames de la CQT ($\text{hop}=256$ a $22,050\text{ Hz} \approx 11.61\text{ ms/frame}$) y se mantiene invariante a lo largo de las ~50 ventanas de inferencia, confirmando la ausencia de errores de redondeo o pérdida de muestras en el solapamiento temporal de `basic-pitch-rs`.

### 4.3. Taxonomía de las 110 notas no emparejadas en Rust

| Categoría | Cantidad | % del total de notas Rust (2,429) | Causa técnica |
|---|---:|---:|---|
| `reataque_en_nota` | 51 | 2.10 % | Segmentación de una nota sostenida larga en dos eventos consecutivos. |
| `mismo_pitch_cerca` | 33 | 1.36 % | Misma nota real detectada fuera de ±50 ms pero dentro de ±100 ms (2–4 frames de diferencia). |
| `armonico_superior` | 11 | 0.45 % | Activación puntual en parciales resonantes (+12, +19 o +24 semitonos). |
| `tras_el_final` | 9 | 0.37 % | Cola de resonancia/pedal detectada ≤ 0.5 s después del apagado en Python. |
| `otra_nota_sonando` | 4 | 0.16 % | Variación mínima de umbral en acordes polifónicos densos. |
| `octava_abajo` / `semitono_vecino` | 2 | 0.08 % | 1 evento a −12 semitonos y 1 evento a ±1 semitono. |
| `sin_relacion` | **0** | **0.00 %** | **Ninguna nota espuria sin respaldo espectral.** |
