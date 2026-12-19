# Guía rápida: cómo usar los pesos de basic-pitch-rs

Este paquete trae los **pesos originales de Basic Pitch (ICASSP 2022)** convertidos a formato `safetensors` para usarlos en **basic-pitch-rs** (sin Python, sin reentrenar y sin modificar un solo parámetro).

---

## 1. ¿Qué viene en este archivo `.zip`?

| Archivo | Para qué sirve |
|---|---|
| `model.safetensors` | El "cerebro" de la red neuronal (convierte audio en notas). |
| `cqt_kernels.safetensors` | Los filtros matemáticos (CQT) que escuchan las frecuencias del audio. |
| `model_config.json` | La receta/configuración para que Rust lea bien los pesos. |
| `SHA256SUMS` | Huellas digitales para comprobar que ningún archivo llegó dañado. |
| `source_metadata.json` | Info de dónde salieron estos pesos (`spotify/basic-pitch v0.4.0`). |
| `INSTRUCCIONES.md` | Esta guía. |

---

## 2. ¿Dónde los pongo? (Paso 1)

Descomprime este `.zip` y copia los archivos **dentro de esta carpeta** en tu repositorio `basic-pitch-rs`:

```text
basic-pitch-rs/
└── models/
    └── basic-pitch/
        └── icassp-2022/
            ├── cqt_kernels.safetensors
            ├── model.safetensors
            ├── model_config.json
            ├── SHA256SUMS
            └── source_metadata.json
```

> Si alguna carpeta no existe todavía, créala con exactamente ese nombre.

---

## 3. ¿Cómo los uso para convertir audio a MIDI? (Paso 2)

Abre una terminal dentro de la carpeta `basic-pitch-rs` y ejecuta:

```bash
cargo run --release -- transcribe tu_cancion.mp3 -o tu_cancion.mid
```

¡Y listo! El programa cargará los pesos automáticamente y te creará un archivo `tu_cancion.mid` con piano acústico (programa GM 0).

Si quieres usarlo desde código Rust como biblioteca:

```rust
use basic_pitch_transcription::Transcriber;
use std::path::Path;

fn main() -> Result<(), Box<dyn std::error::Error>> {
    let transcriptor = Transcriber::load(Path::new("models/basic-pitch/icassp-2022"))?;
    let resultado = transcriptor.transcribe("tu_cancion.mp3")?;
    std::fs::write("tu_cancion.mid", &resultado.midi_data)?;
    Ok(())
}
```

---

## 4. (Opcional) Comprobar que no llegaron dañados

Si quieres verificar las huellas SHA-256:

- **Windows (PowerShell):**
  ```powershell
  Get-FileHash cqt_kernels.safetensors, model.safetensors, model_config.json, source_metadata.json -Algorithm SHA256
  ```
- **Linux / macOS:**
  ```bash
  sha256sum -c SHA256SUMS
  ```

Hashes esperados (para los 4 archivos de datos):

```text
db8b7b33715cb76ae8561371d09287bfe0e5fe4a35b70bb0b504f48c34e9a437  cqt_kernels.safetensors
23cc40247f4088500d978eab8fdbf7f895205eeb25d8f7c820a32d17446016a7  model.safetensors
0dfa49ad48bc94f786aa479aad1714842be5e48e52840c8b9ad0dc99ba083efb  model_config.json
5702946162589e56e2cb9c761f518e75c8f2bd8e3781d9bf5ab443469016fe60  source_metadata.json
```

---

## 5. Créditos

- **Modelo original:** Spotify Basic Pitch (`icassp-2022`, `v0.4.0`) — https://github.com/spotify/basic-pitch
- **Implementación en Rust:** https://github.com/alejandrem/basic-pitch-rs
- **Benchmarks y comparativas:** https://github.com/alejandrem/basic-pitch-rs-benchmark
