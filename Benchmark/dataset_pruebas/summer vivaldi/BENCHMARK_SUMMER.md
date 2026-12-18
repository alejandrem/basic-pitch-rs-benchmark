# Análisis Técnico — Vivaldi: *Summer* (`dataset_pruebas/summer vivaldi/`)

Evaluación técnica detallada de la transcripción de `summer_oringinal.mp3` comparando la partitura de referencia (`summer_original.mid`), la implementación oficial de Spotify en Python (`summer_python.mid`) y la implementación nativa en Rust (`summer_rust.mid`).

https://youtu.be/H_3JiTfmuzg <- cancion que se parseo

---

## 1. Inventario y propiedades estructurales de los archivos

| Archivo | Rol en la prueba | Tamaño | Duración efectiva | Notas | Eventos extra | Formato / Parámetros MIDI |
|---|---|---:|---:|---:|---:|---|
| `summer_oringinal.mp3` | Audio de entrada | 6.60 MB (6,922,586 B) | 173.06 s (2m 53s) | — | — | MP3 estéreo, 44,100 Hz, 320 kbps |
| `summer_original.mid` | Partitura secuenciada | 16.50 KB (16,900 B) | 179.41 s (0.00 → 179.41 s) | 2,635 | 189 CC, 0 pitch bends | SMF Tipo 1, 2 pistas, 480 TPQ, 5 cambios de tempo (20–150 BPM), GM 0 |
| `summer_python.mid` | Inferencia Python | 10.17 KB (10,413 B) | 172.98 s (0.10 → 172.98 s) | 1,635 | 0 CC, 159 pitch bends | SMF Tipo 1, 2 pistas, 220 TPQ, 120 BPM fijos, GM 4 (*Electric Piano 1*) |
| `summer_rust.mid` | Inferencia Rust | 12.16 KB (12,456 B) | 173.02 s (0.14 → 173.02 s) | 1,634 | 0 CC, 133 pitch bends | SMF Tipo 1, 1 pista, 220 TPQ, 120 BPM fijos, GM 0 (*Acoustic Grand Piano*) |

### Distribución acústica y dinámica de notas

| Estadística | `summer_original.mid` | `summer_python.mid` | `summer_rust.mid` |
|---|---:|---:|---:|
| **Rango tonal (MIDI / Nota)** | 31 (`G1`) – 93 (`A6`) | 31 (`G1`) – 96 (`C7`) | 31 (`G1`) – 96 (`C7`) |
| **Duración media de nota** | 122.2 ms | 300.6 ms | 301.0 ms |
| **Duración mediana de nota** | 100.9 ms | 231.8 ms | 231.8 ms |
| **Velocity media (0–127)** | 87.4 | 62.7 | 62.7 |

---

## 2. Rendimiento computacional (inferencia sobre 173.06 s)

| Métrica | `basic-pitch` (Python) | `basic-pitch-rs` (Rust) | Diferencia (Rust vs. Python) |
|---|---:|---:|---:|
| **Tiempo total de ejecución** | **5.74 s** | 10.51 s | +4.77 s (Python 1.83x más rápido) |
| **RTF (*Real-Time Factor*)** | **0.0332** | 0.0607 | +0.0275 |
| **Factor vs. tiempo real** | **30.15x** | 16.46x | −13.69x |
| **Bytes por nota emitida** | 6.37 B/nota | 7.62 B/nota | +1.25 B/nota |

> **Consistencia de escalado:** En *Winter* (213.08 s) Rust registró un **RTF de 0.0610** (13.00 s) y en *Summer* (173.06 s) registró un **RTF de 0.0607** (10.51 s), demostrando complejidad estrictamente lineal $O(N)$ respecto a la duración del audio.

---

## 3. Benchmark 1: Control relativo contra `summer_original.mid`

Métricas calculadas bajo el estándar `mir_eval.transcription` (ventana de ataque **±50 ms**, altura exacta y tolerancia de apagado de **$\max(0.2 \cdot d_{\text{ref}}, 50\text{ ms})$**).

> **Nota metodológica:** Al igual que en *Winter*, `summer_oringinal.mp3` (`173.06 s`) contiene una interpretación pianística real con variaciones expresivas de tempo y pasajes rápidos, mientras que `summer_original.mid` (`179.41 s`) es la partitura secuenciada con valores mecánicos (~6.35 s de diferencia total). Por ello, la comparación directa contra el MIDI de partitura actúa como control relativo entre ambos motores.

### 3.1. Sin alineación temporal (`shift = 0.00 s`)

| Métrica | Python vs. Original | Rust vs. Original | Delta (Rust − Python) |
|---|---:|---:|---:|
| **True Positives (`TP` onset)** | 128 | **131** | **+3 notas más en Rust** |
| **False Positives (`FP` onset)** | 1,507 | **1,503** | **−4 notas menos en Rust** |
| **False Negatives (`FN` onset)** | 2,507 | **2,504** | −3 notas |
| **Precision (onset)** | 7.83 % | **8.02 %** | **+0.19 %** |
| **Recall (onset)** | 4.86 % | **4.97 %** | **+0.11 %** |
| **F1-score (onset)** | **6.00 %** | **6.14 %** | **+0.14 %** |
| **Precision / Recall / F1 (on+off)** | 0.92 % / 0.57 % / **0.70 %** | 1.22 % / 0.76 % / **0.94 %** | **+0.24 % F1** |

### 3.2. Con desplazamiento global óptimo (`shift = −3.90 s`)

| Métrica | Python vs. Original | Rust vs. Original | Delta (Rust − Python) |
|---|---:|---:|---:|
| **True Positives (`TP` onset)** | 179 | 157 | −22 notas |
| **False Positives (`FP` onset)** | 1,456 | 1,477 | +21 notas |
| **False Negatives (`FN` onset)** | 2,456 | 2,478 | +22 notas |
| **Precision (onset)** | 10.95 % | 9.61 % | −1.34 % |
| **Recall (onset)** | 6.79 % | 5.96 % | −0.83 % |
| **F1-score (onset)** | **8.38 %** | **7.36 %** | −1.02 % |
| **Precision / Recall / F1 (on+off)** | 1.47 % / 0.91 % / **1.12 %** | 0.80 % / 0.49 % / **0.61 %** | −0.51 % F1 |

---

## 4. Benchmark 2: Paridad exacta (`summer_rust.mid` vs. `summer_python.mid`)

Evaluación directa tomando `summer_python.mid` como referencia sobre `summer_oringinal.mp3` (`shift = 0.00 s`). Destaca la coincidencia casi exacta en volumen total de notas: **1,634 notas en Rust frente a 1,635 en Python** (diferencia de 0.06 %).

### 4.1. Métricas de detección (`mir_eval.transcription`)

| Criterio | True Positives (`TP`) | False Positives (`FP`) | False Negatives (`FN`) | Precision | Recall | **F1-score** |
|---|---:|---:|---:|---:|---:|---:|
| **Solo Onset (±50 ms)** | 1,504 | 130 | 131 | **92.04 %** | **91.99 %** | **92.02 %** |
| **Onset + Offset** | 1,414 | 220 | 221 | **86.54 %** | **86.48 %** | **86.51 %** |

### 4.2. Análisis de deriva temporal (*Drift* a 300 ms de tolerancia)

- **Error medio en el primer tercio de la obra:** `+22.8 ms`
- **Error medio en el último tercio de la obra:** `+24.2 ms`
- **Deriva acumulada total (`final − inicio`):** **`+1.4 ms`**

Al igual que en *Winter* (`+25.4 ms`), Rust presenta un offset fijo de ~2 frames (`+22.8 ms` a `+24.2 ms`) sin deriva temporal significativa a lo largo de los 173 segundos de ejecución.

### 4.3. Taxonomía de las 130 notas no emparejadas en Rust

| Categoría | Cantidad | % del total de notas Rust (1,634) | Causa técnica |
|---|---:|---:|---|
| `reataque_en_nota` | 47 | 2.88 % | División de notas rápidas o trinos en dos ataques consecutivos. |
| `mismo_pitch_cerca` | 44 | 2.69 % | Misma nota detectada entre 50 ms y 100 ms de diferencia (2–4 frames). |
| `armonico_superior` | 16 | 0.98 % | Activación en parciales superiores (+12, +19 o +24 semitonos). |
| `tras_el_final` | 9 | 0.55 % | Resonancia residual ≤ 0.5 s tras el cierre de nota en Python. |
| `otra_nota_sonando` | 8 | 0.49 % | Variaciones de umbral en pasajes polifónicos rápidos. |
| `semitono_vecino` | 5 | 0.31 % | Desplazamiento puntual de ±1 bin de semitono. |
| `octava_abajo` | 1 | 0.06 % | 1 evento a −12 semitonos. |
| `sin_relacion` | **0** | **0.00 %** | **Cero notas inventadas fuera de contexto musical.** |
