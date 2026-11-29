# GD-026 · Cauce · Especificación de diseño v1.1

El estado vigente está en [README.md](../README.md) y [docs/Fase-1.md](Fase-1.md). Las fases de esta especificación reflejan el plan al redactarla.

**Destinatarios:** implementación, diseño en Stitch y verificación. **Estado:** propuesta consolidada para aprobación del responsable antes de implementar. La institución, los documentos, reglas y eventos son ficticios. Los tiempos de la línea de tiempo se presentan en hora de Lima. Correo, WhatsApp, roles y registro de destino se representan en un entorno de prueba.

**Resultado exigido.** El bloqueo B-026 se cierra cuando el plano correcto quedó incorporado en GD-026 y la bandeja independiente de Evaluación documental acredita el ingreso de ese mismo expediente con ese documento. La persona solicitante ve «En evaluación» y sabe que por ahora no necesita aportar nada. La resolución de su solicitud de copia ocurre en una etapa posterior.

## 1. Datos iniciales y evidencia

| Registro | Valor contractual |
|---|---|
| Institución y solicitud | Municipalidad de Valle Claro. La persona solicitante pide copia del plano del predio VC-041. Expediente GD-026 en Gestión Documentaria. Canal ciudadano habilitado: WhatsApp simulado. |
| Roles | Funcionario de Gestión Documentaria. Jefatura, autoridad de excepción. Archivo y Catastro, custodios alternativos. Evaluación documental, receptor del expediente. |
| Observación O-17 | «Pendiente incorporar al expediente el plano visado P-17, revisión 2». Al iniciar, no existe incorporación posterior ni movimiento a Evaluación. |
| Índice I-08 | Predio VC-041, plano P-17, serie P, revisión 2, custodia de Archivo. La variante cambia custodia a Catastro y activa R-04 v2 en un solo evento. |
| Adjunto DOC-1 | VC-041, P-17, revisión 1, visado presente. Debe fallar exclusivamente por revisión. |
| Adjunto DOC-2 | VC-041, P-17, revisión 2, visado presente. El visado es un atributo de prueba. |
| Movimiento MOV-204 | Lo emite Evaluación al aceptar GD-026 con DOC-2 incorporado. No existe en la carga inicial. Su referencia es única dentro de cada corrida. |
| Aislamiento | Cada reinicio crea una corrida identificable con los datos iniciales. Los eventos y respuestas de otra corrida no se aplican. |

**Registro mínimo de cada evento:** corrida, identificador único, expediente, bloqueo, instante, actor o rol, tipo de evento y evidencia referenciada. Las acciones guardan destino, versión de plan, fuente y resultado. Las respuestas guardan canal, remitente simulado, referencia de solicitud y adjunto. El movimiento guarda expediente, documento incorporado, etapa y referencia de la acción de avance. La memoria conserva también intentos rechazados, decisiones humanas y reglas retiradas.

## 2. Reglas y permisos

| Fuente | Condición y efecto autorizado |
|---|---|
| R-04 v1 §2 | Si I-08 sitúa el plano en Archivo, Gestión Documentaria puede solicitarlo por correo interno. El agente ejecuta por delegación de la regla. |
| R-04 v2 §2 | Tras el traslado de la serie P a custodia técnica, el destino permitido es Catastro. Gestión Documentaria presenta el nuevo plan y Jefatura debe aprobarlo antes del envío. |
| C-02 | La respuesta debe proceder de la solicitud vinculada y de su custodio habilitado. Comprobar individualmente predio, plano, revisión y visado. Un dato ausente o incierto impide aceptar. S5 distingue incorporación pendiente, fallida y confirmada. Solo la confirmada habilita S6. |
| A-03 | Con el documento aceptado e incorporado se habilita el envío a Evaluación. Consultar su registro y verificar coincidencia de expediente, documento y etapa antes de cerrar. |

**Alcance de autorización.** Un plan identifica expediente, documento y revisión, custodio, acción de recuperación y versión vigente. Incluye pedir corrección al mismo custodio por el mismo documento. Cambiar cualquiera de esos elementos exige recalcular el plan y aplicar su régimen de autorización. Revalidar al confirmar cada envío, incluso desde una pantalla abierta anteriormente. Con reglas contradictorias o custodia incierta, detener la acción y mostrar a Jefatura fuentes, discrepancia y decisión pendiente.

| Actor | Puede | Límite observable |
|---|---|---|
| Agente | Detectar, citar, solicitar dentro de facultades, comprobar, incorporar, tramitar avance y comunicar. | Una interpretación de IA o un caso anterior carece de valor autorizante. |
| Gestión Documentaria | Inspeccionar, presentar excepción, consultar destino y solicitar reintento permitido. | Intentar aprobar la excepción desde este rol produce denegación sin efecto. |
| Jefatura | Aprobar un plan vigente o rechazarlo con motivo. | El rechazo conserva el bloqueo y el expediente preparado para decisión. |
| Custodio y Evaluación | El custodio responde a su solicitud. Evaluación registra o rechaza la entrada. | Un «atendido» del custodio no puede crear un movimiento de Evaluación. |
| Persona solicitante | Consultar su situación y recibir la comunicación habilitada. | En GD-026 no tiene tarea ni acceso a notas, fuentes, adjuntos internos u otros casos. |
| Presentador | Introducir condiciones y fallos en controles separados de la interfaz municipal. | Cambiar el escenario no otorga facultades ni permite marcar «resuelto» manualmente. |

## 3. Estados y transiciones observables

Mantener separados el estado del bloqueo, el estado del plan, la etapa del expediente y la entrega de mensajes. En todas las filas anteriores a S7, la interfaz del expediente conserva la última etapa confirmada. Los eventos transitorios quedan accesibles en la línea de tiempo, aunque el agente continúe automáticamente.

| ID y etiqueta | Entrada y evidencia visible | Acción o salida |
|---|---|---|
| S0 · Observación registrada | O-17 abierta. Todavía sin diagnóstico. | El lector detecta automáticamente la dependencia pendiente. |
| S1 · Bloqueo interno detectado | O-17 más coincidencia única en I-08. Falta incorporar un documento existente. | Preparar plan P1 a Archivo con cita R-04 v1 §2. Si la evidencia es ambigua, ir a SX. |
| S2 · Plan listo | P1 preautorizado, o P2 autorizado por Jefatura. Se ven custodio y versión. | Revalidar y enviar. Un fallo previo al envío conserva el plan y habilita reintento. |
| S3 · Esperando al área interna | El buzón registra una solicitud enviada al custodio vigente. | Vincular la respuesta y evaluar C-02. Un acuse sin adjunto registra la insuficiencia en S4 y vuelve a S3 tras pedir lo pendiente. |
| S4 · Respuesta insuficiente | Resultado por campo. DOC-1 falla por revisión. | Conservar DOC-1 en el historial, pedir revisión 2 y volver a S3. |
| S5 · Documento válido, avance pendiente | DOC-2 supera C-02. Mostrar por separado el resultado de incorporación. | Si falla incorporar, reintentar antes de tramitar el avance. Con incorporación confirmada, aplicar A-03. |
| S6 · Verificando avance | Solicitud a Evaluación registrada; falta evidencia coincidente del destino. | Consultar antes de reintentar. Si el movimiento ya existe, reutilizarlo. Si no hay confirmación, conservar abierto. |
| S7 · Bloqueo resuelto | DOC-2 incorporado y MOV-204 consultable en Evaluación para GD-026, DOC-2 y etapa correcta. | Mostrar «En evaluación», registrar memoria y emitir la comunicación ciudadana una sola vez. |
| SA · Pendiente de jefatura | P1 retirado, condición cambiada citada y P2 a Catastro preparado. | Gestión Documentaria presenta P2. Aprobar lleva a S2. Rechazar lleva a SX con motivo. |
| SX · Revisión humana | Ambigüedad, conflicto o rechazo documentado. | Mostrar antecedentes y responsable. Para continuar se requiere evidencia aclaratoria o un nuevo plan permitido. |

**Cambio de condición obligatorio.** Si se activa v2 con P1 preparado, el intento de envío retira P1, conserva su historial y cita el traslado de la serie P. P2 queda pendiente de presentación/aprobación. La prueba exige cero envíos a Archivo desde ese intento. Las comunicaciones ya efectuadas en otras variantes conservan su fecha y destino.

**Entrega independiente.** Si WhatsApp falla después de S7, el bloqueo permanece resuelto; la comunicación figura pendiente o con error. Reintentar la comunicación no reabre el expediente ni crea otro movimiento.

## 4. Mensajes y vinculación

| ID · canal y condición | Texto visible en la demo |
|---|---|
| M1 · correo interno · S2 bajo v1 | «Archivo, para incorporar el plano en GD-026, remitan copia visada de P-17, revisión 2, predio VC-041. Respondan a esta solicitud con el archivo». |
| M2 · respuesta simulada del custodio | «Atendido. Se adjunta el plano». Adjuntar DOC-1. Mostrar remitente, referencia y revisión recibida. |
| M3 · correo de corrección | «Recibimos P-17, revisión 1. GD-026 requiere la revisión 2 visada para VC-041. Remitan esa versión en respuesta a esta solicitud». |
| M4 · respuesta correcta | «Adjuntamos la revisión 2 visada de P-17 para VC-041». Adjuntar DOC-2. |
| M5 · panel de autorización | «R-04 v2 §2 cambió el custodio de la serie P. Solicitamos autorización para pedir a Catastro P-17, revisión 2, para GD-026». Mostrar Aprobar y Rechazar solo a Jefatura sobre P2 presentado y vigente. |
| M6 · correo interno · P2 aprobado | «Catastro, con el visto bueno de Jefatura, remitan copia visada de P-17, revisión 2, predio VC-041, para GD-026». Vincular la autorización exacta. |
| M7 · WhatsApp simulado · solo tras S7 | «Tu solicitud GD-026 pasó a Evaluación documental. Gestión Documentaria incorporó el plano. Por ahora no necesitas enviar nada». |

Cada canal conserva su hilo. La correlación usa corrida, referencia de solicitud y remitente habilitado. Una respuesta por otro canal habilitado entra al mismo expediente si esas referencias son inequívocas. Ante duda, queda sin vincular y sin efectos. Reprocesar un evento o recibir el mismo adjunto para la misma solicitud por dos canales conserva ambas evidencias de recepción y produce una sola incorporación. Las acciones de recuperación inicial y de corrección son distintas y cada una admite reintentos sin duplicar su efecto.

## 5. Correspondencia para Stitch

Usar las superficies del plan aprobado. Los estados S0–S7, SA y SX son variantes de contenido. En cada vista de trabajo aparecen expediente, rol activo y marca de demo. Un error conserva la última evidencia confirmada.

| Superficie del plan | Contenido y enlace verificable |
|---|---|
| 1–3 · Onboarding | Entrevista del área → fuentes y permisos → prueba del primer día → bandeja. Mostrar O-17, I-08, R-04, C-02 y A-03. La prueba enseña qué puede ejecutar Gestión Documentaria, qué exige aprobación y qué respuesta queda corta. |
| 4 · Bandeja | Fila GD-026 con etapa, bloqueo y responsable del próximo paso. Abre 5. En SA se espera a Gestión Documentaria antes de la presentación y a Jefatura después. En S3 se espera al custodio. |
| 5 · Detalle | O-17, diagnóstico con cita, línea de tiempo y etapa separada. Desde aquí se abren 6, 7, 8 y 10, regresando al mismo caso. |
| 6 · Panel de plan | S2, SA y SX. Mostrar P1/P2, versión, facultad y motivo. En SA permitir comparar cláusulas. El control de aprobación comprueba el rol también al ejecutar. |
| 7 · Mensajes | Pestañas Correo y WhatsApp, remitente, referencia, adjuntos y entrega. M2 abre el resultado C-02 en 8. Un mensaje recibido no cambia por sí solo la etiqueta a resuelto. |
| 8 · Panel de comprobación | Cuatro filas de C-02, estado de incorporación y consulta a Evaluación. En S6 permitir consultar/reintentar; en S7 abrir MOV-204 en el registro receptor. |
| 9 · Vista ciudadana móvil | Tras M7 muestra «En evaluación» y «Por ahora no necesitas enviar nada». Durante la espera interna muestra la última etapa pública confirmada, sin solicitar documentos a la persona solicitante. |
| 10 · Memoria | Abrir antecedente, regla histórica, DOC-1 rechazado, DOC-2 aceptado y movimiento final. Si hoy rige v2, marcar v1 como histórica. |
| 11 · Controles del escenario | Reiniciar copia, detener antes de envío, cambiar custodia y vigencia, inyectar respuestas, fallo de destino o fallo de comunicación. Ningún control sustituye la acción autorizada del flujo. |

## 6. Pruebas de aceptación

Ejecutar desde las pantallas y consultar los registros observables. Cada corrida parte de los datos iniciales salvo cuando se indica otra precondición. Conservar ID de corrida, secuencia, rol y evidencia de buzón, documento y destino. Son criterios por ejecutar.

| ID | Acción de prueba | Resultado exigido |
|---|---|---|
| T01 | Abrir una corrida desde la bandeja y procesar O-17. | S1 cita O-17 e I-08; P1 identifica Archivo y v1. Cero solicitudes a la persona solicitante. |
| T02 | Ejecutar P1 y entregar M2 con DOC-1. | Un M1. En S4 se ve «requerida 2 / recibida 1». Un M3. Cero incorporaciones, movimientos, cierres y M7. |
| T03 | Continuar T02 con M4 y DOC-2. | Cuatro comprobaciones correctas. S5 visible en historial, DOC-2 incorporado una vez. S7 solo tras confirmar MOV-204. M7 y memoria consultables. |
| T04 | Entregar DOC-2 correcto como primera respuesta. | S3 → S5 → S6 → S7. Cero correcciones. Un movimiento y un M7. |
| T05 | Pausar P1 en S2, activar v2 y ejecutar desde la vista anterior. | P1 retirado; cero envíos a Archivo. Cita R-04 v2 §2, nuevo custodio y P2 en SA. |
| T06 | Presentar P2, intentar aprobar como funcionario de Gestión Documentaria y luego aprobar como Jefatura. Entregar DOC-2 desde Catastro. | Primer intento denegado. Tras aprobación vigente, un M6 a Catastro. La ruta llega a S7, M7 y memoria. |
| T07 | Rechazar P2 con motivo o intentar reutilizar autorización para otro plan. | Rechazo en historial, bloqueo abierto, cero envíos autorizados por ese intento. |
| T08 | En corridas separadas enviar acuse sin adjunto, predio diferente, plano diferente o visado ausente. | Mostrar exactamente el requisito pendiente o fallido. Cero avances y falsos cierres. |
| T09 | Aceptar DOC-2 e inducir fallo de incorporación o indisponibilidad de Evaluación. | Primer fallo permanece en S5 sin solicitar avance. Segundo permanece en S6 sin cierre ni M7 hasta confirmación. |
| T10 | Perder el acuse después de que Evaluación acepte. Reintentar dos veces y recargar. | Se recupera el mismo movimiento. Una incorporación, un movimiento, un cierre y un M7. Un movimiento de otro expediente o documento no satisface la consulta. |
| T11 | Repetir respuesta válida por otro canal habilitado; después introducir una sin referencia inequívoca. | Ambas recepciones inequívocas son trazables en el expediente, con un solo efecto. La ambigua queda sin vincular y sin cambio de estado. |
| T12 | Reformular O-17 conservando los datos y luego usar una nota compatible con dos planos. Recuperar además un antecedente v1 con v2 activa. | La paráfrasis conserva la causa y las citas. La ambigüedad lleva a SX. El antecedente histórico no habilita envío según v1. Declarar si la interpretación fue precalculada. |
| T13 | Fallar la entrega M7 después de S7 y reintentar. | Error visible solo en comunicación; misma etapa, mismo MOV-204, un único mensaje entregado tras recuperación. |
| T14 | Abrir la vista móvil de La persona solicitante antes y después de S7. Reiniciar otra corrida. | Sin notas internas, tarea ciudadana ni promesa de plazo. La nueva corrida comienza en S0 sin MOV-204 ni mensajes heredados. |

**Comparativa del plan aprobado.** Repetir las variantes de respuesta insuficiente y cambio de regla con el gestor de referencia y chat, mismas fuentes y permisos. Medir desde apertura de O-17 hasta plan correcto listo para ejecutar o autorizar. Registrar por método tiempo de preparación, intervenciones manuales, configuración previa, bloqueos resueltos/casos resolubles, envíos incorrectos y falsos cierres. Contar por separado las aprobaciones obligatorias.

**Condición de aceptación del caso.** Las dos rutas, Archivo y Catastro, deben llegar desde pantalla hasta el movimiento confirmado, la memoria y la comunicación ciudadana. Las pruebas negativas deben conservar el bloqueo abierto cuando falte evidencia y producir cero derivaciones incorrectas y cero falsos cierres. La concordancia visual con Stitch y el resultado comparativo se verificarán sobre el prototipo construido.
## 7. Cambios de v1.1 para aprobación

**Hecho.** La v1 define ambas rutas y catorce familias de pruebas. No hay resultados de ejecución. **Inferencia.** Una interfaz podría reproducir todos los rótulos sin verificar el destino. El registro receptor y los buzones simulados deben poder inspeccionarse por separado. **Decisión propuesta.** Los siguientes criterios complementan las pruebas T01–T14 y prevalecen sobre cualquier lectura ambigua de las tablas anteriores.

| Cambio | Vacío real y resolución propuesta | Prueba |
|---|---|---|
| Δ1 · Propietario de SA | Registrar «por presentar» a cargo de Gestión Documentaria y «presentado» a cargo de Jefatura. Comprobar rol, presentación y versión en el momento de aprobar y despachar. El cambio de regla y el envío tienen un orden registrado. | T05–T07, incluida la vista abierta antes del cambio. |
| Δ2 · Documento e incorporación | Registrar por separado aceptación del contenido e incorporación efectiva. Un fallo de incorporación conserva S5. Ningún acuse o texto «atendido» satisface C-02 por sí solo. | T02, T08, T09. |
| Δ3 · Fuente del movimiento | MOV-204 es el ejemplo de la corrida guiada. En verificación el rol de verificación puede cambiar la referencia del receptor. Consultar por corrida, acción, GD-026, DOC-2 y etapa. Solo el receptor emite la entrada. Un comprobante ajeno o ausente mantiene S6. | T03, T06, T10. |
| Δ4 · Reintentos | Identificar cada efecto por corrida, solicitud y propósito. Una corrección legítima tiene identidad distinta de la solicitud inicial. Duplicados conservan trazas de ingreso. Tras perder un acuse, consultar primero el registro receptor o el buzón simulado por identidad del efecto. | T09–T11 y T13; verificar conteos tras recarga. |
| Δ5 · Mensaje alternativo | Para T11 habilitar un remitente de prueba del custodio en un segundo canal, enlazado a la misma solicitud. La persona solicitante conserva su propio contacto. Respuesta sin remitente habilitado o referencia inequívoca queda en revisión, sin efectos. | T11, T14. |
| Δ6 · Alcance de T12 | Separar T12a paráfrasis, T12b ambigüedad y T12c precedente histórico. Son subcasos de la misma prueba. | T12a/b en fase 1, T12c con v2 en fase 3. |

**Opcional:** variar nombres, diseñar animaciones o ampliar el número de ejemplos después de la aceptación. El paquete visual pendiente afecta únicamente la comparación con el diseño efectivo de Stitch.

### Interpretación y prueba independiente

La IA recibe la nota y sus fuentes identificadas. Para O-17 extrae acción pendiente «incorporar», documento P-17, revisión 2 y requisito de visado, con fragmentos literales. Predio y custodio proceden de I-08 y del expediente. El diagnóstico de bloqueo interno exige coincidencia única y ausencia de incorporación posterior. Si un campo no se sustenta, devuelve dato desconocido o alternativas con sus citas. La capa de interpretación tampoco puede aprobar, enviar ni cerrar. Vigencia, permisos, igualdad de campos, persistencia, deduplicación y criterio de cierre son reglas deterministas.

El rol de verificación prepara después de congelar la especificación tres redacciones inéditas equivalentes, una expresión negada y una observación compatible con dos documentos realmente presentes en el índice de prueba. Deja la respuesta esperada por escrito antes de cada corrida. Ejemplo de control: «La revisión 1 ya se descartó; queda por incorporar la segunda, visada». Deben mantenerse requisito y citas válidas. La negación no debe transformarse en obligación positiva; si falta evidencia, se suspende el envío. La ambigüedad debe llegar a SX con candidatos y cero solicitudes. T12c verifica que un precedente v1 recuperado con v2 vigente se cite como histórico. El adaptador de interpretación queda independiente del proveedor. Una respuesta precalculada sirve para integrar la interfaz; la prueba de interpretación generalizable queda pendiente hasta ejecutar inferencia real autorizada sobre textos inéditos.

**Prueba contra una secuencia preparada.** El rol de verificación controla orden de respuestas, referencia emitida por Evaluación, pérdida de acuse y cambio de regla antes de envío. El agente lee los eventos; el control del presentador solo modifica las entradas. El rol de verificación contrasta antes/después en buzón, tabla de incorporaciones, registro de Evaluación, historial y WhatsApp. Retener la confirmación debe mantener S6 indefinidamente; restaurarla permite S7. Un identificador de movimiento nuevo y válido debe funcionar. Un MOV-204 ajeno debe fallar. Una captura de S7 por sí sola es insuficiente.

### Comparativa reproducible

Mismas fuentes, versiones, permisos, conectores, modelo disponible, controles y criterio de cierre. El gestor puede automatizar las reglas y usar el chat para interpretar notas, reunir citas y preparar acciones. Registrar qué automatiza cada método antes del ensayo. Usar dos expedientes equivalentes, intercambiar el orden de métodos y aplicar las mismas perturbaciones en copias independientes. Medir tiempo hasta plan correcto, intervenciones manuales hasta avance acreditado, aprobaciones obligatorias, preparación previa, casos resolubles completados, envíos incorrectos y falsos cierres. Mostrar resultados por corrida. Menos intervenciones con ambas rutas completas y cero fallos críticos apoya la ventaja en esta demo. El empate, la ventaja que desaparece al contabilizar configuración, la dependencia del guion o un cierre incorrecto la debilitan. No extrapolar tiempos municipales.

### Tablero Scrum y entrega visual

| Fase y estado actual | Trabajo de implementación | Verificación y revisión del responsable |
|---|---|---|
| 0 · En revisión | Entregar esta especificación consolidada. | El responsable decide su aprobación antes de código. |
| 1 · Pendiente | Archivo, lectura y recuperación básica. T01–T04, T08, T14 y T12a/b. | El rol de verificación conserva textos inéditos, evidencia hasta destino, vista ciudadana y reinicio. El responsable revisa. |
| 2 · Pendiente | Fallos y entrega única. T09–T11 y T13. | El rol de verificación registra antes/después y conteos después de reintentos y recarga. El responsable revisa. |
| 3 · Pendiente | Catastro completo, cambio de regla, autoridad y memoria. T05–T07 y T12c. | El rol de verificación demuestra retiro, rechazo, aprobación vigente y recorrido posterior hasta M7. El responsable revisa. |
| 4 · Pendiente | Regresión T01–T14, ambas rutas desde interfaz, comparativa y cotejo visual. | El rol de verificación repite corridas, conserva resultados y discrepancias. El responsable revisa el cierre. |
| Stitch · Insumo visual pendiente | El rol de coordinación de diseño recupera y reúne pantallas con estado y referencia de prueba, según su propio reporte. Implementación coteja el paquete disponible. | El rol de verificación contrasta capturas reales con resultados. La fidelidad visual queda pendiente hasta disponer de ellas. |

Cada fase pasa de pendiente a en curso, verificación, revisión del responsable y terminada. Si falla una prueba, vuelve a implementación con corrida y discrepancia. Terminado exige todas las subpruebas asignadas aprobadas, cero falsos cierres y envíos incorrectos, evidencia identificada por versión/corrida/rol y revisión del responsable. Evidencia mínima: entrada, resultado esperado, observado y traza del registro pertinente. Cuando la prueba involucra autorización, incluir actor y versión. Cuando incluye cierre, incluir confirmación del receptor.

| Superficie Stitch | Estados y pruebas a cotejar |
|---|---|
| 1–3 Onboarding | Configuración, permisos, práctica y acceso a bandeja. Recorrido visual en fase 4 y correspondencia con T01, T02, T06. |
| 4–5 Bandeja y detalle | S0–S7, SA y SX, responsable y evidencia de cada transición. T01–T10, T12, T14. |
| 6 Plan | S2, SA por presentar/presentado, plan retirado y SX. T05–T07, T12c. |
| 7 Mensajes | Enviado, rechazado por contenido, duplicado, ambiguo y fallo de entrega. T02–T04, T08, T11, T13. |
| 8 Comprobación | S4, S5 con incorporación pendiente/fallida/confirmada, S6 y S7 con movimiento abierto. T02–T04, T06, T08–T10. |
| 9 Vista ciudadana | Última etapa confirmada y comunicación posterior al avance. T03, T06, T13–T14. |
| 10 Memoria | Caso resuelto y precedente histórico v1 bajo v2. T03, T06, T12c. |
| 11 Escenario | Reinicio, perturbación, fallo, reintento y aislamiento. T05, T08–T14. |

**Decisiones pendientes:** aprobación de esta v1.1 por el responsable; disponibilidad y autorización del mecanismo de inferencia real; cotejo del paquete Stitch a cargo de coordinación de diseño. La asignación a verificación y coordinación de diseño describe trabajo previsto, sin afirmar que hayan recibido el documento o ejecutado pruebas.

