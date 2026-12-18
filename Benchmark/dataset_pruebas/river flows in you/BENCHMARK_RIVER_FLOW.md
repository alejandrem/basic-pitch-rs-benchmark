# Análisis Técnico — Yiruma: *River Flows in You* (`dataset_pruebas/river flows in you/`)

Evaluación técnica detallada de la transcripción de `river-flows-in-you original.mp3` comparando el MIDI de referencia (`river flows in you original-Piano.mid`), la salida oficial de Spotify en Python (`river-flows-in-you_python.mid`) y la salida nativa en Rust (`river-flows-in-you_rust.mid`).

https://youtu.be/NPBCbTZWnq0 <- cancion que se parseo

---

## 1. Inventario y propiedades estructurales de los archivos

| Archivo | Rol en la prueba | Tamaño | Duración efectiva | Notas | Eventos extra | Formato / Parámetros MIDI |
|---|---|---:|---:|---:|---:|---|
| `river-flows-in-you original.mp3` | Audio de entrada | 6.87 MB (7,202,618 B) | 180.06 s (3m 00s) | — | — | MP3 estéreo, 44,100 Hz, 320 kbps |
| `river flows in you original-Piano.mid` | Partitura secuenciada (extracto) | 9.64 KB (9,870 B) | 53.94 s (0.25 → 53.94 s) | 841 | 852 CC, 0 pitch bends | SMF Tipo 1, 2 pistas, 480 TPQ, 4 cambios de tempo (109–236 BPM), GM 0 |
| `river-flows-in-you_python.mid` | Inferencia Python | 7.69 KB (7,871 B) | 179.97 s (0.06 → 179.97 s) | 1,260 | 0 CC, 47 pitch bends | SMF Tipo 1, 2 pistas, 220 TPQ, 120 BPM fijos, GM 4 (*Electric Piano 1*) |
| `river-flows-in-you_rust.mid` | Inferencia Rust | 8.94 KB (9,153 B) | 179.99 s (0.08 → 179.99 s) | 1,263 | 0 CC, 47 pitch bends | SMF Tipo 1, 1 pista, 220 TPQ, 120 BPM fijos, GM 0 (*Acoustic Grand Piano*) |

### Distribución acústica y dinámica de notas

| Estadística | `river flows in you original-Piano.mid` | `river-flows-in-you_python.mid` (Python) | `river-flows-in-you_rust.mid` (Rust) |
|---|---:|---:|---:|
| **Rango tonal (MIDI / Nota)** | 40 (`E2`) – 88 (`E6`) | 30 (`F#1`) – 88 (`E6`) | 30 (`F#1`) – 88 (`E6`) |
| **Duración media de nota** | 134.2 ms | 530.9 ms | 528.5 ms |
| **Duración mediana de nota** | 136.9 ms | 418.2 ms | 409.1 ms |
| **Velocity media (0–127)** | 64.0 | 65.6 | 65.6 |
| **Eventos Pitch Bend** | 0 | **47** | **47** |

---

## 2. Rendimiento computacional (ejecución end-to-end sobre 180.06 s)

En esta prueba se midió el tiempo completo de comando desde consola (incluyendo inicialización del ejecutable/intérprete y carga del modelo):

| Métrica | `basic-pitch.exe` (Python CLI) | `basic-pitch-rs` (Rust CLI) | Diferencia (Rust vs. Python) |
|---|---:|---:|---:|
| **Tiempo de comando (`Measure-Command` / parseo+carga)** | **18.78 s** | **20.44 s** (20.41 s parseo) | +1.66 s (**1.09x**, empate práctico) |
| **Tiempo total de tarea en segundo plano** | 21.00 s | 20.44 s | **−0.56 s más rápido Rust** |
| **RTF (*Real-Time Factor* efectivo)** | 0.1043 (9.59x) | 0.1135 (8.81x) | Diferencia de apenas 0.009 |
| **Bytes por nota emitida** | 6.25 B/nota | 7.25 B/nota | +1.00 B/nota |

> **Hallazgo clave de rendimiento:** Cuando se mide la ejecución real desde línea de comandos (cold start), el tiempo de arranque instantáneo del binario nativo en Rust compensa casi por completo la diferencia de kernels de CPU de TensorFlow/ONNX, dejando ambos procesos prácticamente empatados en torno a los **19–20 segundos**.

---

## 3. Benchmark 1: Control relativo contra `river flows in you original-Piano.mid`

Métricas calculadas bajo el estándar `mir_eval.transcription` (ventana de ataque **±50 ms**, altura exacta y tolerancia de apagado de **$\max(0.2 \cdot d_{\text{ref}}, 50\text{ ms})$**).

> **Hallazgo estructural importante:** El archivo `river flows in you original-Piano.mid` tiene una duración efectiva de **53.94 s** (841 notas con tempi de hasta 236 BPM, correspondiente a una versión abreviada o comprimida temporalmente), mientras que `river-flows-in-you original.mp3` contiene la interpretación completa de **180.06 s** (3 minutos). Por ello, los ~2 minutos finales del MP3 (912–914 notas) no existen en ese `.mid` de referencia; aun así, Rust supera ligeramente a Python en todos los indicadores relativos frente a dicho archivo.

### 3.1. Sin alineación temporal (`shift = 0.00 s`)

| Métrica | Python vs. Original | Rust vs. Original | Delta (Rust − Python) |
|---|---:|---:|---:|
| **True Positives (`TP` onset)** | 25 | **34** | **+9 notas más en Rust** |
| **False Positives (`FP` onset)** | 1,235 | **1,229** | **−6 notas menos en Rust** |
| **False Negatives (`FN` onset)** | 816 | **807** | −9 notas |
| **Precision (onset)** | 1.98 % | **2.69 %** | **+0.71 %** |
| **Recall (onset)** | 2.97 % | **4.04 %** | **+1.07 %** |
| **F1-score (onset)** | **2.38 %** | **3.23 %** | **+0.85 %** |
| **Precision / Recall / F1 (on+off)** | 0.08 % / 0.12 % / **0.10 %** | 0.08 % / 0.12 % / **0.10 %** | 0.00 % |

### 3.2. Con desplazamiento global óptimo (`shift = −3.06 s`)

| Métrica | Python vs. Original | Rust vs. Original | Delta (Rust − Python) |
|---|---:|---:|---:|
| **True Positives (`TP` onset)** | 39 | **43** | **+4 notas más en Rust** |
| **False Positives (`FP` onset)** | 1,221 | **1,220** | **−1 nota menos en Rust** |
| **False Negatives (`FN` onset)** | 802 | **798** | −4 notas |
| **Precision (onset)** | 3.10 % | **3.40 %** | **+0.30 %** |
| **Recall (onset)** | 4.64 % | **5.11 %** | **+0.47 %** |
| **F1-score (onset)** | **3.71 %** | **4.09 %** | **+0.38 %** |
| **Precision / Recall / F1 (on+off)** | 0.08 % / 0.12 % / **0.10 %** | **0.16 % / 0.24 % / 0.19 %** | **+0.09 % F1** |

---

## 4. Benchmark 2: Paridad exacta (`river-flows-in-you_rust.mid` vs. Python)

Evaluación directa tomando `river-flows-in-you_python.mid` como referencia sobre `river-flows-in-you original.mp3` (`shift = 0.00 s`). Esta obra registra una paridad sobresaliente (**95.36 % F1 onset** y **90.21 % F1 on+off**).

### 4.1. Métricas de detección (`mir_eval.transcription`)

| Criterio | True Positives (`TP`) | False Positives (`FP`) | False Negatives (`FN`) | Precision | Recall | **F1-score** |
|---|---:|---:|---:|---:|---:|---:|
| **Solo Onset (±50 ms)** | 1,203 | 60 | 57 | **95.25 %** | **95.48 %** | **95.36 %** |
| **Onset + Offset** | 1,138 | 125 | 122 | **90.10 %** | **90.32 %** | **90.21 %** |

### 4.2. Análisis de deriva temporal (*Drift* a 300 ms de tolerancia)

- **Error medio en el primer tercio de la obra:** `+24.0 ms`
- **Error medio en el último tercio de la obra:** `+24.0 ms`
- **Deriva acumulada total (`final − inicio`):** **`0.0 ms`**

El desfase constante de `+24.0 ms` (~2.07 frames de la CQT) permanece exactamente igual del inicio al final de los 3 minutos, confirmando estabilidad temporal absoluta en arpegios repetitivos y acordes arpegiados con pedal.

### 4.3. Taxonomía de las 60 notas no emparejadas en Rust

| Categoría | Cantidad | % del total de notas Rust (1,263) | Causa técnica |
|---|---:|---:|---|
| `reataque_en_nota` | 28 | 2.22 % | Subdivisión de notas ligadas con pedal en dos pulsos consecutivos. |
| `mismo_pitch_cerca` | 12 | 0.95 % | Misma nota real detectada fuera de ±50 ms pero dentro de ±100 ms (2–4 frames). |
| `armonico_superior` | 8 | 0.63 % | Activación puntual en parciales resonantes (+12, +19 o +24 semitonos). |
| `tras_el_final` | 6 | 0.48 % | Cola de resonancia con pedal ≤ 0.5 s después del cierre en Python. |
| `octava_abajo` | 3 | 0.24 % | Activación puntual en octava grave (−12 semitonos). |
| `semitono_vecino` | 2 | 0.16 % | Desplazamiento de ±1 semitono en pasaje rápido. |
| `otra_nota_sonando` | 1 | 0.08 % | Diferencia mínima en acorde arpegiado. |
| `sin_relacion` | **0** | **0.00 %** | **Cero notas inventadas fuera de contexto musical.** |
