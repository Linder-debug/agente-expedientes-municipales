"""Motor local de GD-026. Los efectos y sus evidencias sobreviven a la sesión."""
from .indice import validar, contrastar, guiada
import hashlib
import json
import sqlite3
import subprocess
import os
import uuid
from pathlib import Path

NOTA = "Pendiente incorporar al expediente el plano visado P-17, revisión 2."
INDICE = {"P-17": "VC-041", "P-18": "VC-041"}
EXIGIDO = {"predio": "VC-041", "plano": "P-17", "revision": 2, "visado": True}
MENSAJE = "Elena, tu solicitud GD-026 pasó a Evaluación documental. Gestión Documentaria incorporó el plano. Por ahora no necesitas enviar nada."


def interpretar(nota, planos):
    """Programa local autorizado: JSON por stdin/stdout, sin API ni secreto."""
    programa = os.environ.get("CAUCE_LECTOR_LOCAL")
    if not programa:
        raise ValueError("Inferencia real pendiente: falta CAUCE_LECTOR_LOCAL.")
    peticion = {"nota": nota, "indice": [p["id"] for p in planos], "planos": planos,
                "instruccion": "Extrae solo el requisito pendiente. Respeta negaciones. Devuelve JSON con accion (incorporar, ninguna o incierta), candidatos (lista de planos), revision (entero o null), visado (booleano o null), citas (fragmentos literales de la nota). Incluye todos los candidatos compatibles si es ambigua."}
    salida = subprocess.run([programa], input=json.dumps(peticion), text=True,
                            capture_output=True, timeout=60, check=True)
    return json.loads(salida.stdout)


class Motor:
    def __init__(self, carpeta):
        raiz = Path(carpeta)
        raiz.mkdir(parents=True, exist_ok=True)
        self.db = sqlite3.connect(raiz / "gestion.sqlite")
        self.db.row_factory = sqlite3.Row
        self.db.execute("attach database ? as evaluacion", (str(raiz / "evaluacion.sqlite"),))
        self.db.executescript("""
        create table if not exists corridas(id text primary key, estado text, nota text, regla text, lectura text);
        create table if not exists indice(corrida text, plano text, predio text, custodio text, primary key(corrida,plano));
        create table if not exists eventos(n integer primary key, corrida text, estado text, detalle text,
            instante text default current_timestamp);
        create table if not exists efectos(corrida text, clave text, detalle text, primary key(corrida,clave));
        create table if not exists evaluacion.movimientos(corrida text, accion text, expediente text,
            documento text, etapa text, referencia text, primary key(corrida,accion));
        """)

        with self.db:
            self.db.execute("begin immediate")
            columnas = {c[1] for c in self.db.execute("pragma table_info(indice)")}
            if "revision" not in columnas:
                self.db.execute("alter table indice add column revision integer not null default 2")
            if "visado" not in columnas:
                self.db.execute("alter table indice add column visado integer not null default 1")

    def planos(self, r):
        filas = self.db.execute("select plano as id,predio,custodio,revision,visado from indice where corrida=? order by rowid",(r,))
        return [dict(f,visado=bool(f["visado"])) for f in filas]

    def paso(self, r, estado, detalle):
        self.db.execute("update corridas set estado=? where id=?", (estado, r))
        self.db.execute("insert into eventos(corrida,estado,detalle) values(?,?,?)", (r, estado, detalle))

    def efecto(self, r, clave, detalle):
        self.db.execute("insert or ignore into efectos values(?,?,?)", (r, clave, detalle))

    def estado(self, r):
        fila = self.db.execute("select * from corridas where id=?", (r,)).fetchone()
        if fila is None:
            raise ValueError("Corrida desconocida")
        return fila

    def nueva(self, nota=NOTA, indice=None):
        planos = indice if indice is not None else [
            dict(id=c,predio=p,custodio="Archivo",revision=2,visado=True) for c,p in INDICE.items()]
        validar(planos)
        r = uuid.uuid4().hex
        with self.db:
            self.db.execute("insert into corridas values(?, 'S0', ?, 'R-04 v1 §2', '')", (r, nota))
            self.db.executemany("insert into indice(corrida,plano,predio,custodio,revision,visado) values(?,?,?,?,?,?)", [(r,p["id"],p["predio"].strip(),p["custodio"],p["revision"],p["visado"]) for p in planos])
            self.paso(r, "S0", "O-17 registrada en GD-026")
        return r

    def procesar(self, r, modo, pausa=False):
        fila = self.estado(r)
        if fila["estado"] != "S0":
            return
        planos = self.planos(r)
        if modo == "guiado":
            lectura = guiada(fila["nota"],planos)
        elif modo == "inferencia":
            lectura = interpretar(fila["nota"], planos)
        else:
            raise ValueError("Modo de lectura desconocido")
        contrastar(lectura, planos, fila["nota"])
        with self.db:
            self.db.execute("begin immediate")
            if self.estado(r)["estado"] != "S0":
                return
            self.db.execute("update corridas set lectura=? where id=?",
                            (json.dumps({"modo": modo, "resultado": lectura}, ensure_ascii=False), r))
            citas = lectura.get("citas")
            candidatos = lectura.get("candidatos")
            elegido = next((p for p in planos if candidatos == [p["id"]]), None)
            valido = (lectura.get("accion") == "incorporar" and elegido
                      and type(lectura.get("revision")) is int and lectura["revision"] == elegido["revision"]
                      and lectura.get("visado") is elegido["visado"]
                      and isinstance(citas, list) and citas and all(isinstance(c, str) and c.strip() and c in fila["nota"] for c in citas))
            if not valido:
                self.paso(r, "SX", "Revisión humana: requisito ausente, incierto o sin cita comprobable.")
                return
            codigo, custodio = elegido["id"], elegido["custodio"]
            self.paso(r, "S1", f"O-17 + I-08: {codigo} en {custodio}, pendiente de incorporar.")
            if custodio == "Catastro":
                self.paso(r, "SX", "Custodia inicial incompatible con la regla vigente R-04 v1.")
                return
            self.paso(r, "S2", "P1: solicitar a Archivo bajo R-04 v1 §2")
            if not pausa:
                self.enviar(r, "M1", self.solicitud(r, "Archivo"))

    def tiene(self, r, clave):
        return self.db.execute("select detalle from efectos where corrida=? and clave=?", (r, clave)).fetchone()

    def seleccionado(self,r):
        lectura = self.estado(r)["lectura"]
        if lectura:
            resultado = json.loads(lectura)["resultado"]
            for plano in self.planos(r):
                if resultado["accion"]=="incorporar" and resultado["candidatos"]==[plano["id"]]:
                    return plano
        return None

    def requerido(self,r):
        p=self.seleccionado(r)
        if not p:
            return {}
        return dict(predio=p["predio"],plano=p["id"],revision=p["revision"],visado=p["visado"])

    def solicitud(self,r,destino):
        p=self.requerido(r)
        return f"{destino}: remitan copia de {p['plano']}, revisión {p['revision']}, predio {p['predio']}, visado {'sí' if p['visado'] else 'no'}, para GD-026."

    def ruta(self, r):
        regla = self.estado(r)["regla"]
        fila = self.seleccionado(r)
        if fila and regla == "R-04 v1 §2" and fila["custodio"] == "Archivo":
            return "Archivo"
        if fila and regla == "R-04 v2 §2" and fila["custodio"] == "Catastro":
            return "Catastro"
        raise ValueError("Conflicto entre I-08 y R-04: revisar antes de actuar")

    def antecedentes(self,r):
        actual = self.estado(r)["regla"]
        filas = self.db.execute("""select c.id,c.regla,e.detalle from corridas c
            join eventos e on e.corrida=c.id
            where c.id<>? and c.estado='S7' and e.detalle like 'Bloqueo resuelto.%'
            order by e.n desc limit 10""",(r,))
        return [(f[0], f[1], "Histórico: regla anterior" if actual!=f[1] else "Revalidar regla", f[2]) for f in filas]

    def traslado(self, r):
        with self.db:
            self.db.execute("begin immediate")
            if self.estado(r)["estado"] != "S2" or self.ruta(r) != "Archivo":
                raise ValueError("El escenario requiere P1 preparado antes del envío")
            self.db.execute("update indice set custodio='Catastro' where corrida=? and (plano like 'P-%' or plano=?)", (r,self.seleccionado(r)["id"]))
            self.db.execute("update corridas set regla='R-04 v2 §2' where id=?", (r,))
            self.paso(r, "S2", "I-08 y R-04 v2 §2 vigentes: serie P trasladada a Catastro")

    def despachar(self, r, plan):
        with self.db:
            self.db.execute("begin immediate")
            if self.estado(r)["estado"] != "S2":
                raise ValueError("Plan fuera de estado")
            destino = self.ruta(r)
            if destino == "Catastro" and plan == "P1" and not self.tiene(r,"P1-retirado"):
                self.efecto(r,"P1-retirado","Archivo bajo v1; antecedente histórico sin vigencia")
                self.paso(r,"SA","R-04 v2 §2: serie P en Catastro. Mateo debe presentar P2.")
                return
            if (destino,plan) not in (("Archivo","P1"),("Catastro","P2")):
                raise ValueError("Plan obsoleto")
            self.enviar(r, "M1" if plan=="P1" else "M6",
                        self.solicitud(r,destino))

    def decision(self, r, rol, accion, plan, motivo=""):
        with self.db:
            self.db.execute("begin immediate")
            if (self.estado(r)["estado"] != "SA" or self.ruta(r) != "Catastro"
                    or plan != "P2" or not self.tiene(r,"P1-retirado")):
                raise ValueError("Plan o fuente sin vigencia")
            if accion=="presentar" and rol=="Mateo" and not self.tiene(r,"M5"):
                self.efecto(r,"M5","Mateo presentó P2 bajo R-04 v2 §2. "+self.solicitud(r,"Catastro"))
                self.paso(r,"SA","P2 presentado. Pendiente de Jefatura.")
                return
            if rol!="Jefatura" or not self.tiene(r,"M5"):
                raise ValueError("Requiere presentación de Mateo y decisión de Jefatura")
            if accion=="aprobar":
                self.efecto(r,"P2-aprobado","Jefatura autorizó P2 bajo R-04 v2 §2. "+self.solicitud(r,"Catastro"))
                self.paso(r,"S2","P2 aprobado por Jefatura, listo para ejecutar")
            elif accion=="rechazar" and motivo.strip():
                self.paso(r,"SX","Jefatura rechazó P2: "+motivo.strip())
            else:
                raise ValueError("Acción inválida o motivo ausente")

    def enviar(self, r, clave, detalle):
        destino = self.ruta(r)
        if destino=="Catastro" and not self.tiene(r,"P2-aprobado"):
            raise ValueError("Falta aprobación vigente de Jefatura")
        self.efecto(r, clave, detalle)
        self.paso(r, "S3", "Esperando al custodio "+destino)

    def respuesta(self, r, evento, doc, remitente="Archivo", solicitud="M1", canal="correo", fallo_incorporacion=False):
        with self.db:
            self.db.execute("begin immediate")
            destino = self.ruta(r)
            inicial = "M6" if destino=="Catastro" else "M1"
            vinculo = (solicitud in (inicial,"M3") or solicitud.startswith("correccion/"))
            habilitado = (remitente == destino and canal=="correo") or (remitente == destino+"/alterno" and canal=="WhatsApp")
            estado = self.estado(r)["estado"]
            evidencia = json.dumps(dict(canal=canal, remitente=remitente, solicitud=solicitud, documento=doc),sort_keys=True)
            clave = "entrada/"+canal+"/"+evento
            if self.tiene(r,clave):
                return
            if not vinculo or not habilitado or not self.tiene(r,solicitud):
                self.efecto(r,"sin-vincular/"+canal+"/"+evento,evidencia)
                return
            self.efecto(r,clave,evidencia)
            if estado!="S3":
                return
            contenido = json.dumps(doc, sort_keys=True)
            huella = hashlib.sha256((solicitud+contenido).encode()).hexdigest()
            if self.tiene(r,"procesada/"+huella):
                return
            self.efecto(r,"procesada/"+huella,"C-02")
            campos = doc or {}
            errores = [f"{k}: se requiere {v}, llegó {campos.get(k)}" for k,v in self.requerido(r).items()
                       if type(campos.get(k)) is not type(v) or campos.get(k) != v]
            if errores:
                motivo = ", ".join(errores)
                self.paso(r, "S4", "C-02: " + motivo)
                primera = not self.db.execute("select 1 from efectos where corrida=? and clave='M3'", (r,)).fetchone()
                self.enviar(r, "M3" if primera else "correccion/"+evento,
                            destino+", corrijan el adjunto de GD-026. " + motivo)
                return
            self.paso(r, "S5", "C-02: predio, plano, revisión y visado correctos. Incorporación pendiente.")
            self.efecto(r,"validado",contenido)
            if fallo_incorporacion:
                self.paso(r,"S5","Fallo de incorporación. Reintento pendiente.")
                return
            self._incorporar(r)

    def _incorporar(self,r):
        self.efecto(r,"DOC-2",self.tiene(r,"validado")[0])
        self.paso(r,"S5","Incorporación confirmada: GD-026 / DOC-2")
        self.efecto(r,"A-03","Solicitado ingreso en Evaluación documental")
        self.paso(r,"S6","Esperando confirmación independiente de Evaluación")

    def reintentar_incorporacion(self,r):
        with self.db:
            self.db.execute("begin immediate")
            if self.estado(r)["estado"]=="S5" and self.tiene(r,"validado"):
                self._incorporar(r)

    def receptor(self, r, referencia="", perder_acuse=False):
        with self.db:
            self.db.execute("begin immediate")
            if self.estado(r)["estado"] != "S6":
                return
            ref = referencia.strip() or "MOV-"+uuid.uuid4().hex[:10]
            self.db.execute("insert or ignore into evaluacion.movimientos values(?,?,?,?,?,?)",
                            (r, "A-03", "GD-026", "DOC-2", "Evaluación documental", ref))
        if not perder_acuse:
            self.consultar(r)

    def consultar(self, r, fallo_mensaje=False):
        with self.db:
            self.db.execute("begin immediate")
            if self.estado(r)["estado"] != "S6":
                return
            mov = self.db.execute("""select referencia from evaluacion.movimientos where corrida=?
                and accion='A-03' and expediente='GD-026' and documento='DOC-2' and etapa='Evaluación documental'""",(r,)).fetchone()
            doc = self.db.execute("select 1 from efectos where corrida=? and clave='DOC-2'", (r,)).fetchone()
            if mov and doc:
                self.paso(r, "S7", "Bloqueo resuelto. Evaluación acreditó "+mov[0])
                if fallo_mensaje:
                    self.efecto(r,"M7-pendiente","Fallo de entrega del WhatsApp simulado")
                else:
                    self.efecto(r, "M7", MENSAJE)

    def reintentar_mensaje(self,r):
        with self.db:
            self.db.execute("begin immediate")
            if self.estado(r)["estado"]=="S7" and self.tiene(r,"M7-pendiente"):
                self.efecto(r,"M7",MENSAJE)
                self.db.execute("delete from efectos where corrida=? and clave='M7-pendiente'",(r,))
                self.paso(r,"S7","WhatsApp entregado tras reintento")

    def ciudadana(self, r):
        return MENSAJE if self.estado(r)["estado"] == "S7" else "GD-026 está en Gestión Documentaria. Por ahora no necesitas enviar nada."
