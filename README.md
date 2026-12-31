[Read this page in English](README.en.md)

# ExamBase

Una herramienta que guarda preguntas de exámenes de práctica en archivos para estudiarlas en tu equipo.

![Tres pasos: pegas la dirección de un examen, una tarea de GitHub recopila las preguntas y descargas un archivo ZIP para estudiar.](docs/images/study-bank.es.svg)

## La idea en un minuto

Preparas un examen de certificación. Las preguntas de práctica están repartidas en muchas páginas de un sitio web, ExamBase, y quieres estudiarlas sin conexión.

Con esta herramienta:

1. **🔗 Pega.** Entregas la dirección del examen.
2. **⚙️ Espera.** GitHub recorre las páginas y junta preguntas, respuestas e imágenes.
3. **⬇️ Descarga.** Recibes un archivo ZIP, un paquete con todo adentro.
4. **📖 Estudia.** Abres una página en tu navegador, sin internet.

**Antes de usar:** las preguntas pertenecen a sus autores. Guarda y comparte solo lo que tengas permiso de copiar. En un repositorio público, cualquiera puede ver los bancos.

## Palabras que vas a encontrar

| Palabra | Qué significa |
| --- | --- |
| Banco | Las preguntas guardadas de un examen. |
| Actions | La parte de GitHub que ejecuta tareas por sí sola. |
| Slug | El nombre corto de un proveedor en una dirección, como `google-cloud`. |
| Parcial | Un banco al que todavía le falta algo. |

## Inicio rápido

Para leer un banco que ya está guardado no hay que instalar nada:

1. Abre la carpeta [bancos](bancos), elige un proveedor y un examen.
2. Descarga `resultado.zip` y descomprímelo.
3. Abre `preguntas.html` con tu navegador. Verás las preguntas y puedes buscar con Ctrl+F.

Para crear o actualizar un banco, abre **Actions** en GitHub y elige una tarea. Necesitas permiso para ejecutar tareas en el repositorio o en tu propia copia. Los pasos están en la [guía de Actions](GITHUB_ACTIONS.md).

| Tarea | Campo que debes rellenar | Qué hace |
| --- | --- | --- |
| Actualizar un examen | URL del examen | Crea o renueva un banco, o sigue uno parcial. |
| Extraer exámenes por proveedor | Slug, por ejemplo `google-cloud` | Procesa un grupo de exámenes pendientes de ese proveedor. |
| Actualizar catálogo de proveedores | Slug o `all` | Renueva la lista de enlaces de exámenes. |

## Un paso más: qué pasa por dentro

![El ZIP trae una página para leer las preguntas, una carpeta para una IA y un informe de lo que falta.](docs/images/inside-zip.es.svg)

El ZIP trae `preguntas.html` para leer, la carpeta `para_ia` para una IA y un informe de lo que falta.

Una tarea corre sola cada día y atiende a los proveedores por turnos. Si el sitio niega el acceso, guarda lo que tenía y deja ese proveedor en pausa siete días. No se garantiza que el sitio permita la recopilación automática. Las respuestas vienen de la fuente y conviene revisarlas.

## Para profundizar

| Si quieres | Lee |
| --- | --- |
| Saber el horario, los límites y la validación | [Referencia](docs/reference.md) |
| Activar y usar las tareas | [Guía de Actions](GITHUB_ACTIONS.md) |
| Entender cómo se guardan los bancos | [Bancos](bancos/LEEME.md) |

## Contribuir

Propón un cambio con una solicitud en GitHub. Las pruebas están explicadas en la [referencia](docs/reference.md).

## Licencia

Todavía no se eligió una licencia, así que los derechos sobre el código siguen siendo de su autor. Las preguntas pertenecen a sus propios dueños.
