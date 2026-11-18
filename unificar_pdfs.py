import os
import sys

import pypdf
from pypdf.errors import PyPdfError

# Configurar salida UTF-8 si la consola de Windows lo requiere
if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except (AttributeError, OSError, ValueError):
        pass

if getattr(sys, "frozen", False):
    # Si corre como ejecutable compilado:
    BASE_DIR = os.path.dirname(sys.executable)
else:
    # Si corre como script .py normal:
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))

INPUT_DIR = os.path.join(BASE_DIR, "pdfs_originales")
OUTPUT_DIR = os.path.join(BASE_DIR, "pdfs_unificados")
OUTPUT_FILENAME = "pdfs_unificados.pdf"

os.makedirs(INPUT_DIR, exist_ok=True)
os.makedirs(OUTPUT_DIR, exist_ok=True)

pdf_files = sorted(
    [
        f
        for f in os.listdir(INPUT_DIR)
        if f.lower().endswith(".pdf")
        and f.lower() not in (OUTPUT_FILENAME.lower(), "rotulos_unidos.pdf")
    ],
    key=lambda f: f.lower(),
)

if not pdf_files:
    print(f"No se encontraron archivos PDF en la carpeta '{INPUT_DIR}'.")
else:
    print(f"Unificando {len(pdf_files)} archivo(s) en orden alfabético...")

    writer = pypdf.PdfWriter()
    archivos_agregados = 0

    for filename in pdf_files:
        input_pdf = os.path.join(INPUT_DIR, filename)

        try:
            reader = pypdf.PdfReader(input_pdf)
            num_pages = len(reader.pages)
            print(f"\n[+] Agregando: {filename} ({num_pages} página(s))")

            # append() conserva exactamente las dimensiones, escala y calidad original
            writer.append(input_pdf)
            archivos_agregados += 1

        except (PyPdfError, OSError, ValueError) as err:
            print(f"[-] Error al procesar {filename}: {err}")

    if archivos_agregados > 0:
        output_pdf = os.path.join(OUTPUT_DIR, OUTPUT_FILENAME)
        try:
            with open(output_pdf, "wb") as out_file:
                writer.write(out_file)
            writer.close()

            total_pages = len(pypdf.PdfReader(output_pdf).pages)
            final_mb = os.path.getsize(output_pdf) / (1024 * 1024)

            print(f"\n[OK] Unificación terminada exitosamente.")
            print(f"    Archivo generado: {output_pdf}")
            print(f"    Total de páginas: {total_pages}")
            print(f"    Tamaño final:     {final_mb:.2f} MB")
        except (PyPdfError, OSError, ValueError) as err:
            print(f"\n[-] Error al guardar el archivo unificado: {err}")
    else:
        writer.close()
        print("\n[-] No se pudo agregar ningún archivo PDF válido.")

input("\nPresiona [Enter] para cerrar...")
