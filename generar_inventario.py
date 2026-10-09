#!/usr/bin/env python3
"""Genera inventario_imagenes.csv a partir de las imagenes originales de la raiz
y su copia WebP en Webp/.

Uso: python3 generar_inventario.py

Columnas:
  archivo,ancho,alto,formato_real,extension,bytes,kilobytes,proporcion,alpha,
  fotogramas,webp_archivo,webp_present,webp_bytes

- Recorre SOLO imagenes de la raiz (no entra en .git ni en subdirectorios).
- Convencion de nombre WebP: base.webp; si la base (sin extension) choca con
  otra extension del mismo nombre, se usa base_<ext>.webp.
- webp_present = si/no ; webp_bytes = tamano del WebP (0 si no existe).
"""
import csv
import os
import sys

POSIBLES_EXT = (".png", ".jpg", ".jpeg", ".gif", ".webp")


def tiene_alpha(im):
    if im.mode in ("RGBA", "LA", "La"):
        return True
    if im.mode == "P" and "transparency" in im.info:
        return True
    return False


def webp_para(archivo, stems, webps):
    stem, ext = os.path.splitext(archivo)
    ext = ext[1:].lower()
    cand1 = f"{stem}.webp"
    cand2 = f"{stem}_{ext}.webp"
    if cand1 in webps:
        return cand1
    if cand2 in webps:
        return cand2
    return ""


def main():
    raiz = os.path.dirname(os.path.abspath(__file__))
    os.chdir(raiz)
    from PIL import Image  # import tardio para fallar solo al ejecutar

    directorio_webp = "Webp"
    if not os.path.isdir(directorio_webp):
        sys.exit("No existe la carpeta Webp/")
    webps = set(f for f in os.listdir(directorio_webp) if f.lower().endswith(".webp"))

    imagenes = sorted(
        f for f in os.listdir(".")
        if os.path.isfile(f) and os.path.splitext(f)[1].lower() in POSIBLES_EXT
    )
    # bases por stem para saber si hay colision de extensiones
    stems = {}
    for f in imagenes:
        s, e = os.path.splitext(f)
        stems.setdefault(s, []).append(e[1:].lower())

    filas = []
    sin_webp = []
    for f in imagenes:
        with Image.open(f) as im:
            ancho, alto = im.size
            formato = im.format
            alpha = "si" if tiene_alpha(im) else "no"
            fotogramas = getattr(im, "n_frames", 1)
        size = os.path.getsize(f)
        ext = os.path.splitext(f)[1].lower()
        proporcion = round(ancho / alto, 3) if alto else ""
        kb = round(size / 1024, 1)
        w = webp_para(f, stems, webps)
        if w:
            wp, wb = "si", os.path.getsize(os.path.join(directorio_webp, w))
        else:
            wp, wb = "no", 0
            sin_webp.append(f)
        filas.append([f, ancho, alto, formato, ext.lstrip("."), size, kb,
                      proporcion, alpha, fotogramas, w, wp, wb])

    with open("inventario_imagenes.csv", "w", newline="", encoding="utf-8") as fh:
        wr = csv.writer(fh, lineterminator="\r\n")
        wr.writerow(["archivo", "ancho", "alto", "formato_real", "extension",
                     "bytes", "kilobytes", "proporcion", "alpha", "fotogramas",
                     "webp_archivo", "webp_present", "webp_bytes"])
        wr.writerows(filas)

    print(f"filas escritas: {len(filas)}")
    print(f"sin WebP: {len(sin_webp)} {sin_webp}")
    huerfanos = webps - set(r[10] for r in filas if r[10])
    print(f"WebP huerfanos: {len(huerfanos)} {sorted(huerfanos)}")


if __name__ == "__main__":
    main()
