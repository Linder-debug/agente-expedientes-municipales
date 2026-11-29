import json
import unittest
from unittest.mock import Mock
from herramientas.lector_clausulas import interpretar


class Clausulas(unittest.TestCase):
    def leer(self, nota, fin="stop", **cambios):
        datos = dict(accion="incorporar", documento=[2], evidencia=[1, 2],
                     revision=4, visado=True)
        datos.update(cambios)
        modelo = Mock()
        modelo.create_chat_completion.return_value = {"choices": [
            {"finish_reason": fin, "message": {"content": json.dumps(datos)}}]}
        salida = interpretar(modelo, dict(nota=nota, indice=["K-6", "K-60"]))
        modelo.create_chat_completion.assert_called_once()
        return salida

    def test_documento_vigente_y_citas(self):
        nota = "Quedó archivado K-6;  Incorporar K-60, revisión 4 visada."
        salida = self.leer(nota)
        self.assertEqual(salida, dict(accion="incorporar", candidatos=["K-60"],
                         revision=4, visado=True, citas=["Quedó archivado K-6",
                         "Incorporar K-60, revisión 4 visada."]))

    def test_negacion(self):
        salida = self.leer("Ya no se pide K-6.", accion="ninguna", documento=[1], evidencia=[1])
        self.assertEqual(salida, dict(accion="ninguna", candidatos=[], revision=None,
                                     visado=None, citas=["Ya no se pide K-6."]))

    def test_ambiguedad(self):
        for nota in ["Incorporar el plano.", "Incorporar K-6 o K-60."]:
            with self.subTest(nota=nota):
                salida = self.leer(nota, documento=[1], evidencia=[1])
                self.assertEqual(salida["accion"], "incierta")
                self.assertEqual(salida["candidatos"], ["K-6", "K-60"])

    def test_referencias_o_salida_invalidas(self):
        for cambios in [{"evidencia":[]}, {"documento":[0]}, {"documento":[True]},
                        {"evidencia":[3]}, {"revision":False}, {"fin":"length"}]:
            with self.subTest(cambios=cambios), self.assertRaises(ValueError):
                self.leer("Primera oración. Segunda oración.", **cambios)
