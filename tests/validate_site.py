#!/usr/bin/env python3
"""Validación automática para el portal estático basic-pitch-rs-benchmark.

Sin dependencias externas (solo biblioteca estándar de Python 3).
En CI también ejecuta `node --check` sobre cada bloque <script> si Node está disponible.
"""

from __future__ import annotations

import hashlib
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parent.parent
INDEX = ROOT / "index.html"
WEIGHTS_ZIP = ROOT / "downloads" / "basic-pitch-rs-pesos-icassp-2022.zip"

EXPECTED_ZIP_FILES = {
    "cqt_kernels.safetensors",
    "model.safetensors",
    "model_config.json",
    "SHA256SUMS",
    "source_metadata.json",
    "INSTRUCCIONES.md",
}

EXPECTED_CHART_TYPES = ("f1", "notes", "speed", "drift")


def fail(msg: str, errors: list[str]) -> None:
    print(f"[FAIL] {msg}")
    errors.append(msg)


def ok(msg: str) -> None:
    print(f"[ OK ] {msg}")


def check_html_structure(html: str, errors: list[str]) -> None:
    for token in ("<!DOCTYPE html>", "<html", "</html>", "<title>", "rel=\"icon\""):
        if token.lower() not in html.lower():
            fail(f"Falta etiqueta esencial en index.html: {token}", errors)
    if re.search(r"\bcargar\s+\.mid\b", html, re.I) or 'type="file"' in html.lower():
        fail("Se encontró el botón/input eliminado 'Cargar .mid' en index.html.", errors)
    else:
        ok("Sin botón residual 'Cargar .mid' ni selector de archivo.")

    for chart_type in EXPECTED_CHART_TYPES:
        if f'data-chart="{chart_type}"' not in html:
            fail(f"Falta pestaña HTML data-chart=\"{chart_type}\".", errors)
        if f'type === "{chart_type}"' not in html:
            fail(f"Falta rama JS `type === \"{chart_type}\"` en renderChart().", errors)
    ok(f"Las {len(EXPECTED_CHART_TYPES)} pestañas de gráficas están declaradas y manejadas.")

    # Verificar que no exista un `else {` genérico antes de un `else if (` en renderChart
    m = re.search(r"function renderChart\s*\([^)]*\)\s*\{(.*?)\n\s{4}\}", html, re.S)
    if m:
        body = m.group(1)
        if re.search(r"\}\s*else\s*\{[\s\S]*?\}\s*else\s+if\s*\(", body):
            fail("Orden inválido en renderChart(): hay un `} else {` antes de un `} else if (`.", errors)
        else:
            ok("Orden de ramas if / else if en renderChart() correcto.")


def check_js_syntax(html: str, errors: list[str]) -> None:
    scripts = re.findall(r"<script(?:\s[^>]*)?>(.*?)</script>", html, re.S | re.I)
    if not scripts:
        fail("No se encontraron bloques <script> en index.html.", errors)
        return

    node_bin = shutil.which("node")
    if not node_bin:
        print(f"[WARN] Node.js no está instalado; se omite `node --check` ({len(scripts)} scripts detectados).")
        return

    with tempfile.TemporaryDirectory() as tmpdir:
        for idx, code in enumerate(scripts, start=1):
            js_path = Path(tmpdir) / f"script_{idx}.js"
            js_path.write_text(code, encoding="utf-8")
            proc = subprocess.run(
                [node_bin, "--check", str(js_path)],
                capture_output=True,
                text=True,
            )
            if proc.returncode != 0:
                fail(f"Error de sintaxis JS en script #{idx}:\n{proc.stderr.strip()}", errors)
            else:
                ok(f"Sintaxis JS válida en script #{idx}.")


def check_local_assets(html: str, errors: list[str]) -> None:
    # Captura rutas relativas bajo Benchmark/ o downloads/ citadas en HTML o JS
    pattern = re.compile(r'["\']((?:Benchmark|downloads)/[^"\'#?]+)["\']')
    refs = sorted(set(pattern.findall(html)))
    if not refs:
        fail("No se encontraron referencias a archivos locales en index.html.", errors)
        return

    missing = 0
    for raw_ref in refs:
        rel_path = unquote(raw_ref)
        target = ROOT / rel_path
        if not target.is_file():
            fail(f"Archivo referenciado no existe: {rel_path}", errors)
            missing += 1

    if missing == 0:
        ok(f"Todos los {len(refs)} archivos locales referenciados existen.")


def check_weights_zip(errors: list[str]) -> None:
    if not WEIGHTS_ZIP.is_file():
        fail(f"No se encontró el ZIP de pesos: {WEIGHTS_ZIP.relative_to(ROOT)}", errors)
        return

    try:
        with zipfile.ZipFile(WEIGHTS_ZIP, "r") as zf:
            bad_member = zf.testzip()
            if bad_member is not None:
                fail(f"ZIP corrupto en el archivo: {bad_member}", errors)
                return

            names = {Path(name).name for name in zf.namelist()}
            missing = EXPECTED_ZIP_FILES - names
            if missing:
                fail(f"Faltan archivos dentro del ZIP: {sorted(missing)}", errors)
            else:
                ok(f"El ZIP contiene los {len(EXPECTED_ZIP_FILES)} archivos esperados.")

            # Validar SHA-256 usando SHA256SUMS interno
            sha_entries = [n for n in zf.namelist() if Path(n).name == "SHA256SUMS"]
            if sha_entries:
                sums_text = zf.read(sha_entries[0]).decode("utf-8")
                member_by_name = {Path(n).name: n for n in zf.namelist()}
                checked = 0
                for line in sums_text.splitlines():
                    line = line.strip()
                    if not line:
                        continue
                    expected_hash, filename = line.split(None, 1)
                    filename = filename.strip()
                    if filename not in member_by_name:
                        # SHA256SUMS del repo original también lista inventory/provenance opcionales
                        continue
                    raw_bytes = zf.read(member_by_name[filename])
                    actual_hash = hashlib.sha256(raw_bytes).hexdigest()
                    lf_hash = hashlib.sha256(raw_bytes.replace(b"\r\n", b"\n")).hexdigest()
                    if actual_hash == expected_hash:
                        checked += 1
                    elif filename.endswith((".json", ".md", ".txt")) and lf_hash == expected_hash:
                        print(f"[ OK ] SHA-256 coincide en formato LF para {filename} (CRLF de Windows detectado).")
                        checked += 1
                    else:
                        fail(
                            f"SHA-256 no coincide para {filename}: "
                            f"esperado {expected_hash}, obtenido {actual_hash}",
                            errors,
                        )
                ok(f"SHA-256 verificado para {checked} archivos dentro del ZIP.")
    except zipfile.BadZipFile:
        fail("El archivo de pesos no es un ZIP válido.", errors)


def main() -> int:
    errors: list[str] = []
    print(f"Validando sitio en: {ROOT}")

    if not INDEX.is_file():
        fail("No se encontró index.html en la raíz del repositorio.", errors)
        return 1

    html = INDEX.read_text(encoding="utf-8")
    check_html_structure(html, errors)
    check_js_syntax(html, errors)
    check_local_assets(html, errors)
    check_weights_zip(errors)

    if errors:
        print(f"\nResultado: FALLÓ ({len(errors)} error/es).")
        return 1

    print("\nResultado: TODO OK ✓")
    return 0


if __name__ == "__main__":
    sys.exit(main())
