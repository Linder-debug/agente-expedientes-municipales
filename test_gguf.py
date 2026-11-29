import json
import unittest
from unittest.mock import Mock
from herramientas.lector_gguf import interpretar


class AdaptadorGGUF(unittest.TestCase):
    def setUp(self):
        self.peticion = {"nota": "Prueba de estructura.", "indice": ["X-42"]}
        self.datos = dict(accion="ninguna", candidatos=[], revision=None, visado=None,
                          citas=["Prueba de estructura."])
        self.modelo = Mock()

    def ejecutar(self, fin="stop"):
        self.modelo.create_chat_completion.return_value = {"choices": [
            {"finish_reason": fin, "message": {"content": json.dumps(self.datos)}}]}
        return interpretar(self.modelo, self.peticion)

    def test_esquema_del_indice(self):
        self.assertEqual(self.ejecutar(), self.datos)
        schema = self.modelo.create_chat_completion.call_args.kwargs["response_format"]["schema"]
        self.assertEqual(schema["properties"]["candidatos"]["items"]["enum"], ["X-42"])
        self.assertEqual(set(schema["properties"]["accion"]["enum"]), {"ninguna","incierta","incorporar"})

    def test_rechaza_salida_invalida(self):
        for cambio in ({"candidatos":["X-43"]}, {"citas":["ajena"]}, {"revision":True}):
            with self.subTest(cambio=cambio), unittest.mock.patch.dict(self.datos,cambio):
                with self.assertRaises(ValueError):
                    self.ejecutar()
        with self.assertRaises(ValueError):
            self.ejecutar("length")
