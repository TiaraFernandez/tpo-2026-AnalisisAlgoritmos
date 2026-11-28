import unittest
from CASO_02 import ruta_mas_barata

class TestCorrectitud(unittest.TestCase):
    """
    Evalua el comportamiento del programa cuando se cumple la precondicion P
    """

    def test_casos_tipicos(self):
        costo, camino= ruta_mas_barata([4, 2, 7, 3, 6, 1])
        self.assertEqual(costo, 10)
        self.assertEqual(camino, [0,1,3,5])

    def test_casos_base(self):
        costo,camino= ruta_mas_barata([])
        self.assertEqual(costo, 0)
        self.assertEqual(camino, [])

        costo2, camino2 = ruta_mas_barata ([4])
        self.assertEqual(costo2, 4)
        self.assertEqual(camino2, [0])

    def test_postcondicion_Q(self):
        prueba=[4, 2, 7, 3, 6, 1]
        costo, camino= ruta_mas_barata(prueba)
        self.assertEqual(camino[0], 0)      #El camino debe comenzar en el indice 0
        self.assertEqual(camino[-1], len(prueba)-1)     #Y debe terminar con el indice de la ultima posicion de la entrada

class TestRobustez(unittest.TestCase):
    """
    Evalua el comportamiento del programa cuando no se cumple la precondicion P
    """

    def test_entrada_no_numerica(self):
        with self.assertRaises(TypeError):
            ruta_mas_barata([4,5,'a',78])

    def test_entrada_none(self):
        with self.assertRaises(TypeError):
            ruta_mas_barata()


if __name__ == "__main__":
    unittest.main(verbosity=2)
