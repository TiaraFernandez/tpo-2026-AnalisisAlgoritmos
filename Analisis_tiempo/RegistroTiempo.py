import time
import random
import csv
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from CASO_02 import ruta_mas_barata

'''
Se realiza el registro de tiempos de ejecución a partir de tests
'''

def registrar_tiempos():
    tamanios = [0, 10, 100, 500, 1000, 5000, 10000, 50000]
    repeticiones = 10
    resultados = []

    for _ in range(repeticiones):
        random.shuffle(tamanios) # se mezcla aleatoriamente para asegurar una medición más real
        for n in tamanios:
            costos = [random.randint(1, 100) for _ in range(n)]
            
            inicio = time.perf_counter_ns()
            ruta_mas_barata(costos)
            fin = time.perf_counter_ns()
            
            resultados.append((n, fin - inicio))

    return resultados


if __name__ == "__main__":
    ruta_salida = Path(__file__).resolve().parent / "tiempos_empiricos.csv"

    with ruta_salida.open(mode="w", newline="", encoding="utf-8") as archivo:
        escritor = csv.writer(archivo)
        escritor.writerow(["n", "tiempo_ns"])
        escritor.writerows(registrar_tiempos())
