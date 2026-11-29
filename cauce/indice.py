"""Validación del catálogo de cada expediente y contraste con evidencia literal."""
import re

FORMATO = re.compile(r"[A-Z][A-Z0-9]{0,15}(?:-[A-Z0-9]{1,16})+")
CAMPOS = {"id", "predio", "custodio", "revision", "visado"}


def validar(planos):
    if not isinstance(planos, list) or not 1 <= len(planos) <= 50:
        raise ValueError("El índice requiere entre 1 y 50 planos.")
    vistos = set()
    for plano in planos:
        if not isinstance(plano, dict) or plano.keys() != CAMPOS:
            raise ValueError("Cada plano requiere id, predio, custodio, revision y visado.")
        codigo = plano["id"]
        if not isinstance(codigo,str) or len(codigo)>64 or not FORMATO.fullmatch(codigo) or codigo in vistos:
            raise ValueError("Identificador de plano inválido o repetido.")
        if not isinstance(plano["predio"],str) or not plano["predio"].strip():
            raise ValueError("El predio es obligatorio.")
        if plano["custodio"] not in ("Archivo","Catastro"):
            raise ValueError("Custodio desconocido.")
        if type(plano["revision"]) is not int or not 1 <= plano["revision"] < 2**63:
            raise ValueError("La revisión debe ser un entero positivo válido.")
        if type(plano["visado"]) is not bool:
            raise ValueError("Visado requiere un booleano.")
        vistos.add(codigo)


def mencionado(valor, texto):
    return re.search(r"(?<![\w-])"+re.escape(valor)+r"(?![\w-])", texto, re.I) is not None


def guiada(nota, planos):
    patron = r"Pendiente incorporar al expediente el plano (visado|sin visar) (.+?), revisión ([1-9][0-9]*)\."
    coincidencia = re.fullmatch(patron,nota)
    if not coincidencia:
        raise ValueError("La lectura guiada requiere la plantilla de observación.")
    objeto = coincidencia.group(2)
    ids = [p["id"] for p in planos if mencionado(p["id"], objeto)]
    return dict(accion="incorporar" if len(ids)==1 else "incierta", candidatos=ids,
                revision=int(coincidencia.group(3)), visado=coincidencia.group(1)=="visado", citas=[nota])


def contrastar(lectura, planos, nota):
    if lectura.get("accion") not in ("incorporar","incierta"):
        return
    citas = lectura.get("citas")
    if not isinstance(citas,list) or not citas or not all(isinstance(c,str) and c.strip() and c in nota for c in citas):
        return
    texto = "\n".join(citas)
    explicitos = {p["id"] for p in planos if mencionado(p["id"],texto)}
    predios = {p["predio"] for p in planos if mencionado(p["predio"],nota)}
    posibles = [p["id"] for p in planos
                if (not explicitos or p["id"] in explicitos)
                and (not predios or p["predio"] in predios)
                and lectura.get("revision") in (None,p["revision"])
                and lectura.get("visado") in (None,p["visado"])]
    if len(posibles)!=1 or lectura.get("accion")=="incierta" or lectura.get("candidatos")!=posibles or not explicitos:
        lectura.update(accion="incierta", candidatos=posibles)
