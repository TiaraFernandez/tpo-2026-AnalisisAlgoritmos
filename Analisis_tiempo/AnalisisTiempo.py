from collections import defaultdict
import csv
import math
from pathlib import Path
import matplotlib.pyplot as plt

DIRECTORIO_SCRIPT = Path(__file__).resolve().parent
UMBRAL_ZSCORE = 3

'''
Este archivo contiene el codigo para crear los graficos a partir de los tiempos empiricos recolectados.
'''

def leer_tiempos(nombre_archivo):
    mediciones = defaultdict(list)

    try:
        with open(nombre_archivo, newline="", encoding="utf-8") as archivo:
            # El punto y coma puede convivir con coma decimal en el CSV.
            muestra = archivo.read(2048)
            archivo.seek(0)
            delimitador = ';' if ';' in muestra else ','

            lector = csv.reader(archivo, delimiter=delimitador)

            for fila in lector:
                if len(fila) < 2:
                    continue

                try:
                    # Se convierte a float primero para aceptar valores como "12.0"
                    n = int(float(fila[0].strip()))
                    tiempo_str = fila[1].strip().replace(',', '.')
                    tiempo = float(tiempo_str)
                except ValueError:
                    if fila and fila[0].strip().lower() in {"n", "tamano", "tamaño"}:
                        continue
                    continue

                mediciones[n].append(tiempo)

    except FileNotFoundError:
        print(f"[AVISO] No se encontró el archivo '{nombre_archivo}'. Asegúrate de que esté en la misma carpeta.")

    return dict(mediciones)

def calcular_estadisticas(mediciones):
    estadisticas = {}

    for n, tiempos in mediciones.items():
        if not tiempos:
            continue

        media = sum(tiempos) / len(tiempos)
        desviacion_media_absoluta = sum(abs(t - media) for t in tiempos) / len(tiempos)
        minimo = min(tiempos)

        estadisticas[n] = {
            "media": media,
            "desviacion_media_absoluta": desviacion_media_absoluta,
            "minimo": minimo
        }

    return estadisticas

def validacion_orden_crecimiento(estadisticas): #comprobamos el orden lineal
    if not estadisticas:
        print("[ERROR] No hay datos para validar el crecimiento.")
        return {}

    cocientes = {}

    for n in sorted(estadisticas):
        if n == 0:
            print("[AVISO] Se omite n=0: T(n) / n no está definido.")
            continue
        if n < 0:
            raise ValueError(f"El tamaño n debe ser positivo; se recibió {n}.")

        cocientes[n] = estadisticas[n]["media"] / n

    return cocientes

def graficar_cocientes(cocientes):
    if not cocientes:
        print("[ERROR] No hay cocientes para graficar.")
        return

    fig, ax = plt.subplots(figsize=(9, 5))

    n_it = sorted(cocientes)
    cocientes_it = [cocientes[n] for n in n_it]
    ax.plot(n_it, cocientes_it, "o", color="green", label="T(n) / n")

    ax.set_title("Validación del crecimiento lineal")
    ax.set_xlabel("n")
    ax.set_ylabel("T(n) / n (ns por unidad de n)")
    ax.grid(True, which="both", linestyle="--", linewidth=0.5)

    ax.legend()
    plt.tight_layout()
    plt.savefig(DIRECTORIO_SCRIPT / "grafico_cocientes.png", dpi=150, bbox_inches="tight")
    plt.close()

def graficar(estadisticas):
    if not estadisticas:
        print("[ERROR] No hay datos para graficar.")
        return

    fig, ax = plt.subplots(figsize=(9, 5))

    n_it = sorted(estadisticas)
    tiempos_it = [estadisticas[n]["media"] for n in n_it]
    ax.plot(n_it, tiempos_it, "o", color="blue", label="Media")

    ax.set_title("Tiempo promedio por tamaño de entrada n")
    ax.set_xlabel("n")
    ax.set_ylabel("Tiempo promedio (ns)")
    ax.grid(True, which="both", linestyle="--", linewidth=0.5)

    ax.legend()
    plt.tight_layout()
    plt.savefig(DIRECTORIO_SCRIPT / "grafico.png", dpi=150, bbox_inches="tight")
    plt.close()

def mostrar_tabla(n_values):
    if not n_values:
        print("[ERROR] No hay tamaños múltiplos de 100 para mostrar en la tabla.")
        return

    filas = []
    for n in n_values:
        datos = estadisticas.get(n)

        if datos is not None:
            media = f"{datos['media']:.5f}" if datos['media'] < 1 else f"{datos['media']:.2f}"
            desviacion = f"{datos['desviacion_media_absoluta']:.5f}"
            minimo = f"{datos['minimo']:.5f}"
        else:
            media, desviacion, minimo = "-", "-", "-"

        filas.append([
            n,
            media,
            desviacion,
            minimo
        ])

    fig, ax = plt.subplots(figsize=(10, max(4, len(filas) * 0.35)))
    ax.axis("off")

    columnas = [
        "n",
        "Media (ns)",
        "Desviación media abs. (ns)",
        "Minimo (ns)"
    ]

    tabla = ax.table(
        cellText=filas,
        colLabels=columnas,
        loc="center",
        cellLoc="center"
    )

    tabla.auto_set_font_size(False)
    tabla.set_fontsize(9)
    tabla.scale(1, 1.4)

    plt.title("Resumen de tiempos por n", pad=20, fontsize=12, fontweight="bold")
    plt.tight_layout()
    plt.savefig(DIRECTORIO_SCRIPT / "tabla_tiempos.png", dpi=150, bbox_inches="tight")
    plt.close()


# ---- Uso principal ----
if __name__ == "__main__":
    mediciones = leer_tiempos(DIRECTORIO_SCRIPT / "tiempos_empiricos.csv")

    # grafica de la media
    estadisticas = calcular_estadisticas(mediciones)
    graficar(estadisticas)

    # tabulación de datos más significativos
    n_significativos = sorted(n for n in estadisticas if n % 1000 == 0)
    mostrar_tabla(n_significativos)

    # validación del orden teorico n con tecnica de cocientes
    cocientes = validacion_orden_crecimiento(estadisticas)
    graficar_cocientes(cocientes)
    


