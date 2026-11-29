"""Capturar las cinco vistas a dos anchos con Chrome local en una base temporal."""
import argparse
from http.server import HTTPServer
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
from threading import Thread

from cauce import consola
from cauce.motor import EXIGIDO, Motor


def capturar(chrome, destino):
    destino.mkdir(parents=True,exist_ok=True)
    with TemporaryDirectory() as carpeta:
        motor=Motor(carpeta)
        j=motor.nueva()
        motor.procesar(j,"guiado",pausa=True)
        motor.traslado(j)
        motor.despachar(j,"P1")
        motor.decision(j,"Mateo","presentar","P2")
        a=motor.nueva()
        motor.procesar(a,"guiado")
        motor.respuesta(a,"revision-anterior",dict(EXIGIDO,revision=1,visado=False))
        motor.db.close()
        with HTTPServer(("127.0.0.1",0),consola.Consola) as servidor:
            def servir():
                consola.motor=Motor(carpeta)
                try:
                    servidor.serve_forever()
                finally:
                    consola.motor.db.close()
            hilo=Thread(target=servir)
            hilo.start()
            try:
                for ruta in ("","detalle","comprobacion","jefatura","entrevista"):
                    corrida=a if ruta=="comprobacion" else j
                    url=f"http://127.0.0.1:{servidor.server_port}/{ruta}?r={corrida}"
                    for ancho,alto in ((390,844),(1440,1000)):
                        png=destino/f"{ruta or 'bandeja'}-{ancho}.png"
                        subprocess.run([chrome,"--headless","--disable-gpu","--no-first-run",
                                        "--disable-background-networking","--no-default-browser-check",
                                        f"--user-data-dir={carpeta}/perfil",f"--window-size={ancho},{alto}",
                                        f"--screenshot={png.resolve()}",url],check=True,timeout=40)
            finally:
                servidor.shutdown()
                hilo.join()


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--chrome",default="chromium")
    parser.add_argument("--salida",type=Path,default=Path("capturas-chrome"))
    args=parser.parse_args()
    capturar(args.chrome,args.salida)
