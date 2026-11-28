"""
Calcula el costo mínimo para llegar desde la posición 0 hasta la última
posición de una secuencia. Desde cada posición se puede avanzar 1 o 2
lugares y se paga el costo asociado a la posición de destino.

Entrada: lista de costos.
Salida: costo mínimo y recorrido reconstruido.
"""

def ruta_mas_barata(costos):
    n = len(costos)
    if n == 0:
        return 0, []

    mejor = [float("inf")] * n
    anterior = [None] * n
    mejor[0] = costos[0]

    for i in range(1, n):
        opciones = []
        if i - 1 >= 0:
            opciones.append((mejor[i - 1], i - 1))
        if i - 2 >= 0:
            opciones.append((mejor[i - 2], i - 2))

        costo_previo, origen = min(opciones)
        mejor[i] = costo_previo + costos[i]
        anterior[i] = origen

    recorrido = []
    actual = n - 1
    while actual is not None:
        recorrido.append(actual)
        actual = anterior[actual]

    recorrido.reverse()
    return mejor[-1], recorrido


if __name__ == "__main__":
    print(ruta_mas_barata([4, 2, 7, 3, 6, 1]))
