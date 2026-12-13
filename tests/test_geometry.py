import unittest
from core.geometry import (
    segmentos_intersectan, punto_en_poligono,
    segmento_intersecta_poligono
)


class PruebasGeometria(unittest.TestCase):
    def setUp(self):
        self.cuadrado = [(0, 0), (4, 0), (4, 4), (0, 4)]

    def test_segmentos_cruzados(self):
        self.assertTrue(segmentos_intersectan(
            (0, 0), (4, 4), (0, 4), (4, 0)
        ))

    def test_segmentos_separados(self):
        self.assertFalse(segmentos_intersectan(
            (0, 0), (4, 0), (0, 5), (4, 5)
        ))

    def test_punto_interior(self):
        self.assertTrue(punto_en_poligono((2, 2), self.cuadrado))

    def test_punto_exterior(self):
        self.assertFalse(punto_en_poligono((5, 5), self.cuadrado))

    def test_trayecto_cruza_poligono(self):
        self.assertTrue(segmento_intersecta_poligono(
            (-1, 2), (5, 2), self.cuadrado
        ))


if __name__ == "__main__":
    unittest.main()
