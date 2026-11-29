#!/usr/bin/env python3
"""Adaptador de generateContent para el protocolo de cláusulas numeradas."""
import json
import os
import re
import sys
import time
from urllib.error import HTTPError, URLError
from urllib.request import HTTPRedirectHandler, Request, build_opener

if __package__:
    from .lector_clausulas import interpretar
else:
    from lector_clausulas import interpretar

MODELO = "gemini-3.5-flash-lite"
AVISO = "En el nivel gratuito Google puede usar el contenido enviado. Usa solo datos ficticios."
ERROR = "Lectura por API fallida. El bloqueo sigue abierto."


def modelo_configurado():
    nombre = os.environ.get("CAUCE_GEMINI_MODEL", MODELO)
    clave = os.environ.get("CAUCE_GEMINI_KEY")
    if not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9._-]{0,100}", nombre) or (clave and clave in nombre):
        raise ValueError("Configuración de modelo inválida")
    return nombre


class SinRedireccion(HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


def transporte(peticion):
    with build_opener(SinRedireccion()).open(peticion, timeout=8) as respuesta:
        if respuesta.status != 200:
            raise ValueError(ERROR)
        return respuesta.read(262145)


def json_estricto(texto):
    def objeto(pares):
        resultado = dict(pares)
        if len(resultado) != len(pares):
            raise ValueError(ERROR)
        return resultado

    def constante_invalida(valor):
        raise ValueError(ERROR)

    return json.loads(texto, object_pairs_hook=objeto, parse_constant=constante_invalida)


class Gemini:
    def __init__(self, enviar=transporte, esperar=time.sleep):
        self.enviar = enviar
        self.esperar = esperar

    def create_chat_completion(self, *, messages, response_format, **opciones):
        clave = os.environ.get("CAUCE_GEMINI_KEY")
        if not clave:
            raise ValueError("Lector por API sin configurar")
        modelo = modelo_configurado()
        cuerpo = {
            "systemInstruction": {"parts": [{"text": messages[0]["content"]}]},
            "contents": [{"role": "user", "parts": [{"text": messages[1]["content"]}]}],
            "generationConfig": {"responseMimeType": "application/json",
                                 "responseJsonSchema": response_format["schema"]},
        }
        url = "https://generativelanguage.googleapis.com/v1beta/models/"+modelo+":generateContent"
        peticion = Request(url, data=json.dumps(cuerpo).encode(), method="POST",
                           headers={"Content-Type": "application/json"})
        peticion.add_unredirected_header("x-goog-api-key", clave)
        pausa = 4
        for intento in range(3):
            self.esperar(pausa)
            try:
                raw = self.enviar(peticion)
                break
            except HTTPError as exc:
                if exc.code != 429 or intento == 2:
                    raise ValueError(ERROR) from None
                demora = exc.headers.get("Retry-After") if exc.headers else None
                if demora and (not demora.isascii() or not demora.isdigit() or len(demora)>2 or int(demora)>12):
                    raise ValueError(ERROR) from None
                pausa = max(4*(intento+1), int(demora or 0))
            except (OSError, URLError):
                raise ValueError(ERROR) from None
        if len(raw)>262144:
            raise ValueError(ERROR)
        respuesta = json_estricto(raw)
        if respuesta.get("promptFeedback", {}).get("blockReason"):
            raise ValueError(ERROR)
        candidato, = respuesta["candidates"]
        if candidato.get("finishReason") != "STOP" or any(
                nivel.get("blocked") for nivel in candidato.get("safetyRatings", [])):
            raise ValueError(ERROR)
        partes = candidato["content"]["parts"]
        texto = "".join(p["text"] for p in partes if not p.get("thought"))
        json_estricto(texto)  # Rechazar campos duplicados antes del validador compartido.
        return {"choices": [{"finish_reason":"stop","message":{"content":texto}}]}


def leer(peticion, modelo=None):
    try:
        return interpretar(modelo or Gemini(), peticion)
    except Exception:
        # Ningún cuerpo, cabecera ni diagnóstico remoto llega a stdout/stderr.
        raise ValueError(ERROR) from None


def main():
    try:
        resultado = leer(json.load(sys.stdin))
        json.dump(resultado, sys.stdout, ensure_ascii=False)
    except Exception:
        print(ERROR, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
