from contextlib import ExitStack
import json
import os
from http.client import HTTPConnection
from http.server import HTTPServer
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Thread
import unittest
from unittest.mock import patch
from urllib.parse import parse_qs, urlencode, urlsplit

from cauce import consola
from cauce.motor import Motor


def plano(codigo):
    return dict(id=codigo, predio="VC-041", custodio="Archivo", revision=2, visado=True)


class FormularioIndice(unittest.TestCase):
    def setUp(self):
        recursos = ExitStack()
        self.addCleanup(recursos.close)
        carpeta = recursos.enter_context(TemporaryDirectory())
        self.carpeta = Path(carpeta)
        self.indice = [plano("P-17"), plano("P-71")]
        self.nota = "Falta incorporar el plano visado del predio VC-041, revisión 2."
        servidor = recursos.enter_context(HTTPServer(("127.0.0.1", 0), consola.Consola))
        puerto = servidor.server_port
        recursos.enter_context(patch.dict(os.environ, {"PORT": str(puerto), "CAUCE_ORIGEN_PERMITIDO": ""}))
        self.origen = f"http://127.0.0.1:{puerto}"
        self.conexion = HTTPConnection("127.0.0.1", puerto, timeout=5)
        self.addCleanup(self.conexion.close)
        motor = Motor(self.carpeta)
        self.addCleanup(motor.db.close)
        self.base = motor
        # La conexión del servidor se crea en el hilo que atiende SQLite.

        def servir():
            motor_http = Motor(self.carpeta)
            try:
                with patch.object(consola, "motor", motor_http, create=True):
                    servidor.serve_forever(poll_interval=0.01)
            finally:
                motor_http.db.close()

        hilo = Thread(target=servir, daemon=True)
        hilo.start()
        self.addCleanup(hilo.join, 5)
        self.addCleanup(servidor.shutdown)

    def peticion(self, metodo, ruta, **campos):
        cuerpo = urlencode(campos) if metodo == "POST" else None
        self.conexion.request(metodo, ruta, cuerpo, {
            "Content-Type": "application/x-www-form-urlencoded",
            "Origin": self.origen,
        })
        respuesta = self.conexion.getresponse()
        return respuesta.status, respuesta.getheader("Location"), respuesta.read().decode()

    def crear(self, **campos):
        estado, destino, _ = self.peticion("POST", "/?r=", accion="nueva",
                                          nota=self.nota, **campos)
        self.assertEqual(estado, 303)
        ruta = urlsplit(destino)
        self.assertEqual(ruta.path, "/detalle")
        return parse_qs(ruta.query)["r"][0]

    def crear_con_indice(self):
        return self.crear(indice=json.dumps(self.indice))

    def test_indice_propio_desde_escenario(self):
        origen = self.crear()
        estado, _, html = self.peticion("GET", "/escenario?r="+origen)
        self.assertEqual(estado, 200)
        self.assertRegex(html, r'<form[^>]+method="post" action="/\?r=">[^<]*<input[^>]+name="accion" value="nueva">(?:(?!</form>).)*name="indice"(?:(?!</form>).)*Crear corrida con índice propio')
        corrida = self.crear_con_indice()
        self.assertEqual(self.base.planos(corrida), self.indice)

    def test_aislamiento_del_catalogo_predeterminado(self):
        primera = self.crear_con_indice()
        segunda = self.crear()
        self.assertEqual(self.base.planos(primera), self.indice)
        self.assertCountEqual(self.base.planos(segunda), [plano("P-17"), plano("P-18")])

    def test_indices_invalidos_sin_corrida(self):
        inicial = self.crear_con_indice()
        for entrada, aviso in (("[", "Expecting value"),
                                ("[]", "entre 1 y 50"),
                                (json.dumps([plano(f"P-{i}") for i in range(1, 52)]), "entre 1 y 50")):
            with self.subTest(entrada=entrada[:20]):
                estado, destino, html = self.peticion("POST", "/?r=", accion="nueva",
                                                     nota=self.nota, indice=entrada)
                self.assertEqual(estado, 400)
                self.assertIsNone(destino)
                self.assertIn(aviso, html)
                self.assertEqual([f[0] for f in self.base.db.execute("select id from corridas")], [inicial])

    def test_persistencia_al_reabrir_motor(self):
        corrida = self.crear_con_indice()
        reabierto = Motor(self.carpeta)
        try:
            self.assertEqual(reabierto.planos(corrida), self.indice)
        finally:
            reabierto.db.close()

    def test_ambiguedad_con_lector_simulado(self):
        corrida = self.crear_con_indice()
        # El mismo punto de simulación de test_ronda.py.
        lectura = dict(accion="incierta", candidatos=["P-17", "P-71"],
                       revision=2, visado=True, citas=[self.nota])
        with patch("cauce.motor.interpretar", return_value=lectura) as lector:
            estado, _, _ = self.peticion("POST", "/?r="+corrida, accion="inferencia")
            self.assertEqual(estado, 303)
            lector.assert_called_once_with(self.nota, self.indice)
        fila = self.base.estado(corrida)
        self.assertEqual(fila["estado"], "SX")
        resultado = json.loads(fila["lectura"])["resultado"]
        self.assertEqual(resultado["accion"], "incierta")
        self.assertCountEqual(resultado["candidatos"], ["P-17", "P-71"])
        self.assertIsNone(self.base.db.execute(
            "select 1 from efectos where corrida=?", (corrida,)).fetchone())
