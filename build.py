#!/usr/bin/env python3
"""Genera los paquetes listos para subir a la web (estático/GitHub Pages) y para uso offline."""
import pathlib
import shutil
import subprocess
import sys
import zipfile

ROOT = pathlib.Path(__file__).resolve().parent
DIST = ROOT / "dist"
WEB_OUT = DIST / "web"
OFFLINE_OUT = DIST / "offline"
ZIP_PATH = DIST / "dm32-hotspot-web-offline-pack.zip"


def main():
    print("1. Ejecutando pruebas unitarias...")
    res = subprocess.run([sys.executable, "-m", "unittest", "discover", "-s", "tests", "-v"], cwd=ROOT)
    if res.returncode != 0:
        sys.exit(res.returncode)

    if DIST.exists():
        shutil.rmtree(DIST)
    WEB_OUT.mkdir(parents=True, exist_ok=True)
    OFFLINE_OUT.mkdir(parents=True, exist_ok=True)

    src_html = ROOT / "frontend" / "index.html"
    # 1) Paquete Web estático
    shutil.copy2(src_html, WEB_OUT / "index.html")
    (WEB_OUT / ".nojekyll").write_text("", encoding="utf-8")

    # 2) Archivo HTML único offline
    offline_html = OFFLINE_OUT / "dm32-hotspot-web-offline.html"
    shutil.copy2(src_html, offline_html)

    # 3) Paquete ZIP completo multiplataforma (Windows / macOS / Linux + HTML offline)
    include_items = [
        "backend/app.py",
        "frontend/index.html",
        "docs/ANALISIS_TECNICO.md",
        "requirements.txt",
        "README.md",
        "install.sh",
        "run.sh",
        "install.bat",
        "run.bat",
    ]
    with zipfile.ZipFile(ZIP_PATH, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        zf.write(offline_html, "dm32-hotspot-web-offline.html")
        for rel in include_items:
            p = ROOT / rel
            if p.is_file():
                zf.write(p, f"dm32-hotspot-web/{rel}")

    print("\nCompilación completada:")
    print(f"  - Web estática (subir a hosting/GitHub Pages): {WEB_OUT}")
    print(f"  - HTML único offline (abrir directo en Chrome/Edge): {offline_html}")
    print(f"  - ZIP completo multiplataforma: {ZIP_PATH}")


if __name__ == "__main__":
    main()
