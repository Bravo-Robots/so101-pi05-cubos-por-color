# Cubos por color con SO-101 y pi0.5

Hay cuatro cubos de colores en la mesa. Pulsas «verde» en la pantalla y el brazo busca el cubo verde, lo coge y lo deja en su recuadro. Nadie ha programado esos movimientos: **los aprendió copiando 100 demostraciones hechas a mano**.

![El brazo coge el cubo verde entre cuatro y lo deja en su recuadro](imagenes/demo_colores_verde.gif)

*El robot solo, sin nadie manejándolo (GIF al doble de velocidad).*

**¿Por dónde empiezo?**
- **Ya está instalado en este ordenador:** ve a [Usar](#usar).
- **Es la primera vez:** mira [qué hace falta](#qué-hace-falta) y después [Instalar](#instalar).

## Cómo funciona

El robot mira por dos cámaras, lee el color que le pides y decide cómo moverse. Intervienen tres cosas:

- **SO-101:** el brazo, un modelo abierto que se puede imprimir en 3D.
- **pi0.5:** la inteligencia artificial que decide los movimientos. Entiende imágenes y órdenes escritas, y se ha [entrenado para esta tarea](https://huggingface.co/Panchesco4/pi05_so101_colores).
- **LeRobot:** el programa, gratuito y abierto, que conecta la inteligencia artificial con las cámaras y el brazo.

En las pruebas acertó **11 de 11** (azul 5, rojo 2, amarillo 2, verde 2). Esas pruebas se hicieron con dos ordenadores. Esta versión necesita **uno solo**, pero con el robot aún no se ha probado: puede haber algo que ajustar.

## Usar

Con todo ya instalado, estos son los pasos de cada vez.

### 1. Preparar la mesa

1. Pon el tapete con el **triángulo blanco** del lado del brazo y el **icono de la cámara** del lado del soporte de la cámara de arriba.
2. Pon los 4 cubos dentro del **rectángulo blanco del centro**, separados entre sí. Da igual el orden.
3. Deja el brazo plegado, en reposo, y con la pinza vacía.

Así tiene que verse desde cada cámara:

| Cámara de arriba | Cámara de la pinza |
|---|---|
| ![El tapete entero, con los cuatro cubos en el rectángulo central](imagenes/camara_arriba.jpg) | ![Las dos puntas naranjas de la pinza y el triángulo blanco del tapete](imagenes/camara_pinza.jpg) |
| Está en el soporte y ve el tapete entero | Va montada en el brazo y ve las puntas de la pinza |

### 2. Enchufar los cables

| Cable | Dónde va |
|---|---|
| Fuente del brazo | Del brazo a un enchufe de la pared |
| USB del brazo | A cualquier USB del ordenador |
| USB de la cámara que va **en el brazo** | Al USB del ordenador con la pegatina **PINZA** |
| USB de la cámara que va **en el soporte** | Al USB del ordenador con la pegatina **ARRIBA** |

**¿El ordenador no tiene esas pegatinas?** Entonces nadie le ha dicho todavía cuál es cada cámara. Se hace una vez:
1. Enchufa cada cámara en el USB que quieras del ordenador, sin ladrones ni adaptadores USB de por medio.
2. Abre una terminal (`Ctrl+Alt+T`), pega esto y haz lo que te vaya pidiendo:
```
cd ~/so101-pi05-cubos-por-color && bash iniciar.sh conectar
```
3. Pon una pegatina en cada USB, **PINZA** y **ARRIBA**. Si algún día las cambias de sitio, repite estos pasos.

### 3. Encender

Abre una terminal (`Ctrl+Alt+T`), pega esto y pulsa Enter:
```
cd ~/so101-pi05-cubos-por-color && bash iniciar.sh
```
Se abre el panel en el navegador. Arriba salen el brazo y las dos cámaras: en verde, conectado; en rojo, falta enchufarlo. Cuando están los tres, sigue solo y tarda un minuto o dos en prepararse. Con **«Listo»** ya puedes pedir un color:

![El panel: estado, conexiones, cuatro botones de color, botón para hablar, cuadro para escribir, parar y cerrar](imagenes/panel.png)

Deja la terminal abierta mientras uses el robot.

### 4. Pedir colores

- Pulsa un botón, escríbelo («coge el cubo azul») o dilo: pulsa **🎤 Hablar**, di el color y calla. Al segundo de silencio lo manda y debajo sale lo que ha oído. La primera vez, el navegador pide permiso para el micrófono. La voz se entiende en este ordenador, sin internet, y hay que instalarla antes ([paso 7](#instalar)).
- **Parar no va por voz:** si no te entiende o tarda, el brazo seguiría. Para eso está el botón.
- **Varios seguidos:** escribe «rojo, azul y verde» y los hace en ese orden. No hay tiempo límite: si falla, puede reintentar. Cuando ve por el brazo que ha dejado un cubo y ha vuelto, pasa por reposo y va a por el siguiente. Con el último hace como con un solo color. **Parar** anula lo que quedaba, y una orden nueva sustituye a la secuencia.
- Si con un cubo ya dejado se queda quieto y no pasa al siguiente, no ha visto el final: pulsa **Parar** y pide los que faltan.
- El panel no avisa al terminar: lo ves tú, cuando el cubo está en su recuadro y el brazo se ha retirado. Entonces pide otro color o pulsa **Parar y volver a reposo**.
- No cambies de color con un cubo en la pinza: vuelve a reposo y lo suelta por el camino.

### 5. Apagar

Pulsa **Cerrar**. El brazo vuelve a reposo y después se queda sin fuerza. Desenchufa al final.

### Seguridad

Nadie dentro del alcance del brazo mientras esté encendido. **«Parar» no es una parada de emergencia**, porque el brazo se mueve para volver. Para cortar en seco, quita la corriente del brazo: se quedará sin fuerza y caerá. También cae si una cámara se suelta en marcha, porque sin imagen no puede volver a reposo.

### Si algo falla

| Qué ves | Qué hacer |
|---|---|
| Una cámara en rojo, pero está enchufada | Está en otro puerto. Cámbiala al USB de su pegatina. Si no hay pegatinas, pulsa Cerrar y sigue [estos pasos](#2-enchufar-los-cables) |
| Una cámara se pone en rojo durante el uso | Se ha soltado el cable. **No metas la mano: el brazo puede caer.** Pulsa Cerrar, enchúfala y lanza otra vez `iniciar.sh` |
| «El brazo no responde» | La fuente del brazo está apagada o suelta |
| Va siempre al cubo equivocado | Las cámaras están cambiadas una por otra. Pulsa Cerrar, ponlas cada una en su pegatina y vuelve a encender |
| Baja al lado del cubo | La cámara de arriba o el tapete se han movido, o la luz es muy distinta |
| «Falta el modelo», «Falta LeRobot» o «Falta el tokenizer» | El propio mensaje dice qué línea lanzar. Están en [Instalar](#instalar) |
| «La calibración del brazo no es la de este proyecto» | Mira [Calibración](#calibración) |
| «Se ha parado por un error» | Aparta las manos y pulsa Cerrar. El motivo está en la terminal. Después vuelve a lanzar `iniciar.sh` |

## Qué hace falta

| Pieza | Detalle |
|---|---|
| Brazo SO-101 | El de este proyecto, con su fuente y su cable USB. Con otro SO-101 no arranca sin [cambiar dos cosas](#otro-brazo) |
| 2 cámaras USB | Una montada en la pinza y otra en un soporte, mirando la mesa desde arriba. Vale casi cualquiera (640×480 a 30 fotogramas por segundo, en MJPG) |
| Tapete y 4 cubos | Los de las fotos: un cubo rojo, uno azul, uno verde y uno amarillo, y un recuadro de cada color en el tapete |
| Ordenador | Ubuntu 24.04 y tarjeta gráfica NVIDIA con 12 GB de memoria o más. Los 12 GB son un cálculo: aún no se ha probado |
| Espacio en disco | Unos 25 GB |

El modelo aprendió con esta mesa, este tapete, estos cubos y las cámaras en esta posición. Cuanto más cambie algo, más fallará.

## Instalar

Solo la primera vez, y con internet. Después no hace falta conexión.

Abre una terminal (`Ctrl+Alt+T`) y pega los bloques **de uno en uno**, esperando a que acabe cada uno.

**1. Comprueba la tarjeta gráfica.** Tiene que salir una tabla con su nombre:
```
nvidia-smi
```
Si no sale, pega `sudo ubuntu-drivers install`, reinicia y vuelve a probar.

**2. Prepara Ubuntu.** Son dos líneas, y solo se hacen una vez en cada ordenador. Piden la contraseña del ordenador, que no se ve mientras la escribes.

Instala `git` y `wget`, dos programas que se usan para descargar lo demás:
```
sudo apt install -y git wget
```
Da permiso a tu usuario para usar el brazo. Sin él, Ubuntu no deja que el programa le hable por el USB:
```
sudo usermod -aG dialout $USER
```
**Reinicia el ordenador** para que el permiso empiece a valer, y abre otra vez la terminal.

**3. Descarga este proyecto:**
```
cd ~ && git clone https://github.com/Bravo-Robots/so101-pi05-cubos-por-color
```

**4. Instala LeRobot,** el programa que mueve el brazo (unos 7 GB en disco):
```
cd ~/so101-pi05-cubos-por-color && bash instalar.sh lerobot
```
> **¿Ya tienes LeRobot?** Lanza esta línea igualmente. Instala la versión 0.7.0, la que necesita el panel, en un entorno aparte llamado `cubos`, y no toca el tuyo.

**5. Descarga el modelo,** el pi0.5 ya entrenado (9,4 GB), desde [Hugging Face](https://huggingface.co/Panchesco4/pi05_so101_colores). No hace falta cuenta:
```
cd ~/so101-pi05-cubos-por-color && bash instalar.sh modelo
```
> **¿Ya lo tienes en otro ordenador?** Copia su carpeta `modelo` dentro de `so101-pi05-cubos-por-color` y sáltate esta línea.

**6. Descarga el tokenizer,** una pieza de Google que convierte tus frases en números. Es gratis, pero Google pide aceptar su licencia:
1. Crea una cuenta en [huggingface.co](https://huggingface.co/join), o entra en la tuya.
2. Acepta la licencia en [esta página](https://huggingface.co/google/paligemma-3b-pt-224).
3. Crea una clave en [esta otra](https://huggingface.co/settings/tokens): **Create new token**, tipo **Read**. Cópiala, porque solo se enseña una vez.
4. Lanza esto. Cuando te pida la clave, pégala con `Ctrl+Mayús+V` y pulsa Enter. No se ve al pegarla, es normal:
```
cd ~/so101-pi05-cubos-por-color && bash instalar.sh tokenizer
```
> **¿Ya lo tienes en otro ordenador?** Copia su carpeta `tokenizer` dentro de `so101-pi05-cubos-por-color` y sáltate este paso.

**7. Órdenes por voz (opcional).** Instala Vosk, que entiende la voz sin internet, y su modelo de español (50 MB):
```
cd ~/so101-pi05-cubos-por-color && bash instalar.sh voz
```

Cada línea acaba con un **✓** si ha ido bien. Si algo se corta, vuelve a lanzar esa misma línea. Las grabaciones con las que se entrenó no hacen falta para usar el robot.

Con los tres primeros ✓, sigue en [Usar](#usar). La voz es opcional: sin ella, el botón Hablar te dice cómo instalarla.

## Calibración

**No toques esto si el robot funciona.** La calibración le dice al programa en qué posición está cada articulación, y tiene que ser la misma con la que aprendió. Ya viene en la carpeta `calibracion`, y se comprueba sola cada vez que enciendes.

Solo si sale «La calibración del brazo no es la de este proyecto», pulsa Cerrar y pega esto. Se la vuelve a poner:
```
cd ~/so101-pi05-cubos-por-color && bash iniciar.sh calibrar
```

### Otro brazo

El programa está preparado para un brazo concreto. Para usar otro SO-101 hay que cambiar:
1. **Su dirección USB:** la línea `BRAZO=` al principio de `iniciar.sh`. Con el brazo enchufado, `ls /dev/serial/by-id/*` te la dice.
2. **Su calibración:** se hace con la [guía de LeRobot](https://huggingface.co/docs/lerobot/so101) y se guarda como `calibracion/seguidor.json`.

Aun así, el modelo aprendió con el brazo original y puede fallar más.

## Archivos

| Archivo | Qué hace |
|---|---|
| `instalar.sh` | Instala LeRobot, el modelo, el tokenizer y la voz, cada uno con su línea. Solo la primera vez |
| `iniciar.sh` | Comprueba las conexiones, carga el modelo y abre el panel |
| `panel.py` | El panel con los botones de colores |
| `calibracion/` | La calibración del brazo |
| `imagenes/` | Las fotos de este README |

## Saber más

- [Cómo se grabó, se entrenó y se probó](https://github.com/FateEnjoyer/robot-aprendizaje-imitacion), con la comparación entre modelos.
- [El modelo](https://huggingface.co/Panchesco4/pi05_so101_colores) y [las 100 demostraciones](https://huggingface.co/datasets/Panchesco4/so101_colores), en Hugging Face.

## Licencias
El modelo deriva de pi0.5 (Physical Intelligence) y de Gemma: se usa bajo los [términos de Gemma](https://ai.google.dev/gemma/terms). LeRobot es de Hugging Face (Apache 2.0). Vosk y su modelo de español son de Alpha Cephei (Apache 2.0).
