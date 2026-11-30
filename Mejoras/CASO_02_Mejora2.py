'''
Propuesta para mejorar legibilidad
'''
def ruta_mas_barata(costos):
    n = len(costos)
    costo_min = 0
    recorrido = []

    if n != 0:
        mejor = [float("inf")] * n
        anterior = [None] * n
        mejor[0] = costos[0]

        for i in range(1, n):
            costo_previo, origen = mejor[i-1], i-1
        
            if i - 2 >= 0:
                costo_previo, origen = min(
                    (costo_previo, origen),
                    (mejor[i-2], i-2)
                )

            mejor[i] = costo_previo + costos[i]
            anterior[i] = origen

        actual = n - 1
        while actual is not None:
            recorrido.append(actual)
            actual = anterior[actual]

        recorrido.reverse()
        costo_min = mejor[-1]
    
    return costo_min, recorrido


if __name__ == "__main__":
    print(ruta_mas_barata([4, 2, 7, 3, 6, 1]))
