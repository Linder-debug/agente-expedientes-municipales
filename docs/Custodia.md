# Guía de verificación local · Catastro

Ejecutar desde la raíz con Python 3.10+:

    python3 -m unittest -v
    python3 -m cauce.consola

Abrir http://127.0.0.1:8040. Crear una corrida, preparar P1 con pausa, trasladar la serie P y ejecutar el P1 que estaba preparado. Ver SA, plan retirado, cita v2 y cero M1. Gestión Documentaria presenta P2. Jefatura aprueba; ejecutar P2. En otra corrida repetir con rechazo motivado: SX y cero M6. El selector de acciones representa roles locales simulados. La lógica comprueba el rol, la corrida, la vigencia y la presentación antes de la decisión.

Entregar revisión 1 desde Catastro y después revisión 2. En S6 consultar antes de registrar para comprobar que sigue abierto. Registrar con referencia propia y pérdida de acuse, consultar y abrir la bandeja receptora y la vista ciudadana. Para probar T13 seleccionar fallo de WhatsApp en esa consulta y luego reintentar en S7. Para T09 inducir fallo de incorporación al entregar el documento correcto y recuperar desde S5. Para T11 repetir la respuesta por el canal alternativo del custodio y probar una referencia desconocida. Nueva corrida conserva las anteriores. Para T12c resolver primero un caso con Archivo y abrir antecedentes en la corrida de Catastro bajo v2.

## Estado de verificación

La Fase 1 está verificada en local. Las fases 2 a 4 del plan siguen abiertas. Implementación mantiene la consola, verificación custodia la evidencia y el responsable revisa el avance.

T12a/b se ejecutó en local con el lector real y datos ficticios. Las entradas y los resultados detallados se conservan en un registro reservado fuera del repositorio.

## Criterios de la especificación

**Cómo fijar la respuesta esperada antes de probar.** La v1.1 exige que una negación sin obligación vigente suspenda el envío. No fija la representación exacta de candidatos para ese caso. En un caso de tipo negacion usar accion ninguna y escribir en candidatos los códigos del índice explícitamente mencionados por la nota. El evaluador acepta un subconjunto de esa lista, incluido vacío. Por ejemplo, si solo se nombra P-17, son admisibles [] y [P-17]. Un candidato ajeno, una acción positiva, una cita que omita el sentido de la negación o cualquier envío son fallos. La literalidad se comprueba automáticamente; el rol de verificación evalúa si la cita realmente sustenta el significado. Si la nota descarta una revisión pero pide otra, corresponde clasificar la obligación que sigue vigente. Una obligación con dos planos compatibles exige incierta, ambos candidatos, SX y cero envíos. En las paráfrasis positivas y ambigüedades se mantiene la comparación exacta del conjunto esperado. La presencia de candidatos por sí sola no concede autoridad.

## Adaptador GGUF opcional

El adaptador local se configura con `CAUCE_GGUF` y con `CAUCE_LECTOR_LOCAL` apuntando a `herramientas/lector_gguf.py` en un entorno con `llama-cpp-python`. El lector usa dos hilos CPU, contexto 1024 y batch 64. El esquema restringe acción y candidatos a los valores permitidos por petición. Comprueba la literalidad de las citas y rechaza salidas truncadas. No descarga pesos ni usa Torch. El tiempo límite del proceso del lector es 60 s por nota, incluida la carga. La suite con modelo simulado solo comprueba el protocolo.
