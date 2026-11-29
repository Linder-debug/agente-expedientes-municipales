# Cauce · GD-026

Paquete local de Fase 1 para integrar en el repositorio privado existente. Las instrucciones y criterios de verificación están en [docs/Fase-1.md](docs/Fase-1.md). En la integración se conserva el README del repositorio receptor y se incorpora el enlace a la guía.

Revisión vigente: [ruta de Catastro y guía de pruebas](docs/Custodia.md).

[Consola Stitch, mapa de pantallas y recorrido de verificación](docs/Integracion-Stitch.md)

### Lector por API opcional
La consola ofrece **lectura guiada simulada**. Si el proceso recibe
`CAUCE_GEMINI_KEY` en su entorno, aparece también **lector por API**. El modelo
se selecciona con `CAUCE_GEMINI_MODEL` (predeterminado: gemini-3.5-flash-lite).
Usar exclusivamente datos ficticios con un proyecto gratuito sin facturación.
Si la extracción del ZIP no conserva permisos, ejecutar
`chmod +x herramientas/lector_api.py` antes de iniciar la consola.

Al pulsar el botón de API se envían el prompt y las cláusulas numeradas. El
lector localiza las citas y los códigos en la nota y el índice originales.
El motor comprueba el resultado y deja el plan válido preparado para despacho.
La consola muestra el fallo de lectura y conserva el bloqueo si falla la API.
La interfaz stdin/stdout también permite seleccionar este ejecutable como
lector externo. Solo la acción explícita **lector por API** de la consola
selecciona automáticamente el adaptador Gemini.

Cada intento espera al menos cuatro segundos. Solo un 429 permite hasta dos
reintentos. Si Google pide una espera superior al presupuesto, el lector se
detiene. Un timeout termina la lectura para evitar repetir una inferencia que
el servidor pudo haber procesado. Los límites observados en otro proyecto
(15 RPM, 250K TPM y 500 RPD) son orientativos. El adaptador no certifica la
cuota, la facturación ni la disponibilidad del modelo de un proyecto.

Pruebas aisladas: `python3 -m unittest test_lector_api`.

### Índice por corrida y consola
En Escenario, usa **Crear corrida con índice propio**. Introduce una nota y una
lista JSON de 1 a 50 planos. Por ejemplo, un elemento válido es
`{"id":"BL-95","predio":"Ladera Norte","custodio":"Archivo","revision":3,"visado":true}`.
La API interna acepta la misma lista mediante `Motor.nueva(nota, indice=planos)`.
Un campo vacío en la interfaz conserva el catálogo predeterminado. Cada corrida
guarda su propia copia en SQLite. Una coincidencia ambigua deja el caso en SX.
La lectura guiada admite la plantilla «Pendiente incorporar al expediente el
plano visado BL-95, revisión 3.» (también «sin visar»). La regla inicial v1
autoriza Archivo. Una custodia inicial incompatible requiere revisión humana.

`python3 -m cauce.consola` escucha por defecto en 127.0.0.1:8040.
`CAUCE_HOST` y `PORT` configuran la escucha. `CAUCE_ORIGEN_PERMITIDO`
acepta orígenes exactos separados por comas, con esquema HTTP(S) y puerto
cuando corresponda, sin rutas ni comodines. Los formularios del navegador se
comparan contra esa lista y los dos orígenes locales del puerto elegido.
Las peticiones sin Origin conservan el comportamiento histórico.

Capturas reproducibles desde la raíz con Chrome instalado:
`python3 -m herramientas.capturar_vistas --chrome chromium`.
Usa una base temporal, las rutas reales de la consola y un puerto de loopback.
