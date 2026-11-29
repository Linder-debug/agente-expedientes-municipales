import os
import tempfile
import unittest
from cauce.motor import Motor, EXIGIDO


class Archivo(unittest.TestCase):
    def setUp(self):
        carpeta=tempfile.TemporaryDirectory()
        self.addCleanup(carpeta.cleanup)
        self.m=Motor(carpeta.name)
        self.addCleanup(self.m.db.close)
        self.r=self.m.nueva()
        self.m.procesar(self.r,"guiado")

    def estado(self):
        return self.m.estado(self.r)["estado"]

    def cantidad(self, clave):
        return self.m.db.execute("select count(*) from efectos where corrida=? and clave=?",(self.r,clave)).fetchone()[0]

    def test_T01(self):
        self.assertEqual(self.estado(),"S3")
        self.assertEqual(self.cantidad("M1"),1)
        estados=[r[0] for r in self.m.db.execute("select estado from eventos order by n")]
        self.assertEqual(estados,["S0","S1","S2","S3"])

    def test_T02_T03(self):
        self.m.respuesta(self.r,"a",dict(EXIGIDO,revision=1))
        self.assertEqual(self.cantidad("M3"),1)
        self.assertEqual(self.cantidad("DOC-2"),0)
        self.assertEqual(self.cantidad("M7"),0)
        self.m.respuesta(self.r,"b",EXIGIDO,solicitud="M3")
        self.assertEqual(self.estado(),"S6")
        self.assertEqual(self.cantidad("DOC-2"),1)
        self.m.consultar(self.r)
        self.assertEqual(self.estado(),"S6")
        self.m.receptor(self.r,"REF-LEO",True)
        self.assertEqual(self.estado(),"S6")
        self.m.consultar(self.r)
        self.assertEqual(self.estado(),"S7")
        self.assertEqual(self.cantidad("M7"),1)

    def test_T04(self):
        self.m.respuesta(self.r,"a",EXIGIDO)
        self.m.receptor(self.r)
        self.assertEqual(self.estado(),"S7")
        self.assertEqual(self.cantidad("M3"),0)
        self.assertEqual(self.cantidad("M7"),1)

    def test_T08(self):
        for i,doc in enumerate([None,dict(EXIGIDO,predio="otro"),dict(EXIGIDO,plano="otro"),dict(EXIGIDO,visado=False)]):
            with self.subTest(doc=doc):
                self.m.respuesta(self.r,str(i),doc)
                self.assertEqual(self.estado(),"S3")
                self.assertEqual(self.cantidad("M7"),0)
                self.assertEqual(self.cantidad("DOC-2"),0)

    def test_T14(self):
        antes=self.m.ciudadana(self.r)
        self.m.respuesta(self.r,"a",EXIGIDO)
        self.m.receptor(self.r)
        self.assertIn("Evaluación",self.m.ciudadana(self.r))
        otra=self.m.nueva()
        self.assertEqual(self.m.estado(otra)["estado"],"S0")
        self.assertEqual(antes,self.m.ciudadana(otra))
        self.assertNotIn("O-17",antes)
        self.assertFalse(self.m.db.execute("select 1 from evaluacion.movimientos where corrida=?",(otra,)).fetchone())

    def test_movimiento_ajeno(self):
        self.m.respuesta(self.r,"a",EXIGIDO)
        with self.m.db:
            self.m.db.execute("insert into evaluacion.movimientos values(?,?,?,?,?,?)",(self.r,"A-03","GD-999","DOC-2","Evaluación documental","MOV-204"))
        self.m.consultar(self.r)
        self.assertEqual(self.estado(),"S6")
        self.assertEqual(self.cantidad("M7"),0)

    @unittest.skipUnless(os.environ.get("CAUCE_LECTOR_LOCAL") and os.environ.get("CAUCE_CASOS_T12"),"pendiente lector real + textos reservados de Leo")
    def test_T12ab(self):
        import json
        from pathlib import Path
        casos=json.loads(Path(os.environ["CAUCE_CASOS_T12"]).read_text())
        self.assertGreaterEqual(len({c["nota"] for c in casos if c["tipo"]=="parafrasis"}),3)
        self.assertTrue({"negacion","ambiguedad"}.issubset({c["tipo"] for c in casos}))
        for c in casos:
            with self.subTest(nota=c["nota"]):
                r=self.m.nueva(c["nota"])
                self.m.procesar(r,"inferencia")
                fila=self.m.estado(r)
                self.assertEqual(fila["estado"],"S3" if c["tipo"]=="parafrasis" else "SX")
                lectura=json.loads(fila["lectura"])["resultado"]
                candidatos = set(lectura["candidatos"])
                esperados = set(c["candidatos"])
                if c["tipo"] == "negacion":
                    self.assertEqual(c["accion"], "ninguna")
                    self.assertTrue(candidatos <= esperados)
                else:
                    self.assertEqual(candidatos, esperados)
                self.assertEqual(lectura["accion"],c["accion"])
                self.assertTrue(lectura["citas"])
                self.assertTrue(all(x and x in c["nota"] for x in lectura["citas"]))
                if fila["estado"]=="SX":
                    self.assertFalse(self.m.db.execute("select 1 from efectos where corrida=?",(r,)).fetchone())


if __name__=="__main__":
    unittest.main()
