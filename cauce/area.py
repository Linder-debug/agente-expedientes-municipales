"""Configuración descriptiva del área y revisión de subsanaciones en la consola."""
from contextlib import closing
from html import escape
import json
from tempfile import TemporaryDirectory

from .motor import EXIGIDO, Motor, NOTA

CAMPOS = ("Gestión Documentaria", "Copia de plano de su predio (GD-026)",
          "Mateo · Gestión Documentaria", "Jefatura de Gestión Documentaria",
          NOTA, "Documento correcto, incorporación confirmada y movimiento acreditado por Evaluación.")


def preparar(m):
    m.db.execute("create table if not exists area_ui(id integer primary key, campos text, validada integer)")
    m.db.execute("create table if not exists revision_ui(n integer primary key, corrida text, accion text, motivo text)")


def configuracion(m):
    preparar(m)
    row = m.db.execute("select campos,validada from area_ui where id=1").fetchone()
    return (json.loads(row[0]), row[1]) if row else (CAMPOS, 0)


def practicar():
    with TemporaryDirectory() as d:
        motor = Motor(d)
        with closing(motor.db):
            r = motor.nueva()
            motor.procesar(r, "guiado")
            permitido = bool(motor.tiene(r, "M1"))
            motor.respuesta(r, "practica", dict(EXIGIDO, revision=1))
            insuficiente = motor.estado(r)["estado"] == "S3" and not motor.tiene(r, "DOC-2") and bool(motor.db.execute("select 1 from eventos where corrida=? and estado='S4'", (r,)).fetchone())
            c = motor.nueva()
            motor.procesar(c, "guiado", pausa=True)
            motor.traslado(c)
            motor.despachar(c, "P1")
            retenido = motor.estado(c)["estado"] == "SA" and not motor.tiene(c, "M1")
            return permitido, retenido, insuficiente


def guardar(m, accion, f):
    campos, validada = configuracion(m)
    if accion == "validar":
        if not all(practicar()) or not all(campos):
            raise ValueError("Completa la entrevista y comprueba los tres casos.")
        validada = 1
    else:
        campos = [f.get("campo"+str(i), "").strip() for i in range(6)]
        if accion == "continuar" and not all(campos):
            raise ValueError("Completa los seis campos para continuar.")
        validada = 0
    with m.db:
        m.db.execute("insert or replace into area_ui values(1,?,?)", (json.dumps(campos), validada))


def revisiones(m,r):
    preparar(m)
    return m.db.execute("select accion,motivo from revision_ui where corrida=? order by n",(r,)).fetchall()


def pendiente(m,r):
    filas = revisiones(m,r)
    return bool(filas and filas[-1][0]=="devolver")


def revisar(m,r,accion,motivo):
    if m.estado(r)["estado"]!="SA" or not m.tiene(r,"M5") or not motivo.strip():
        raise ValueError("Se requiere P2 presentado y un motivo.")
    with m.db:
        if pendiente(m,r) != (accion=="subsanar"):
            raise ValueError("La revisión ya cambió.")
        m.db.execute("insert into revision_ui(corrida,accion,motivo) values(?,?,?)",(r,accion,motivo.strip()))


def pantalla(m,r,path,datos,plantilla):
    campos,validada = configuracion(m)
    datos.update(rid=escape(r),estado_area="Configuración validada" if validada else "Configuración en borrador")
    datos.update({"campo"+str(i):escape(v) for i,v in enumerate(campos)})
    if path=="/entrevista":
        return plantilla("6",datos)
    if path=="/practica":
        for i,ok in enumerate(practicar()):
            datos["prueba"+str(i)]="Comprobado en práctica" if ok else "Revisar"
        return plantilla("8",datos)
    fila=m.estado(r) if r else None
    custodio=", ".join(sorted({p["custodio"] for p in m.planos(r)})) if r else "Archivo"
    regla=fila["regla"] if r else "R-04 v1 §2"
    planos=m.planos(r) if r else []
    referencias=", ".join(p["id"] for p in planos) if planos else "P-17, P-18"
    autorizado="Preautorizada" if custodio=="Archivo" and regla=="R-04 v1 §2" else "Comprobar custodia y autorización"
    rows=[("I-08",custodio,"Vigente","Ubicación","Localizar "+referencias,"Consultable"),
          (regla,"Gestión Documentaria","Vigente","1","Solicitar a "+custodio,autorizado),
          ("A-03","Evaluación documental","Vigente","2","Registrar avance","Exige incorporación")]
    datos["fuentes"]="".join("<tr>"+"".join("<td>"+escape(x)+"</td>" for x in row)+"</tr>" for row in rows)
    return plantilla("7",datos)
