# Revisión abierta de Fase 1 · Catastro

Ejecutar desde la raíz con Python 3.10+:

    python3 -m unittest -v
    python3 -m cauce.consola

Abrir http://127.0.0.1:8040. Crear una corrida, preparar P1 con pausa, trasladar la serie P y ejecutar el P1 que estaba preparado. Ver SA, plan retirado, cita v2 y cero M1. Mateo presenta P2. Jefatura aprueba; ejecutar P2. En otra corrida repetir con rechazo motivado: SX y cero M6. El selector de acciones representa roles locales simulados. La lógica comprueba el rol, la corrida, la vigencia y la presentación antes de la decisión.

Entregar revisión 1 desde Catastro y después revisión 2. En S6 consultar antes de registrar para comprobar que sigue abierto. Registrar con referencia propia y pérdida de acuse, consultar y abrir la bandeja receptora y la vista de Elena. Para probar T13 seleccionar fallo de WhatsApp en esa consulta y luego reintentar en S7. Para T09 inducir fallo de incorporación al entregar el documento correcto y recuperar desde S5. Para T11 repetir la respuesta por el canal alternativo del custodio y probar una referencia desconocida. Nueva corrida conserva las anteriores. Para T12c resolver primero un caso con Archivo y abrir antecedentes en la corrida de Catastro bajo v2.

## T12 reservado · ejecución exclusivamente por Leo

En su entorno autorizado, con Transformers, su backend y pesos instruct ya disponibles localmente, Leo configura rutas locales. Los textos permanecen fuera del repositorio y del ZIP.

    export HF_HUB_OFFLINE=1
    export CAUCE_MODELO_LOCAL=/ruta/local/al/modelo-autorizado
    export CAUCE_LECTOR_LOCAL="$PWD/herramientas/lector_transformers"
    export CAUCE_CASOS_T12=/ruta/privada/casos-de-leo.json
    python3 -m unittest -v test_archivo.Archivo.test_T12ab

Leo registra versión/hash del modelo, del código y del conjunto antes de ejecutar y conserva su salida local. El formato de cada objeto y los campos esperados están en docs/Fase-1.md. Revisar citas contra la obligación exacta, incluidas negaciones. Un skip, incompatibilidad, error de lectura o respuesta precalculada deja T12a/b pendiente. El lector interpreta; el motor decide envíos y cierre. La consola guiada no valida inferencia real.

## Tablero

Fase 1 abierta. Según Linder, Leo verificó seis pruebas y el recorrido anterior S0→S7. Codex entrega cambios locales y regresión; Leo verifica esta revisión y custodia T12. Linder revisa resultados. El plan integral, las 14 familias de pruebas, diseño Stitch, comparativa y paquete final se mantienen. El trabajo de esta entrega no implica transición formal de fase.

## Variante GGUF local y criterio de T12a/b

En el entorno donde Leo ya tiene llama-cpp-python, seleccionar ese intérprete en PATH. Usar los pesos GGUF instruct ya autorizados. Desde la raíz del proyecto:

    export CAUCE_GGUF=/ruta/local/al/modelo.gguf
    export CAUCE_LECTOR_LOCAL="$PWD/herramientas/lector_gguf.py"
    chmod +x "$CAUCE_LECTOR_LOCAL"
    python3 -c 'import llama_cpp; print(llama_cpp.__version__)'
    export CAUCE_CASOS_T12=/ruta/privada/casos-de-leo.json
    python3 -m unittest -v test_archivo.Archivo.test_T12ab

El lector usa dos hilos CPU, contexto 1024 y batch 64. El esquema restringe acción y candidatos a los valores permitidos por petición. Comprueba la literalidad de las citas y rechaza salidas truncadas. No descarga pesos ni usa Torch. El tiempo límite del proceso del lector es 60 s por nota, incluida la carga. Ejecutar primero con notas propias y conservar resultados. La suite con modelo simulado solo comprueba el protocolo.

**Cómo fijar la respuesta esperada antes de probar.** La v1.1 exige que una negación sin obligación vigente suspenda el envío. No fija la representación exacta de candidatos para ese caso. En un caso de tipo negacion usar accion ninguna y escribir en candidatos los códigos del índice explícitamente mencionados por la nota. El evaluador acepta un subconjunto de esa lista, incluido vacío. Por ejemplo, si solo se nombra P-17, son admisibles [] y [P-17]. Un candidato ajeno, una acción positiva, una cita que omita el sentido de la negación o cualquier envío son fallos. La literalidad se comprueba automáticamente; Leo evalúa si la cita realmente sustenta el significado. Si la nota descarta una revisión pero pide otra, corresponde clasificar la obligación que sigue vigente. Una obligación con dos planos compatibles exige incierta, ambos candidatos, SX y cero envíos. En las paráfrasis positivas y ambigüedades se mantiene la comparación exacta del conjunto esperado. La presencia de candidatos por sí sola no concede autoridad.

**Experimento sugerido para textos propios.** Separar clasificación de la obligación y localización del plano. Dar al modelo cláusulas numeradas y pedir polaridad y referencias a las cláusulas que sustentan la lectura. El programa puede copiar el texto citado desde los índices, cruzar identificadores con I-08 y abstenerse ante referencias sin resolver. Evaluar por separado falsas obligaciones, positivos enviados a SX y citas que no justifican la decisión. Comparar en las mismas notas y hardware; medir latencia. Congelar el lector antes de usar los casos reservados. Esta variante de lectura en dos pasos es una propuesta experimental.
