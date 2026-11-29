"""Banco de verificación local, sin diseño de producto."""
from html import escape
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import parse_qs, urlsplit
from pathlib import Path
import json
import subprocess
import os
import re
import uuid
from . import area
from .interfaz import BASE, NOMBRES, vista, controles_lector
from .motor import Motor, NOTA


def direccion():
    puerto=int(os.environ.get("PORT","8040"))
    if not 1 <= puerto <= 65535:
        raise ValueError("PORT debe estar entre 1 y 65535")
    return os.environ.get("CAUCE_HOST","127.0.0.1"), puerto


def origenes():
    puerto=direccion()[1]
    permitidos={f"http://localhost:{puerto}",f"http://127.0.0.1:{puerto}"}
    configurados=os.environ.get("CAUCE_ORIGEN_PERMITIDO","").strip()
    for valor in configurados.split(",") if configurados else ():
        valor=valor.strip()
        if not re.fullmatch(r"https?://(?:[A-Za-z0-9.-]+|\[[0-9a-fA-F:]+\])(?::[0-9]+)?",valor):
            raise ValueError("Se requiere un origen HTTP(S) exacto, sin ruta ni comodín")
        if urlsplit(valor).port == 0:
            raise ValueError("Puerto de origen inválido")
        permitidos.add(valor)
    return permitidos


def formulario(accion, titulo, campos=""):
    return f'<form method="post"><input type="hidden" name="accion" value="{accion}">{campos}<button>{titulo}</button></form>'


class Consola(BaseHTTPRequestHandler):
    def pagina(self, cuerpo, status=200, laboratorio=False):
        estilo = '<link rel="stylesheet" href="/tactil.css">' if laboratorio else ""
        datos = ('<!doctype html><html lang="es"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><link rel="icon" href="/marca/cauce-favicon-32.png">'+estilo+'<title>Cauce · Verificación</title><header><img src="/marca/cauce-mark-white-1024.png" alt="" width="24" style="background:#1E3A5F"> Cauce</header><main>'+cuerpo+'</main></html>').encode()
        self.send_response(status)
        self.send_header("Content-Type","text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write(datos)

    def do_GET(self):
        url = urlsplit(self.path)
        r = parse_qs(url.query).get("r", [""])[0]
        if url.path in ("/marca/cauce-favicon-32.png","/marca/cauce-mark-white-1024.png"):
            contenido=(BASE.parents[1]/"assets"/"logo"/url.path.split("/")[-1]).read_bytes()
            self.send_response(200)
            self.send_header("Content-Type","image/png")
            self.end_headers()
            self.wfile.write(contenido)
            return
        if url.path in ("/stitch.css", "/tactil.css"):
            self.send_response(200)
            self.send_header("Content-Type","text/css; charset=utf-8")
            self.end_headers()
            self.wfile.write((BASE/url.path[1:]).read_bytes())
            return
        if url.path in (*NOMBRES,"/entrevista","/fuentes","/practica","/memoria","/jefatura") and url.path not in ("/laboratorio","/evaluacion"):
            try:
                pagina=vista(motor,r,url.path,parse_qs(url.query))
            except ValueError as error:
                return self.pagina(escape(str(error)),404)
            self.send_response(200)
            self.send_header("Content-Type","text/html; charset=utf-8")
            self.end_headers()
            self.wfile.write(pagina.encode())
            return
        try:
            fila = motor.estado(r)
        except ValueError:
            return self.pagina("Corrida desconocida",404)
        if url.path == "/elena":
            return self.pagina("<h1>Mi solicitud</h1>"+escape(motor.ciudadana(r)))
        if url.path == "/evaluacion":
            rows = motor.db.execute("select expediente, documento, etapa, referencia from evaluacion.movimientos where corrida=?",(r,))
            return self.pagina("<h1>Bandeja de Evaluación</h1>"+self.lista(rows))
        if url.path != "/laboratorio":
            return self.pagina("Página desconocida",404)
        cuerpo = f'<h1>GD-026 · {fila["estado"]}</h1><p>Consola de prueba · canales simulados</p><p>{escape(r)}</p><p>{escape(fila["nota"])}</p><pre>{escape(fila["lectura"])}</pre>'
        estado = fila["estado"]
        if estado=="S0":
            cuerpo += formulario("guiado","Procesar O-17 · lectura guiada simulada")+controles_lector(formulario)
        if estado=="S2":
            plan = "P2" if motor.tiene(r,"P2-aprobado") else "P1"
            cuerpo += formulario("despachar","Ejecutar "+plan,'<input type="hidden" name="plan" value="'+plan+'">')
            if motor.ruta(r)=="Archivo":
                cuerpo += formulario("traslado","Escenario: trasladar serie P a Catastro")
        if estado=="SA":
            if not motor.tiene(r,"M5"):
                cuerpo += formulario("presentar","Mateo · Presentar P2")
            else:
                cuerpo += formulario("aprobar","Jefatura · Aprobar P2")+formulario("rechazar","Jefatura · Rechazar P2",'<input name="motivo" required placeholder="Motivo">')
        if estado=="S5":
            cuerpo += formulario("incorporar","Reintentar incorporación")
        if estado=="S7" and motor.tiene(r,"M7-pendiente"):
            cuerpo += formulario("mensaje","Reintentar WhatsApp")
        if estado in ("S3","S5","S6","S7"):
            cuerpo += formulario("respuesta","Entregar respuesta de "+motor.ruta(r),'<label>Canal <select name="canal"><option>correo</option><option>WhatsApp</option></select></label><label>Referencia <input name="solicitud" value="'+('M6' if motor.ruta(r)=='Catastro' else 'M1')+'"></label><label>Adjunto JSON (null para acuse) <textarea name="doc">'+escape(json.dumps(motor.requerido(r)))+'</textarea></label><label><input type="checkbox" name="fallo">Fallar incorporación</label>')
        if estado=="S6":
            cuerpo += '<p>Confirmación retenida hasta que Evaluación registre el ingreso.</p>'+formulario("receptor","Registrar en Evaluación",'<label>Referencia opcional <input name="ref"></label><label><input type="checkbox" name="perder">Perder acuse</label>')+formulario("consultar","Consultar registro receptor",'<label><input type="checkbox" name="fallo">Fallar entrega de WhatsApp</label>')
        cuerpo += "<h2>Memoria y línea de tiempo</h2>"+self.lista(motor.db.execute("select instante,estado,detalle from eventos where corrida=? order by n",(r,)))
        cuerpo += "<h2>Antecedentes del área</h2>"+self.lista(motor.antecedentes(r))
        cuerpo += "<h2>Mensajes y efectos</h2>"+self.lista(motor.db.execute("select clave,detalle from efectos where corrida=? order by rowid",(r,)))
        cuerpo += f'<a href="/evaluacion?r={r}">Registro receptor</a> · <a href="/elena?r={r}">Vista de Elena</a> · <a href="/">Nueva corrida</a>'
        self.pagina('<div class="laboratorio">'+cuerpo+'</div>', laboratorio=True)

    def lista(self, rows):
        return "<ul>"+"".join("<li>"+escape(" · ".join(map(str,row)))+"</li>" for row in rows)+"</ul>"

    def do_POST(self):
        origen=self.headers.get_all("Origin",[])
        if origen and (len(origen)!=1 or origen[0] not in origenes()):
            return self.pagina("Origen inválido",403)
        f = dict((k,v[0]) for k,v in parse_qs(self.rfile.read(int(self.headers["Content-Length"])).decode()).items())
        r = parse_qs(urlsplit(self.path).query).get("r",[""])[0]
        try:
            a=f["accion"]
            destino_pagina="/detalle"
            if a in ("guardar","continuar","validar"):
                area.guardar(motor,a,f)
                destino_pagina={"guardar":"/entrevista","continuar":"/fuentes","validar":"/practica"}[a]
            elif a in ("subsanar","devolver"):
                area.revisar(motor,r,a,f.get("motivo",""))
                destino_pagina="/plan"
            elif a=="nueva":
                indice = None
                if f.get("indice","").strip():
                    indice=json.loads(f["indice"])
                    if indice is None:
                        raise ValueError("El índice debe ser una lista.")
                r=motor.nueva(f.get("nota",NOTA),indice)
            elif a=="api":
                if not os.environ.get("CAUCE_GEMINI_KEY"):
                    raise ValueError("Lector por API sin configurar. Bloqueo abierto.")
                # HTTPServer procesa una petición por vez. Restaurar siempre el lector local.
                anterior=os.environ.get("CAUCE_LECTOR_LOCAL")
                os.environ["CAUCE_LECTOR_LOCAL"]=str(BASE.parents[1]/"herramientas"/"lector_api.py")
                try:
                    motor.procesar(r,"inferencia",pausa=True)
                except (OSError, ValueError, subprocess.SubprocessError):
                    raise ValueError("Lectura por API fallida. El bloqueo sigue abierto.") from None
                finally:
                    if anterior is None:
                        os.environ.pop("CAUCE_LECTOR_LOCAL",None)
                    else:
                        os.environ["CAUCE_LECTOR_LOCAL"]=anterior
            elif a in ("guiado","inferencia"):
                motor.procesar(r,a)
            elif a=="pausa":
                motor.procesar(r,"guiado",pausa=True)
            elif a=="traslado":
                motor.traslado(r)
            elif a=="despachar":
                motor.despachar(r,f["plan"])
            elif a in ("presentar","aprobar","rechazar"):
                if area.pendiente(motor,r):
                    raise ValueError("Pendiente de subsanación por Mateo")
                motor.decision(r,"Mateo" if a=="presentar" else "Jefatura",a,"P2",f.get("motivo",""))
            elif a=="incorporar":
                motor.reintentar_incorporacion(r)
            elif a=="mensaje":
                motor.reintentar_mensaje(r)
            elif a=="respuesta":
                doc=json.loads(f["doc"])
                if doc is not None and not isinstance(doc,dict):
                    raise ValueError("Use objeto JSON o null")
                destino=motor.ruta(r)
                canal=f.get("canal","correo")
                remitente=destino+"/alterno" if canal=="WhatsApp" else destino
                motor.respuesta(r,uuid.uuid4().hex,doc,remitente,f.get("solicitud","M1"),canal,fallo_incorporacion="fallo" in f)
            elif a=="receptor":
                motor.receptor(r,f.get("ref",""),"perder" in f)
            elif a=="consultar":
                motor.consultar(r,fallo_mensaje="fallo" in f)
            else:
                raise ValueError("Acción desconocida")
        except (ValueError, KeyError, OSError, subprocess.SubprocessError) as error:
            return self.pagina(escape(str(error)),400)
        self.send_response(303)
        self.send_header("Location",destino_pagina+"?r="+r)
        self.end_headers()


if __name__=="__main__":
    motor=Motor(Path("corridas"))
    origenes()
    HTTPServer(direccion(),Consola).serve_forever()
