# Cauce · Agente de expedientes municipales

Cauce es un agente que destraba expedientes municipales detenidos por una gestión interna. Identifica qué falta, consulta quién custodia el documento, aplica la regla vigente y verifica que el expediente avanzó. El prototipo responde al reto Mycelium No Code de 30X y se alimenta de datos ficticios. La demostración sigue el expediente **GD-026** en la **Municipalidad de Valle Claro**.

- [Demo en Render · modo simulado](https://cauce-demo-gd026.onrender.com/)
- [Video del pitch · voz sintética y datos ficticios](https://drive.google.com/file/d/1QFTf5m77l9jP4qtL2ZECHNTWKUkre8lr/view). Copia de respaldo en este repositorio: [`video/1-cauce-pitch.mp4`](video/1-cauce-pitch.mp4).

## Qué puede hacer

| Caso de uso | Estado |
| --- | --- |
| Anticipar un bloqueo | Diseñado. Implementación pendiente. |
| Destrabar un expediente detenido | Implementado y demostrable de punta a punta en GD-026. |
| Aclarar el siguiente paso del ciudadano | Implementado el desenlace sin tarea. La vista muestra el avance e informa que por ahora no hay que enviar nada. La variante con tarea ciudadana sigue pendiente. |

## Cómo avanza GD-026

| Estado | Qué ocurre |
| --- | --- |
| S1 · Bloqueo detectado | La observación identifica un plano pendiente de incorporar. El índice permite localizarlo. |
| S2 · Plan listo | El motor prepara la solicitud, su fundamento y el destinatario vigente. |
| S3 · Espera interna | Se registra el envío al custodio y se vincula su respuesta con el expediente. |
| S4 · Respuesta insuficiente | Si llega un acuse o una versión incorrecta, el agente pide corrección y vuelve a S3. |
| S5 · Documento válido | El agente comprueba predio, plano, revisión y visado. Confirma su incorporación al expediente. |
| S6 · Verificación de avance | El bloqueo sigue abierto hasta que el registro independiente de Evaluación documental acredite el ingreso. |
| S7 · Bloqueo resuelto | Con el movimiento confirmado para el mismo expediente y documento, se registra el cierre del bloqueo y se comunica «En evaluación». |

**Archivo.** R-04 v1 permite solicitar la copia directamente al custodio. **Catastro.** Si R-04 v2 cambia la custodia, el motor retira el plan previo. Gestión Documentaria presenta la alternativa y Jefatura da el visto bueno antes del envío. Una lectura ambigua deriva a revisión humana.

## Arquitectura

Cauce usa **Python estándar y SQLite**. La consola web muestra bandeja, expediente, mensajes, comprobación y vistas de Gestión Documentaria, Jefatura y ciudadanía. El **motor** controla reglas, autorizaciones, envíos, incorporación y cierre. El **índice de planos** se configura por corrida. La **configuración del área** es descriptiva: una entrevista de seis campos que se guarda, fuentes y precedencia explicativas, y una práctica inicial de tres comprobaciones contra el motor; no cambia reglas ni permisos. Un onboarding en que el agente entreviste al rol por sí mismo sigue en el plan. El **lector** interpreta la observación y aporta citas para que el motor contraste el requisito con el índice. El registro receptor de Evaluación conserva su propia base SQLite.

| Modalidad | Qué se ejecuta |
| --- | --- |
| **Real** | El agente por reglas ejecuta las transiciones y comprueba el avance. El lector de IA con Gemini se ejecutó en una corrida local con datos ficticios, fuera de la demo pública. |
| **Simulada y rotulada** | La demo pública usa lectura guiada. El correo interno y WhatsApp están simulados. |

## Ejecutar en local

Desde la raíz, con Python 3.10 o posterior:

```sh
python3 -m unittest -v
python3 -m cauce.consola
```

Abrir [http://127.0.0.1:8040](http://127.0.0.1:8040). Crear una corrida, preparar el plan con la lectura guiada simulada y ejecutar la ruta de Archivo o la de Catastro. En **Escenario** se pueden entregar respuestas y registrar el ingreso en Evaluación. [Mapa de pantallas](docs/Integracion-Stitch.md) · [Guía de Archivo](docs/Fase-1.md) · [Guía de Catastro](docs/Custodia.md).

## Estado de verificación

**47 pruebas, 46 OK y 1 omitida.** Fase 1 verificada en local. Las fases 2 a 4 del plan siguen abiertas. Los casos de Huancán (2001) y Chorrillos (2024) aportan contexto al problema. Cauce todavía carece de mediciones de ahorro y esos antecedentes no aportan evidencia de ahorro atribuible al prototipo.

## Configuración técnica

| Variable | Uso |
| --- | --- |
| `CAUCE_GEMINI_KEY` | Habilita el lector opcional por API cuando el proceso recibe la credencial por el entorno. Usar solo datos ficticios. |
| `CAUCE_GEMINI_MODEL` | Selecciona el modelo del lector por API. El valor predeterminado es `gemini-3.5-flash-lite`. |
| `CAUCE_HOST` | Dirección de escucha. Por defecto, `127.0.0.1`. |
| `PORT` | Puerto de escucha. Por defecto, `8040`. |
| `CAUCE_ORIGEN_PERMITIDO` | Orígenes HTTP(S) exactos para formularios, separados por comas, sin rutas ni comodines. |

En **Escenario** → **Crear corrida con índice propio** se puede cargar una lista JSON de 1 a 50 planos. Cada entrada contiene `id`, `predio`, `custodio`, `revision` y `visado`. Si se omite la lista, se usa el catálogo predeterminado. Cada corrida guarda su copia en SQLite.

Para reproducir las capturas con Chromium instalado, ejecutar `python3 -m herramientas.capturar_vistas --chrome chromium`. El comando usa una base temporal y sirve las vistas en loopback.
