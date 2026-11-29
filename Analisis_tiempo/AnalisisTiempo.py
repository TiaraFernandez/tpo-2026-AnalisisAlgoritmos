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


def filtrar_tiempos_atipicos(mediciones):
    mediciones_filtradas = {}

    for n, tiempos in mediciones.items():
        if len(tiempos) < 3:
            mediciones_filtradas[n] = tiempos.copy()
            continue

        media = sum(tiempos) / len(tiempos)
        desviacion_estandar = math.sqrt(
            sum((tiempo - media) ** 2 for tiempo in tiempos) / len(tiempos)
        )

        if desviacion_estandar == 0:
            mediciones_filtradas[n] = tiempos.copy()
            continue

        tiempos_validos = [
            tiempo
            for tiempo in tiempos
            if abs((tiempo - media) / desviacion_estandar) < UMBRAL_ZSCORE
        ]
        cantidad_descartada = len(tiempos) - len(tiempos_validos)

        if cantidad_descartada:
            print(
                f"[AVISO] Para n={n} se excluyeron {cantidad_descartada} "
                f"medicion(es) con |z| >= {UMBRAL_ZSCORE}."
            )

        mediciones_filtradas[n] = tiempos_validos

    return mediciones_filtradas


def calcular_estadisticas(mediciones):
    estadisticas = {}

    for n, tiempos in mediciones.items():
        if not tiempos:
            continue

        media = sum(tiempos) / len(tiempos)
        desviacion_media_absoluta = sum(abs(t - media) for t in tiempos) / len(tiempos)

        estadisticas[n] = {
            "media": media,
            "desviacion_media_absoluta": desviacion_media_absoluta
        }

    return estadisticas

def desviaciones_absolutas(mediciones, estadisticas):
    desviaciones = {}

    for n, tiempos in mediciones.items():
        if not tiempos or n not in estadisticas:
            continue

        media = estadisticas[n]["media"]
        desviaciones[n] = [
            abs(tiempo - media)
            for tiempo in tiempos
        ]

    return desviaciones

def graficar(estadisticas):
    if not estadisticas:
        print("[ERROR] No hay datos para graficar.")
        return

    fig, ax = plt.subplots(figsize=(9, 5))

    n_it = sorted(estadisticas)
    tiempos_it = [estadisticas[n]["media"] for n in n_it]
    ax.plot(n_it, tiempos_it, "o-", color="blue", label="Media")

    ax.set_title("Tiempo promedio por tamaño de entrada n")
    ax.set_xlabel("n")
    ax.set_ylabel("Tiempo promedio (ns)")
    ax.grid(True, which="both", linestyle="--", linewidth=0.5)

    ax.legend()
    plt.tight_layout()
    plt.savefig(DIRECTORIO_SCRIPT / "grafico.png", dpi=150, bbox_inches="tight")
    plt.close()


def mostrar_tabla(estadisticas):
    n_values = sorted(n for n in estadisticas if n % 1000 == 0)

    if not n_values:
        print("[ERROR] No hay tamaños múltiplos de 100 para mostrar en la tabla.")
        return

    filas = []
    for n in n_values:
        datos = estadisticas.get(n)

        if datos is not None:
            media = f"{datos['media']:.5f}" if datos['media'] < 1 else f"{datos['media']:.2f}"
            desviacion = f"{datos['desviacion_media_absoluta']:.5f}"
        else:
            media, desviacion = "-", "-"

        filas.append([
            n,
            media,
            desviacion,
        ])

    fig, ax = plt.subplots(figsize=(10, max(4, len(filas) * 0.35)))
    ax.axis("off")

    columnas = [
        "n",
        "Media (ns)",
        "Desviación media abs. (ns)",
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

    plt.title("Resumen de tiempos y desviaciones por n", pad=20, fontsize=12, fontweight="bold")
    plt.tight_layout()
    plt.savefig(DIRECTORIO_SCRIPT / "tabla_tiempos.png", dpi=150, bbox_inches="tight")
    plt.close()

def mostrar_tabla_desviaciones(desviaciones):
    n_values = sorted(n for n in desviaciones if n % 1000 == 0)

    if not n_values:
        print("[ERROR] No hay tamaños múltiplos de 100 para mostrar en la tabla.")
        return

    cantidad_ejecuciones = max(
        len(desviaciones[n])
        for n in n_values
    )

    filas = []

    for n in n_values:
        fila = [n]

        for desviacion in desviaciones[n]:
            fila.append(
                f"{desviacion:.5f}" if desviacion < 1 else f"{desviacion:.2f}"
            )

        fila.extend(
            ["-"] * (cantidad_ejecuciones - len(desviaciones[n]))
        )

        filas.append(fila)

    columnas = ["n"] + [
        f"Ejecución {numero}"
        for numero in range(1, cantidad_ejecuciones + 1)
    ]

    fig, ax = plt.subplots(
        figsize=(
            max(8, cantidad_ejecuciones * 1.5),
            max(4, len(filas) * 0.35)
        )
    )

    ax.axis("off")

    tabla = ax.table(
        cellText=filas,
        colLabels=columnas,
        loc="center",
        cellLoc="center"
    )

    tabla.auto_set_font_size(False)
    tabla.set_fontsize(9)
    tabla.scale(1, 1.4)

    plt.title(
        "Desviación absoluta respecto a la media por ejecución (ns)",
        pad=20,
        fontsize=12,
        fontweight="bold"
    )

    plt.tight_layout()
    plt.savefig(
        DIRECTORIO_SCRIPT / "tabla_desviacion_absoluta.png",
        dpi=150,
        bbox_inches="tight"
    )
    plt.close()

# ---- Uso principal ----
if __name__ == "__main__":
    mediciones = leer_tiempos(DIRECTORIO_SCRIPT / "tiempos_empiricos.csv")
    mediciones = filtrar_tiempos_atipicos(mediciones)

    estadisticas = calcular_estadisticas(mediciones)
    desviaciones = desviaciones_absolutas(mediciones, estadisticas)
    
    graficar(estadisticas)
    mostrar_tabla(estadisticas)
    mostrar_tabla_desviaciones(desviaciones)
