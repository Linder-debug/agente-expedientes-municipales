#!/usr/bin/env python3
"""Lector GGUF opcional de GD-026. Un llamado local por nota."""
import json
import os
import re
import sys
from pathlib import Path

ACCIONES = ["incorporar", "ninguna", "incierta"]
PROMPT = """Lee las cláusulas numeradas y decide qué obligación está vigente.
Devuelve accion, evidencia, documento, revision y visado.
evidencia lista números de cláusulas que justifican la acción, incluida la negación.
documento lista números de cláusulas que identifican el plano vigente.
Usa ninguna si no queda obligación, incierta si faltan datos para identificar
el plano e incorporar si hay una obligación y un documento inequívoco.
Revisión o visado sin evidencia: null. Los siguientes ejemplos son sintéticos.
1. Se canceló el pedido del plano K-44.
Salida: ninguna, evidencia [1], documento [], revision null, visado null.
1. Se descartó el plano K-44.
2. Falta anexar la tercera revisión visada del plano K-81.
Salida: incorporar, evidencia [2], documento [2], revision 3, visado true.
1. Se requiere incorporar un plano visado.
2. Falta determinar cuál de los dos planos corresponde.
Salida: incierta, evidencia [1,2], documento [], revision null, visado true."""


def seleccionar(ids, clausulas):
    if not isinstance(ids, list) or any(
        type(i) is not int or not 1 <= i <= len(clausulas) for i in ids
    ):
        raise ValueError("Referencia de cláusula inválida")
    return sorted(set(ids))


def interpretar(modelo, peticion):
    nota, indice = peticion["nota"], peticion["indice"]
    if not isinstance(nota, str) or not isinstance(indice, list) or not all(
        isinstance(c, str) and c.strip() for c in indice
    ):
        raise ValueError("Petición inválida")
    clausulas = [s.strip() for s in re.split(r"[;\r\n]+|(?<=[.!?])\s+", nota) if s.strip()]
    if not clausulas:
        raise ValueError("Nota vacía")
    ids = {"type": "integer", "enum": list(range(1, len(clausulas) + 1))}
    campos = {
        "accion": {"type": "string", "enum": ACCIONES},
        "evidencia": {"type": "array", "items": ids, "minItems": 1},
        "documento": {"type": "array", "items": ids},
        "revision": {"anyOf": [{"type": "integer"}, {"type": "null"}]},
        "visado": {"anyOf": [{"type": "boolean"}, {"type": "null"}]},
    }
    esquema = {"type": "object", "properties": campos, "required": list(campos),
               "additionalProperties": False}
    numeradas = [{"id": i, "texto": s} for i, s in enumerate(clausulas, 1)]
    contexto = {"clausulas":numeradas,"indice":peticion["planos"]} if "planos" in peticion else numeradas
    salida = modelo.create_chat_completion(
        messages=[{"role": "system", "content": PROMPT},
                  {"role": "user", "content": json.dumps(contexto, ensure_ascii=False)}],
        response_format={"type": "json_object", "schema": esquema},
        temperature=0, max_tokens=160)
    opcion = salida["choices"][0]
    if opcion["finish_reason"] != "stop":
        raise ValueError("Inferencia incompleta")
    datos = json.loads(opcion["message"]["content"])
    if not isinstance(datos, dict) or datos.keys() != campos.keys():
        raise ValueError("Campos inválidos")
    accion, revision, visado = datos["accion"], datos["revision"], datos["visado"]
    if accion not in ACCIONES or type(revision) not in (int, type(None)) or type(visado) not in (bool, type(None)):
        raise ValueError("Valor de lectura inválido")
    evidencia = seleccionar(datos["evidencia"], clausulas)
    documento = seleccionar(datos["documento"], clausulas)
    if not evidencia:
        raise ValueError("Falta evidencia")
    citas = [clausulas[i-1] for i in sorted(set(evidencia + documento))]
    texto = "\n".join(clausulas[i-1] for i in documento)
    candidatos = [c for c in dict.fromkeys(indice)
                  if re.search(r"(?<![\w-])" + re.escape(c) + r"(?![\w-])", texto, re.I)]
    if accion == "ninguna":
        candidatos, revision, visado = [], None, None
    elif len(candidatos) != 1:
        accion = "incierta"
        if not candidatos:
            # El índice que entrega GD-026 está acotado al mismo predio.
            candidatos = list(dict.fromkeys(indice))
    return dict(accion=accion, candidatos=candidatos, revision=revision, visado=visado, citas=citas)


def main():
    from llama_cpp import Llama
    ruta = Path(os.environ["CAUCE_GGUF"]).resolve(strict=True)
    if not ruta.is_file():
        raise ValueError("Se requiere un GGUF local")
    modelo = Llama(model_path=str(ruta), n_threads=2, n_ctx=1024, n_batch=64,
                   n_gpu_layers=0, verbose=False)
    json.dump(interpretar(modelo, json.load(sys.stdin)), sys.stdout, ensure_ascii=False)


if __name__ == "__main__":
    main()
