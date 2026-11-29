import tempfile
import unittest
from cauce.interfaz import vista
from cauce.motor import Motor, EXIGIDO


class Interfaz(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.m=Motor(tmp.name)
        self.addCleanup(self.m.db.close)
        self.r=self.m.nueva()

    def ver(self,path,args=None):
        pagina=vista(self.m,self.r,path,args or {})
        self.assertNotIn("@@",pagina)
        self.assertNotIn("MOV-204",pagina)
        return pagina

    def test_archivo_y_ciudadana(self):
        self.assertIn(self.r,self.ver("/"))
        self.assertIn("Preparar plan",self.ver("/detalle"))
        self.m.procesar(self.r,"guiado")
        self.m.respuesta(self.r,"a",dict(EXIGIDO,revision=1))
        self.assertIn("Respuesta insuficiente",self.ver("/comprobacion"))
        self.assertIn("Archivo",self.ver("/mensajes"))
        self.m.respuesta(self.r,"b",EXIGIDO)
        self.m.receptor(self.r,"REF-EXT-99",True)
        self.assertNotIn("REF-EXT-99",self.ver("/elena"))
        self.assertIn("Reintentar consulta",self.ver("/comprobacion"))
        self.m.consultar(self.r)
        self.assertIn("REF-EXT-99",self.ver("/elena"))
        self.assertIn("REF-EXT-99",self.ver("/comprobacion"))
        self.assertNotIn("R-04",self.ver("/elena"))

    def test_cambio_y_jefatura(self):
        self.m.procesar(self.r,"guiado",pausa=True)
        self.assertIn("Cambiar custodia",self.ver("/escenario"))
        self.m.traslado(self.r)
        self.m.despachar(self.r,"P1")
        self.assertIn("Solicitar visto bueno",self.ver("/plan"))
        self.m.decision(self.r,"Mateo","presentar","P2")
        self.assertNotIn('value="aprobar"',self.ver("/plan"))
        self.assertIn('value="aprobar"',self.ver("/plan",{"rol":["Jefatura"]}))
        self.m.decision(self.r,"Jefatura","aprobar","P2")
        self.m.despachar(self.r,"P2")
        self.m.respuesta(self.r,"c",EXIGIDO,"Catastro","M6")
        self.m.receptor(self.r,"CAT-123")
        self.assertIn("CAT-123",self.ver("/elena"))
