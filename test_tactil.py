import re
import tempfile
import unittest
from unittest.mock import Mock, patch

from cauce import consola
from cauce.interfaz import BASE, vista
from cauce.motor import EXIGIDO, Motor


class ControlesTactiles(unittest.TestCase):
    def test_altura_minima_de_las_cinco_acciones(self):
        css=(BASE/"tactil.css").read_text()
        selectores, propiedades=css.split("}",1)[0].split("{")
        for selector in (".laboratorio button",".accion-tactil button"):
            self.assertIn(selector,[s.strip() for s in selectores.split(",")])
        self.assertGreaterEqual(int(re.search(r"min-height:\s*(\d+)px",propiedades)[1]),44)
        self.assertIn('@import url("/tactil.css")',(BASE/"stitch.css").read_text())
        with tempfile.TemporaryDirectory() as carpeta:
            m=Motor(carpeta)
            try:
                r=m.nueva()
                m.procesar(r,"guiado",pausa=True)
                for ruta,nombre in (("/","Crear corrida"),("/detalle","Ejecutar P1")):
                    self.assertRegex(vista(m,r,ruta,{}),r'<form class="accion-tactil"[^>]*>(?:(?!</form>).)*?<button>'+nombre+'</button>')
                m.despachar(r,"P1")
                m.respuesta(r,"prueba",EXIGIDO)
                h=Mock(path="/laboratorio?r="+r)
                h.lista.return_value=""
                with patch.object(consola,"motor",m,create=True):
                    consola.Consola.do_GET(h)
                self.assertTrue(h.pagina.call_args.kwargs["laboratorio"])
                html=h.pagina.call_args.args[0]
                self.assertIn('class="laboratorio"',html)
                for nombre in ("Registrar en Evaluación","Consultar registro receptor","Entregar respuesta"):
                    self.assertIn("<button>"+nombre,html)
            finally:
                m.db.close()
