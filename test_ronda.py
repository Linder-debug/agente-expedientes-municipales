import io
import json
import os
import sqlite3
import tempfile
import unittest
from email.message import Message
from pathlib import Path
from unittest.mock import Mock, patch

from cauce import consola
from cauce.motor import Motor


def catalogo(n=5):
    return [dict(id=f"BR-{i+101}",predio="Pampa Nube" if i%2==0 else "Mirador Gris",
                 revision=4,visado=False,custodio="Archivo") for i in range(n)]


class Indices(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.m=Motor(self.tmp.name)
        self.addCleanup(lambda:self.m.db.close())

    def test_rechazo_atomico(self):
        base=catalogo(1)[0]
        for invalido in [[],catalogo(51),[base,base],[{}]]+[
                [dict(base,**c)] for c in (dict(id="br#5"),dict(predio="  "),dict(revision=0),
                dict(revision=True),dict(visado=1),dict(custodio="Otro"))]:
            with self.subTest(invalido=invalido), self.assertRaises(ValueError):
                self.m.nueva(indice=invalido)
        for tabla in ("corridas","indice","eventos"):
            self.assertEqual(self.m.db.execute("select count(*) from "+tabla).fetchone()[0],0)

    def test_aislamiento_reinicio(self):
        a=catalogo();b=[dict(a[0],custodio="Catastro",revision=9,visado=True)]
        r=self.m.nueva(indice=a);s=self.m.nueva(indice=b);d=self.m.nueva()
        inicial=self.m.planos(d)
        self.m.db.close();self.m=Motor(self.tmp.name)
        self.assertEqual(self.m.planos(r),a)
        self.assertEqual(self.m.planos(s),b)
        self.assertEqual(self.m.planos(self.m.nueva()),inicial)

    def test_migracion(self):
        with tempfile.TemporaryDirectory() as d:
            con=sqlite3.connect(Path(d)/"gestion.sqlite")
            con.execute("create table indice(corrida text, plano text, predio text, custodio text, primary key(corrida,plano))")
            con.execute("insert into indice values('anterior','FL-96','Loma Azul','Catastro')")
            con.commit();con.close()
            motor=Motor(d)
            self.assertEqual(motor.planos("anterior"),[dict(id="FL-96",predio="Loma Azul",custodio="Catastro",revision=2,visado=True)])
            motor.db.close()

    def test_varios_sin_eleccion_por_orden(self):
        for n in (3,7,50):
            planos=catalogo(n)[::-1]
            nota="Falta un plano sin visar de Pampa Nube, revisión 4."
            r=self.m.nueva(nota,planos)
            elegibles=[p["id"] for p in planos if p["predio"]=="Pampa Nube"]
            lectura=dict(accion="incorporar",candidatos=elegibles[:1],revision=4,visado=False,citas=[nota])
            with patch("cauce.motor.interpretar",return_value=lectura) as lector:
                self.m.procesar(r,"inferencia")
                lector.assert_called_once_with(nota,planos)
            fila=self.m.estado(r)
            self.assertEqual(fila["estado"],"SX")
            resultado=json.loads(fila["lectura"])["resultado"]
            self.assertEqual(resultado["accion"],"incierta")
            self.assertCountEqual(resultado["candidatos"],elegibles)
            self.assertFalse(self.m.db.execute("select 1 from efectos where corrida=?",(r,)).fetchone())

    def test_ciclo_con_plano_propio(self):
        r=self.m.nueva("Pendiente incorporar al expediente el plano sin visar BR-103, revisión 4.",catalogo())
        self.m.procesar(r,"guiado")
        self.assertEqual(self.m.estado(r)["estado"],"S3")
        esperado=dict(plano="BR-103",predio="Pampa Nube",revision=4,visado=False)
        self.assertEqual(self.m.requerido(r),esperado)
        self.m.respuesta(r,"recibo",esperado)
        self.assertEqual(self.m.estado(r)["estado"],"S6")
        self.m.receptor(r,"NUBE-62")
        self.assertEqual(self.m.estado(r)["estado"],"S7")


class Servidor(unittest.TestCase):
    def test_direccion_predeterminada(self):
        with patch.dict(os.environ,{},clear=True):
            self.assertEqual(consola.direccion(),("127.0.0.1",8040))
            self.assertEqual(consola.origenes(),{"http://localhost:8040","http://127.0.0.1:8040"})

    def test_entorno(self):
        with patch.dict(os.environ,{"CAUCE_HOST":"0.0.0.0","PORT":"8092"},clear=True):
            self.assertEqual(consola.direccion(),("0.0.0.0",8092))

    def post(self, origen):
        peticion=Mock()
        peticion.headers=Message()
        peticion.headers["Host"]="ajeno.invalid"
        peticion.headers["Origin"]=origen
        peticion.headers["Content-Length"]="12"
        peticion.path="/"
        peticion.rfile=io.BytesIO(b"accion=nueva")
        with patch.object(consola,"motor",create=True) as m:
            m.nueva.return_value="abc"
            consola.Consola.do_POST(peticion)
        return peticion

    def test_origen_exacto(self):
        with patch.dict(os.environ,{"CAUCE_ORIGEN_PERMITIDO":"https://demo.invalid, https://vista.invalid:444"},clear=True):
            for permitido in ("https://demo.invalid","https://vista.invalid:444"):
                self.post(permitido).send_response.assert_called_once_with(303)
            for ajeno in ("https://ajeno.invalid","https://demo.invalid.ejemplo","https://vista.invalid","null"):
                self.post(ajeno).pagina.assert_called_once_with("Origen inválido",403)

    def test_sin_comodines_ni_rutas(self):
        for valor in ("*","https://*.invalid","https://demo.invalid/a","https://usuario@demo.invalid"):
            with patch.dict(os.environ,{"CAUCE_ORIGEN_PERMITIDO":valor}),self.assertRaises(ValueError):
                consola.origenes()

class TransporteIndice(unittest.TestCase):
    def test_payload_del_lector_externo(self):
        from cauce.motor import interpretar
        planos=catalogo()
        with patch.dict(os.environ,{"CAUCE_LECTOR_LOCAL":"lector-simulado"}), patch("subprocess.run") as ejecutar:
            ejecutar.return_value.stdout="{}"
            interpretar("Nota ficticia",planos)
            payload=json.loads(ejecutar.call_args.kwargs["input"])
            self.assertEqual(payload["planos"],planos)
            self.assertEqual(payload["indice"],[p["id"] for p in planos])

    def test_plantilla_y_campos_de_escenario(self):
        from cauce.interfaz import vista
        with tempfile.TemporaryDirectory() as d:
            motor=Motor(d)
            try:
                r=motor.nueva(indice=catalogo(2))
                self.assertIn('name="indice"',vista(motor,r,"/escenario",{}))
                self.assertIn('Volver a bandeja',vista(motor,r,"/detalle",{}))
                self.assertIn("BR-101",vista(motor,r,"/fuentes",{}))
            finally:
                motor.db.close()
