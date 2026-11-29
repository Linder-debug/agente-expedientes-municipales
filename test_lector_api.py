import io
import json
import os
import secrets
import unittest
from contextlib import redirect_stderr, redirect_stdout
from unittest.mock import Mock, patch
from urllib.error import HTTPError

from cauce.interfaz import controles_lector
from herramientas import lector_api as api


class LectorAPI(unittest.TestCase):
    def setUp(self):
        self.marca = secrets.token_hex(16)
        entorno = patch.dict(os.environ, {"CAUCE_GEMINI_KEY":self.marca}, clear=True)
        entorno.start()
        self.addCleanup(entorno.stop)
        self.enviar = Mock()
        self.esperar = Mock()
        self.modelo = api.Gemini(self.enviar, self.esperar)
        self.nota = {"nota":"Falta anexar el plano X-73 visado, revisión 3.", "indice":["X-73","X-730"]}
        self.datos = dict(accion="incorporar", evidencia=[1], documento=[1], revision=3, visado=True)

    def respuesta(self, texto=None, fin="STOP"):
        contenido = texto if texto is not None else json.dumps(self.datos)
        self.enviar.return_value = json.dumps({"candidates":[{
            "finishReason":fin,"content":{"parts":[{"text":contenido}]}}]}).encode()

    def leer(self):
        return api.leer(self.nota, self.modelo)

    def falla(self):
        with self.assertRaisesRegex(ValueError,"bloqueo sigue abierto"):
            self.leer()

    def test_valida(self):
        self.respuesta()
        resultado = self.leer()
        self.assertEqual(resultado["citas"],[self.nota["nota"]])
        self.assertEqual(resultado["candidatos"],["X-73"])
        peticion, = self.enviar.call_args.args
        self.assertNotIn(self.marca,peticion.full_url+peticion.data.decode()+json.dumps(resultado))
        self.assertEqual(dict(peticion.header_items())["X-goog-api-key"],self.marca)
        self.assertEqual(json.loads(peticion.data)["generationConfig"]["responseMimeType"],"application/json")
        self.enviar.assert_called_once()

    def test_json_invalido(self):
        self.respuesta("{")
        self.falla()
        self.enviar.return_value=b"{"
        self.falla()

    def test_clave_duplicada(self):
        self.respuesta(json.dumps(self.datos).replace('"accion":', '"accion":"ninguna","accion":'))
        self.falla()

    def test_accion(self):
        self.datos["accion"]="aprobar"
        self.respuesta()
        self.falla()

    def test_clausula(self):
        self.datos["documento"]=[2]
        self.respuesta()
        self.falla()

    def test_cuota_agotada(self):
        self.enviar.side_effect=HTTPError("",429,"",{},None)
        self.falla()
        self.assertEqual(self.enviar.call_count,3)
        self.assertEqual([c.args[0] for c in self.esperar.call_args_list],[4,4,8])

    def test_reintento_recuperado(self):
        self.respuesta()
        self.enviar.side_effect=[HTTPError("",429,"",{},None),self.enviar.return_value]
        self.assertEqual(self.leer()["accion"],"incorporar")

    def test_timeout(self):
        self.enviar.side_effect=TimeoutError()
        self.falla()
        self.enviar.assert_called_once()

    def test_bloqueo_seguridad(self):
        self.enviar.return_value=b'{"promptFeedback":{"blockReason":"SAFETY"}}'
        self.falla()
        self.respuesta(fin="SAFETY")
        self.falla()

    def test_truncada(self):
        self.respuesta(fin="MAX_TOKENS")
        self.falla()

    def test_salida_sin_secreto(self):
        self.enviar.side_effect=HTTPError("",403,self.marca,{},None)
        out,err=io.StringIO(),io.StringIO()
        with patch.object(api,"Gemini",return_value=self.modelo), patch("sys.stdin",io.StringIO(json.dumps(self.nota))), redirect_stdout(out), redirect_stderr(err):
            codigo=api.main()
        self.assertEqual(codigo,1)
        self.assertEqual(out.getvalue(),"")
        self.assertNotIn(self.marca,err.getvalue())
        self.assertIn("bloqueo sigue abierto",err.getvalue())

    def test_modos(self):
        etiqueta=lambda accion,texto:texto
        html=controles_lector(etiqueta)
        self.assertIn(api.MODELO,html)
        self.assertIn(api.AVISO,html)
        self.assertNotIn(self.marca,html)
        del os.environ["CAUCE_GEMINI_KEY"]
        html=controles_lector(etiqueta)
        self.assertIn("guiada simulada",html)
        self.assertNotIn("lector por API",html)
