# Integración local de GD-026
Desde la raíz, ejecutar `python3 -m cauce.consola` y abrir http://127.0.0.1:8040/. Crear corrida, abrir el detalle y preparar P1. La lectura guiada es una simulación. Para Archivo, despachar P1. Para Catastro, cambiar custodia antes del despacho, intentar ejecutar P1 y abrir el plan retirado. Mateo presenta P2, Jefatura decide y el funcionario despacha el plan autorizado. Son perfiles de demostración local.
 
En Escenario, entregar la revisión 1 y después la 2. Antes de registrar el ingreso, consultar para observar el bloqueo abierto. En S6, registrar en el receptor una referencia propia, con o sin pérdida del acuse. Consultar nuevamente si se perdió. Contrastar Comprobación, Registro receptor y Vista ciudadana. Reiniciar copia crea otra corrida y conserva las anteriores.

| Stitch | Vista local | Fuente o condición |
|---|---|---|
| 1 | / | Corridas, estados actuales y último evento. Los contadores reflejan la base local. |
| 2 | /detalle | O-17, custodia, regla vigente, eventos y acciones según estado. |
| 3 | /mensajes | Entradas y efectos de los canales simulados de la corrida. |
| 4 | /comprobacion | Espera de documento o respuesta insuficiente, con valores recibidos. |
| 4b | /comprobacion | S7 y referencia del registro separado de Evaluación. |
| 4c | /comprobacion | S5 incorporación pendiente o S6 avance pendiente. Reintento según el fallo. |
| 5 | /elena | Gestión interna mientras el avance sigue pendiente. |
| 5b | /elena | S7, pase acreditado y referencia efectiva. |
| 6 | Entrevista | Referencia HTML. Pendientes edición y guardado del borrador. |
| 7 | Fuentes y permisos | Referencia HTML. Pendiente vincular la configuración del área. |
| 8 | Prueba del primer día | Referencia HTML. Pendientes validación y activación por el responsable. |
| 9 | Memoria | Referencia HTML. Pendiente proyectar precedentes y verificar vigencia para su reutilización. |
| 10 | /escenario | Controles habilitados según corrida. Documento correcto, incorporación y confirmación del destino tienen efectos distintos. |
| 11 | /plan | Retiro de P1, presentación, aprobación o rechazo de P2. Devolver para subsanar carece de transición propia en este motor. |

La navegación añade el parámetro r con el identificador de corrida. /laboratorio conserva los controles técnicos y /evaluacion la bandeja receptora independiente. Los HTML originales se incluyen en Stitch-original.zip. Las plantillas usan CSS local, tipografías de respaldo y un marcador de logo neutro. La composición dinámica de mensajes, comprobaciones y eventos requiere cotejo visual con las láminas a tamaño real. Los canales y roles son simulados.

Ejecutar las pruebas públicas con `env -u CAUCE_CASOS_T12 -u CAUCE_LECTOR_LOCAL python3 -m unittest`. La variante opcional herramientas/lector_clausulas.py está incluida. Sus pruebas de modelo simulado comprueban el protocolo y la extracción literal. La precisión y T12a/b quedan pendientes de verificación independiente.

## Actualización de marca y pantallas 6–9
Esta revisión integra las cuatro pantallas indicadas previamente como referencias. La marca final usa los PNG del paquete elegido. Las filas GD-031, GD-019 y GD-044 son ejemplos ilustrativos sin navegación, fuera de los contadores.

Desde Configurar área, la entrevista permite guardar y recuperar los seis campos en SQLite. Continuar abre las fuentes. La matriz y la precedencia son explicativas. La versión de R-04 y el custodio se consultan en la corrida elegida. Sin corrida se muestra la configuración inicial de Archivo. La edición descriptiva del área no altera reglas ni permisos. La prueba del primer día ejecuta tres comprobaciones con el motor en bases temporales. Validar registra la conformidad en la configuración local. La memoria lee las observaciones, decisiones, rechazos y comprobación del movimiento por corrida.

Desde el plan retirado, presentar P2 y abrir la vista de Jefatura. Devolver exige motivo y deja pendiente P2. Mateo responde y vuelve a presentar. Mientras está devuelto, la consola bloquea aprobar o rechazar incluso desde el laboratorio. Cada intercambio se guarda por corrida. El motor sigue en SA y conserva la decisión definitiva y el despacho. Los roles son simulados.
