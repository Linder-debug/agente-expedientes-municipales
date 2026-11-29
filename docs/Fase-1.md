# Cauce · Verificación local de Archivo

**Estado Scrum:** implementación local entregada para verificación parcial. Codex implementa; Leo verifica y guarda evidencia; Linder revisa el cierre. T12a/b está pendiente de inferencia real. Entorno local de verificación en Python estándar y SQLite, reversible. La consola representa acciones de prueba y roles simulados. El diseño de Stitch y el stack definitivo siguen pendientes.

## Ejecutar

Desde la raíz con Python 3.10 o posterior:

    python3 -m unittest -v
    python3 -m cauce.consola

Abrir http://127.0.0.1:8040. Crear una corrida. Procesar O-17 guiada usa una lectura fija declarada exclusivamente para ejercitar la orquestación. El agente comprueba I-08 y la facultad, envía a Archivo y procesa las respuestas. Para T02 cambiar la revisión a 1 en el adjunto y enviar. Revisar la corrección y luego entregar revisión 2. Para T04 entregar directamente el adjunto correcto. Para T08 enviar null o cambiar predio, plano o visado. Inspeccionar S4 y S5 en el historial. Al llegar a S6, abrir Registro receptor: aún estará vacío. Consultar conserva S6. Introducir una referencia nueva, marcar Perder acuse y registrar en Evaluación. El receptor ya contiene el movimiento y la gestión sigue en S6. Consultar ahora cierra y emite M7. Abrir la vista de Elena. Nueva corrida crea otro identificador desde S0 sin eliminar evidencia. La carpeta corridas conserva las dos bases al reiniciar el servidor.

## T12 con inferencia

Con un modelo instruct local previamente autorizado, compatible con Transformers y su plantilla de chat, activar el entorno donde ya estén instalados Transformers y su backend. Configurar CAUCE_MODELO_LOCAL con el directorio del modelo y CAUCE_LECTOR_LOCAL con la ruta absoluta a herramientas/lector_transformers. El adaptador solo lee pesos locales. La consola admite notas libres y la opción Procesar con lector local. Fallos del modelo impiden el envío. Este adaptador aún requiere una corrida de compatibilidad.

Leo reserva un archivo JSON con una lista de objetos con nota, tipo (parafrasis, negacion o ambiguedad), candidatos esperados y accion esperada. Usar tres paráfrasis inéditas, una negación sin obligación vigente y un caso compatible con P-17 y P-18 del mismo predio. Registrar el resultado esperado antes de ejecutar. Fijar CAUCE_CASOS_T12 a ese archivo y ejecutar python3 -m unittest -v test_archivo.Archivo.test_T12ab. Conservar identidad y versión del modelo, entradas, citas y resultados de la corrida. El modo guiado nunca entra a esta prueba.

## Continuidad

La especificación aprobada en docs conserva T01–T14, ambas rutas y las aclaraciones Δ1–Δ6. Fase 2 conserva recuperación T09–T11/T13, incluida correlación multicanal y errores de entrega. Fase 3 conserva Catastro, autorización y T12c. Fase 4 conserva regresión, comparativa y cotejo visual. Los controles receptores locales permiten ya preparar algunas perturbaciones; no acreditan la fase siguiente.

El plan general incluye onboarding (entrevista, fuentes, permisos y primer día), los tres casos de uso (anticipar, destrabar y aclarar el siguiente paso), memoria, paneles de funcionario y Jefatura, comparativa, Stitch, pitch/video, paquete y comprobación de requisitos/enlaces. Leo tiene pendiente el paquete visual. Propuestas de logo al final. Registro, requisitos y plazo siguen pendientes de contraste en el panel privado; el plazo reportado es 29-nov 12:00 Lima. Huancán no se usa como evidencia corroborada.
