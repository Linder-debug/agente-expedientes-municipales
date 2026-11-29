import tempfile
import unittest
from cauce.motor import Motor, EXIGIDO


class Custodia(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.m=Motor(self.tmp.name)
        self.addCleanup(lambda: self.m.db.close())
        self.r=self.m.nueva()
        self.m.procesar(self.r,"guiado",pausa=True)

    def cambio(self):
        self.m.traslado(self.r)
        self.m.despachar(self.r,"P1")

    def test_T05(self):
        self.cambio()
        self.assertEqual(self.m.estado(self.r)["estado"],"SA")
        self.assertTrue(self.m.tiene(self.r,"P1-retirado"))
        self.assertFalse(self.m.tiene(self.r,"M1"))
        self.assertFalse(self.m.tiene(self.r,"M6"))

    def test_T06(self):
        self.cambio()
        with self.assertRaises(ValueError):
            self.m.decision(self.r,"Jefatura","aprobar","P2")
        self.m.decision(self.r,"Mateo","presentar","P2")
        with self.assertRaises(ValueError):
            self.m.decision(self.r,"Mateo","aprobar","P2")
        self.m.decision(self.r,"Jefatura","aprobar","P2")
        with self.assertRaises(ValueError):
            self.m.despachar(self.r,"P1")
        self.m.despachar(self.r,"P2")
        self.m.respuesta(self.r,"1",dict(EXIGIDO,revision=1),"Catastro","M6")
        self.m.respuesta(self.r,"2",EXIGIDO,"Catastro","M3")
        self.m.receptor(self.r,"CAT-LEO")
        self.assertEqual(self.m.estado(self.r)["estado"],"S7")
        self.assertTrue(self.m.tiene(self.r,"M7"))
        self.assertFalse(self.m.tiene(self.r,"M1"))

    def test_T07(self):
        self.cambio()
        self.m.decision(self.r,"Mateo","presentar","P2")
        with self.assertRaises(ValueError):
            self.m.decision(self.r,"Jefatura","aprobar","P1")
        self.m.decision(self.r,"Jefatura","rechazar","P2","Custodia en revisión")
        self.assertEqual(self.m.estado(self.r)["estado"],"SX")
        with self.assertRaises(ValueError):
            self.m.despachar(self.r,"P2")
        self.assertFalse(self.m.tiene(self.r,"M6"))

    def test_T09(self):
        self.m.despachar(self.r,"P1")
        self.m.respuesta(self.r,"a",EXIGIDO,fallo_incorporacion=True)
        self.assertEqual(self.m.estado(self.r)["estado"],"S5")
        self.assertFalse(self.m.tiene(self.r,"A-03"))
        self.m.reintentar_incorporacion(self.r)
        self.m.consultar(self.r)
        self.assertEqual(self.m.estado(self.r)["estado"],"S6")
        self.assertFalse(self.m.tiene(self.r,"M7"))

    def test_T10(self):
        self.m.despachar(self.r,"P1")
        self.m.respuesta(self.r,"a",EXIGIDO)
        self.m.receptor(self.r,"REF-1",True)
        self.m.db.close()
        self.m=Motor(self.tmp.name)
        self.m.receptor(self.r,"REF-2",True)
        self.m.consultar(self.r)
        self.m.consultar(self.r)
        self.assertEqual([row[0] for row in self.m.db.execute("select referencia from evaluacion.movimientos")],["REF-1"])
        self.assertEqual(self.m.db.execute("select count(*) from eventos where estado='S7'").fetchone()[0],1)
        self.assertTrue(self.m.tiene(self.r,"M7"))

    def test_T11(self):
        self.m.despachar(self.r,"P1")
        self.m.respuesta(self.r,"a",EXIGIDO,"Archivo/alterno","desconocida","WhatsApp")
        self.assertEqual(self.m.estado(self.r)["estado"],"S3")
        self.m.respuesta(self.r,"b",EXIGIDO,"Archivo/alterno","M1","WhatsApp")
        self.m.respuesta(self.r,"c",EXIGIDO)
        self.assertEqual(self.m.estado(self.r)["estado"],"S6")
        for clave in ("sin-vincular/WhatsApp/a","entrada/WhatsApp/b","entrada/correo/c","DOC-2"):
            self.assertTrue(self.m.tiene(self.r,clave))
        self.assertEqual(self.m.db.execute("select count(*) from eventos where estado='S6'").fetchone()[0],1)

    def test_T12c(self):
        anterior=self.m.nueva()
        self.m.procesar(anterior,"guiado")
        self.m.respuesta(anterior,"doc",EXIGIDO)
        self.m.receptor(anterior,"REF-ANTERIOR")
        self.cambio()
        record=self.m.antecedentes(self.r)[0]
        self.assertEqual(record[:3],(anterior,"R-04 v1 §2","Histórico: regla anterior"))
        self.assertIn("REF-ANTERIOR",record[3])
        self.assertIn("histórico",self.m.tiene(self.r,"P1-retirado")[0])
        with self.assertRaises(ValueError):
            self.m.despachar(self.r,"P1")
        self.assertFalse(self.m.tiene(self.r,"M1"))

    def test_T13(self):
        self.m.despachar(self.r,"P1")
        self.m.respuesta(self.r,"a",EXIGIDO)
        self.m.receptor(self.r,"LEO",True)
        self.m.consultar(self.r,fallo_mensaje=True)
        self.assertEqual(self.m.estado(self.r)["estado"],"S7")
        self.assertFalse(self.m.tiene(self.r,"M7"))
        self.m.reintentar_mensaje(self.r)
        self.m.reintentar_mensaje(self.r)
        self.assertTrue(self.m.tiene(self.r,"M7"))
        self.assertFalse(self.m.tiene(self.r,"M7-pendiente"))
