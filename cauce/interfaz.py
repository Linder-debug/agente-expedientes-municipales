"""Proyección de la corrida sobre las plantillas de Stitch. Solo lecturas."""
from html import escape
import json
import os
from herramientas.lector_api import AVISO, modelo_configurado
from pathlib import Path
import re
from urllib.parse import urlencode
from . import area
from .motor import NOTA

BASE = Path(__file__).with_name("stitch")
NOMBRES = {"/":"Bandeja de expedientes","/detalle":"Detalle GD-026","/mensajes":"Mensajes",
           "/comprobacion":"Comprobación","/escenario":"Escenario","/plan":"Plan y autorización",
           "/elena":"Vista ciudadana","/evaluacion":"Registro receptor","/laboratorio":"Consola técnica"}
ESTADOS = dict(S0="Observación registrada",S1="Bloqueo detectado",S2="Plan listo",
               S3="Espera interna",S4="Respuesta insuficiente",S5="Incorporación pendiente",
               S6="Avance pendiente",S7="En evaluación",SA="Autorización pendiente",SX="Revisión humana")


def url(path,r,**args):
    return path+"?"+escape(urlencode(dict(r=r,**args)))


def accion(r, codigo, texto, campos="", **datos):
    ocultos="".join(f'<input type="hidden" name="{escape(k)}" value="{escape(str(v))}">' for k,v in dict(accion=codigo,**datos).items())
    clase = ' class="accion-tactil"' if codigo == "nueva" or (codigo == "despachar" and datos.get("plan") == "P1") else ""
    return f'<form{clase} method="post" action="{url("/",r)}">{ocultos}{campos}<button>{escape(texto)}</button></form>'


def controles_lector(boton):
    controles = boton("pausa", "Preparar plan · lectura guiada simulada")
    if os.environ.get("CAUCE_LECTOR_LOCAL"):
        controles += boton("inferencia", "Procesar con lector local")
    if os.environ.get("CAUCE_GEMINI_KEY"):
        try:
            modelo = modelo_configurado()
        except ValueError:
            return controles + "<p>Configuración del modelo inválida.</p>"
        controles += "<p>" + AVISO + "</p>" + boton("api", "Procesar con lector por API · " + modelo)
    return controles


def plantilla(numero, datos):
    html=(BASE/(numero+".html")).read_text()
    return re.sub(r"@@(\w+)@@",lambda m:datos[m[1]],html)


def vista(m,r,path,args):
    bandeja=path=="/"
    fila=m.estado(r) if r else None
    estado=fila["estado"] if fila else ""
    def link(p, texto=None, **params):
        current=' aria-current="page"' if p==path else ''
        return f'<a{current} href="{url(p,r,**params)}">{escape(texto or NOMBRES[p])}</a>'
    nav="".join(link(p) for p in list(NOMBRES)[:5] if r or p=="/")
    datos=dict(nav=nav,links="".join(link(p) for p in list(NOMBRES)[5:] if r),detailurl=url("/detalle",r))
    datos["links"] += " " + link("/entrevista","Configurar área") + (" " + link("/memoria","Memoria del área") if r else "")
    if path in ("/entrevista","/fuentes","/practica"):
        return area.pantalla(m,r,path,datos,plantilla)
    if bandeja:
        filas=m.db.execute("select id,estado from corridas order by rowid desc").fetchall()
        grupos=[("Aprobación",("SA",)),("Espera interna",("S3","S4")),("Espera ciudadana",()),("Avance pendiente",("S5","S6"))]
        for i,(_,ss) in enumerate(grupos):
            datos["count"+str(i)]=str(sum(f["estado"] in ss for f in filas))
        filtro=args.get("filtro",["Todos"])[0]
        grupos=[("Todos",tuple(ESTADOS))]+grupos
        visibles=[f for f in filas if f["estado"] in dict(grupos).get(filtro,())]
        datos.update(status=f"{len(filas)} corridas en práctica",filters=" ".join(link("/",g,filtro=g) for g,_ in grupos)+accion("","nueva","Crear corrida",campos='<label>O-17 <input name="nota" value="'+escape(NOTA)+'"></label>'),
                     rows="".join(f'<tr><td><a href="{url("/detalle",f["id"])}">GD-026 · {escape(f["id"][:8])}</a></td><td>{"Evaluación documental" if f["estado"]=="S7" else "Gestión Documentaria"}</td><td>{ESTADOS[f["estado"]]}</td><td>{responsable(m,f["id"],f["estado"])}</td><td>{escape(m.db.execute("select detalle from eventos where corrida=? order by n desc limit 1",(f["id"],)).fetchone()[0])}</td></tr>' for f in visibles) or '<tr><td colspan="5">Sin corridas en este filtro.</td></tr>')
        datos["rows"] += '<tr><th colspan="5">Ejemplos ficticios de Stitch · solo ilustrativos, excluidos de contadores</th></tr>' + "".join("<tr><td>"+codigo+"</td><td colspan='4'>"+situacion+" · ejemplo ficticio</td></tr>" for codigo,situacion in (("GD-031","Espera interna"),("GD-019","Espera ciudadana"),("GD-044","Avance pendiente")) if filtro in ("Todos",situacion))
        return plantilla("1",datos)
    eventos=m.db.execute("select estado,detalle from eventos where corrida=? order by n",(r,)).fetchall()
    efectos={row[0]:row[1] for row in m.db.execute("select clave,detalle from efectos where corrida=? order by rowid",(r,))}
    destino=(m.ruta(r) if estado not in ("S0","SX") else "pendiente de comprobar")
    mov=m.db.execute("select referencia from evaluacion.movimientos where corrida=? and expediente='GD-026' and documento='DOC-2' and accion='A-03' and etapa='Evaluación documental'",(r,)).fetchone()
    movimiento=escape(mov[0]) if mov and estado=="S7" else "sin confirmación"
    datos.update(status=ESTADOS[estado],movement=movimiento,public="Tu solicitud está en gestión interna.")
    def boton(codigo,texto,**kwargs):
        return accion(r,codigo,texto,**kwargs)
    requerido=m.requerido(r)
    if path=="/memoria":
        historial=lambda estados: " · ".join(e[1] for e in eventos if e[0] in estados)
        valores=(fila["nota"],"Fuente actual: "+fila["regla"]+" · Custodio: "+destino, historial(("S2","SA","SX")) or "Sin decisión registrada",historial(("S4",)) or "Sin rechazo registrado")
        datos.update({"dato"+str(i):escape(v) for i,v in enumerate(valores)})
        datos.update(responsable=escape(responsable(m,r,estado)),estado_memoria=ESTADOS[estado],mov=movimiento,prueba_mov="Avance acreditado" if estado=="S7" else "Avance pendiente")
        return plantilla("9",datos)
    if path=="/elena":
        return plantilla("5b" if estado=="S7" else "5",datos)
    plan="P2" if "P2-aprobado" in efectos else "P1"
    operacion=link("/escenario","Abrir controles del escenario")
    if estado=="S0":
        operacion=controles_lector(boton)
    elif estado=="S2":
        operacion=boton("despachar","Ejecutar "+plan,plan=plan)
    elif estado=="SA":
        operacion=link("/plan")
    if path in ("/plan","/jefatura") and "P1-retirado" in efectos:
        presentado="M5" in efectos
        jefatura=path=="/jefatura" or args.get("rol",["Mateo"])[0]=="Jefatura"
        decision=link("/detalle")
        if estado=="SA":
            if not presentado:decision=boton("presentar","Mateo · Solicitar visto bueno")
            elif area.pendiente(m,r):
                decision="Pendiente de subsanación por Mateo" if jefatura else boton("subsanar","Subsanar y volver a presentar",campos='<input required name="motivo" placeholder="Respuesta al motivo">')
            elif not jefatura:decision=link("/jefatura","Abrir vista simulada de Jefatura")
            else:decision=boton("aprobar","Aprobar P2")+boton("rechazar","Rechazar P2",campos='<input required name="motivo" placeholder="Motivo">')
            if presentado and jefatura and not area.pendiente(m,r):
                decision+=boton("devolver","Devolver para subsanar",campos='<input required name="motivo" placeholder="Motivo de devolución">')
        elif estado=="S2":decision=operacion
        for revision,motivo in area.revisiones(m,r):
            decision+="<p>"+escape(revision+" · "+motivo)+"</p>"
        datos.update(archivo_envios=str(int("M1" in efectos)),authstatus=escape(eventos[-1][1]),decision=decision)
        pagina=plantilla("11",datos).replace("Vista de Jefatura: aprobar, rechazar o devolver con motivo","Decisión sobre el plan vigente")
        pagina=pagina.replace("P-17, revisión 2",escape(str(requerido.get("plano","—")))+", revisión "+str(requerido.get("revision","—")))
        if jefatura:pagina=pagina.replace("Plan retirado por cambio de fuente","Jefatura · Revisión de P2").replace(">M</div>",">J</div>").replace(">Mateo<",">Jefatura<").replace(">Gestión Documentaria<",">Autoridad simulada<")
        return pagina
    if path in ("/detalle","/plan"):
        tarjetas=[fila["nota"],"Diagnóstico pendiente" if estado in ("S0","SX") else "I-08 · "+requerido["plano"]+" bajo custodia de "+destino,responsable(m,r,estado),ESTADOS[estado],"Evaluación documental" if estado=="S7" else "Gestión Documentaria"]
        datos.update({"card"+str(i):escape(v) for i,v in enumerate(tarjetas)})
        datos.update(timeline="<h2>Línea de tiempo</h2><ol>"+"".join(f"<li>{escape(e[0])} · {escape(e[1])}</li>" for e in eventos)+"</ol>",
                     plan="<h2>Plan y autorización</h2><p>"+escape(fila["regla"])+" · "+escape(destino)+"</p>"+operacion)
        return plantilla("2",datos)
    if path=="/mensajes":
        grupos={"Correo":[],"WhatsApp":[]}
        for clave,detalle in efectos.items():
            if clave.startswith(("entrada/","sin-vincular/")):
                info=json.loads(detalle)
                canal="WhatsApp" if info["canal"]=="WhatsApp" else "Correo"
                grupos[canal].append((info["remitente"],clave.split("/")[0]+" · "+info["solicitud"]+" · "+json.dumps(info["documento"],ensure_ascii=False)))
            elif clave in ("M1","M3","M6","M7","M7-pendiente") or clave.startswith("correccion/"):
                grupos["WhatsApp" if clave.startswith("M7") else "Correo"].append((clave,detalle))
        canal=args.get("canal",["Correo"])[0]
        mensajes=grupos.get(canal,[])
        try: sel=int(args.get("mensaje",["0"])[0])
        except ValueError:sel=0
        contenido=escape(mensajes[sel][1]) if 0<=sel<len(mensajes) else "Sin mensaje seleccionado."
        datos["messages"]="<nav>"+" ".join(link(path,f"{c} ({len(ms)})",canal=c) for c,ms in grupos.items())+'</nav><div class="cols"><section class="card">'+"<hr>".join(link(path,n,canal=canal,mensaje=i) for i,(n,_) in enumerate(mensajes))+'</section><article class="card"><h2>'+escape(canal)+'</h2><p>'+contenido+'</p></article></div>'
        return plantilla("3",datos)
    if path=="/comprobacion":
        variante="4b" if estado=="S7" else "4c" if estado in ("S5","S6") else "4"
        recepciones=[json.loads(v)["documento"] for k,v in efectos.items() if k.startswith("entrada/")]
        doc=json.loads(efectos["validado"]) if "validado" in efectos else (recepciones[-1] if recepciones else {}) or {}
        etiquetas={"predio":"Predio","plano":"Plano","revision":"Revisión","visado":"Visado"}
        def valor(v):
            return ("Sí" if v else "No") if type(v) is bool else escape(str(v))
        datos["checks"]='<h2>Requisito vs. valor recibido</h2><table><tr><th>Campo</th><th>Requerido</th><th>Recibido</th></tr>'+"".join(f'<tr><td>{etiquetas[k]}</td><td>{valor(v)}</td><td>{valor(doc.get(k,"—"))}</td></tr>' for k,v in ((k,requerido.get(k,"—")) for k in etiquetas))+'</table>'
        datos["proof"]="<p>"+escape(eventos[-1][1])+"</p><p>Incorporación: "+("confirmada" if "DOC-2" in efectos else "pendiente")+"</p>"+"<p>Movimiento de Evaluación: "+movimiento+"</p>"+link("/evaluacion","Consultar bandeja receptora")
        if estado=="S6":datos["proof"]+=boton("consultar","Reintentar consulta")
        if estado=="S5":datos["proof"]+=boton("incorporar","Reintentar incorporación")
        return plantilla(variante,datos).replace("Variante A: Respuesta insuficiente","Respuesta insuficiente" if any(e[0]=="S4" for e in eventos) else "Esperando documento").replace("Variante C: Fallo del destino","Avance pendiente de confirmación")
    if path=="/escenario":
        referencia="M6" if destino=="Catastro" else "M1"
        controles=[boton("nueva","Reiniciar copia"),boton("traslado","Cambiar custodia") if estado=="S2" and destino=="Archivo" else link("/detalle","Ver plan vigente")]
        for rev in (max(0,requerido.get("revision",2)-1),requerido.get("revision",2)):
            controles.append(boton("respuesta","Entregar revisión "+str(rev),doc=json.dumps(dict(requerido,revision=rev)),solicitud=referencia) if estado=="S3" else "Disponible en espera interna")
        controles.append(boton("consultar","Consultar con confirmación retenida") if estado=="S6" and not mov else "Disponible antes del registro en destino")
        notas=["Crea otra corrida y conserva su historial.","Aplicar R-04 v2 antes del despacho de P1.","Entregar una revisión anterior.","Entregar el plano requerido. El avance se comprueba aparte.","Con el destino vacío, la consulta mantiene abierto el bloqueo."]
        for i,(control,nota) in enumerate(zip(controles,notas)):
            datos["control"+str(i)]=control
            datos["description"+str(i)]=nota
        datos["extra"]=boton("receptor","Registrar ingreso en Evaluación",campos='<input name="ref" placeholder="Referencia opcional"><label><input type="checkbox" name="perder"> Perder acuse</label>') if estado=="S6" else operacion if estado in ("S0","S2","SA") else link("/comprobacion")
        datos["extra"]+=accion("", "nueva","Crear corrida con índice propio",campos='<label>Observación <input name="nota" required value="'+escape(NOTA)+'"></label><label>Índice JSON (opcional) <textarea name="indice" placeholder="Lista de planos con id, predio, custodio, revision y visado"></textarea></label>')
        datos["extra"]+=link("/detalle","Volver al expediente")
        return plantilla("10",datos)
    raise ValueError("Vista desconocida")


def responsable(m,r,estado):
    if estado=="SA":return "Jefatura" if m.tiene(r,"M5") else "Mateo"
    if estado=="S3":return m.ruta(r)
    return "Evaluación documental" if estado in ("S6","S7") else "Gestión Documentaria"
