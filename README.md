# SO-101: recoge el cubo del color que le pides

Cuatro cubos de colores en la mesa y un panel con cuatro botones. Pulsas «azul» y el brazo **SO-101** busca el cubo azul, lo coge y lo deja en el recuadro azul. Mira por dos cámaras y decide los movimientos con **pi0.5**, un modelo de visión, lenguaje y acción, ejecutado con **LeRobot**.

Se entrenó con 100 demostraciones hechas a mano con un segundo brazo. En el robot acertó **11 de 11** pruebas (azul 5, rojo 2, amarillo 2, verde 2), con el modelo en otro ordenador conectado por red. Con todo en el mismo ordenador, como aquí, aún no se ha medido.

- Modelo: [`Panchesco4/pi05_so101_colores`](https://huggingface.co/Panchesco4/pi05_so101_colores)
- Datos: [`Panchesco4/so101_colores`](https://huggingface.co/datasets/Panchesco4/so101_colores)

> El modelo conoce esta mesa, este tapete, estos cubos y estas posiciones de cámara. En otro montaje puede fallar.

## Usar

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
| USB de la cámara de la pinza | Al USB del ordenador con la pegatina **PINZA** |
| USB de la cámara de arriba | Al USB del ordenador con la pegatina **ARRIBA** |

**¿No hay pegatinas, o es la primera vez en este ordenador?** Enchufa cada cámara en el USB que quieras, directa y sin hub, y pega esto en una terminal (`Ctrl+Alt+T`). Te va diciendo qué cámara desenchufar y enchufar, y se queda con el puerto de cada una:
```
cd ~/so101-pi05-cubos-por-color && bash iniciar.sh conectar
```
Después pon las pegatinas. Solo se repite si cambias una cámara de puerto.

### 3. Encender

Abre una terminal (`Ctrl+Alt+T`), pega esto y pulsa Enter:
```
cd ~/so101-pi05-cubos-por-color && bash iniciar.sh
```
Se abre el panel. Arriba salen el brazo y las dos cámaras: verde, conectado; rojo, falta enchufarlo. Cuando están los tres, sigue solo y carga el modelo, que tarda un minuto o dos. Con **«Listo»** ya puedes pedir un color.

### 4. Pedir colores

- Pulsa un botón o escríbelo: «coge el cubo azul».
- El robot no avisa al terminar. Cuando deje el cubo, pide otro color o pulsa **Parar y volver a reposo**.
- No cambies de color con un cubo en la pinza: vuelve a reposo y lo suelta por el camino.

### 5. Apagar

Pulsa **Cerrar**. El brazo vuelve a reposo y después se queda sin fuerza. Desenchufa al final.

### Seguridad

Nadie dentro del alcance del brazo mientras esté encendido. **«Parar» no es una parada de emergencia**, porque el brazo se mueve para volver. Para cortar en seco, quita la corriente del brazo: se quedará sin fuerza y caerá. También cae si una cámara se suelta en marcha, porque sin imagen no puede volver a reposo.

## Si algo falla

| Qué ves | Qué hacer |
|---|---|
| Una cámara en rojo, pero está enchufada | Está en otro puerto. Cámbiala al suyo, o pulsa Cerrar, pasa `bash iniciar.sh conectar` y después `bash iniciar.sh` |
| Una cámara se pone en rojo durante el uso | Se ha soltado el cable. **No metas la mano: el brazo puede caer.** Pulsa Cerrar, enchúfala y lanza otra vez `iniciar.sh` |
| «El brazo no responde» | La fuente del brazo está apagada o suelta |
| Va siempre al cubo equivocado | Las cámaras están cambiadas: pulsa Cerrar, pasa `bash iniciar.sh conectar` y después `bash iniciar.sh` |
| Baja al lado del cubo | La cámara de arriba o el tapete se han movido, o la luz es muy distinta |
| «Se ha parado por un error» | Aparta las manos y pulsa Cerrar. El motivo está en la terminal. Después vuelve a lanzar `iniciar.sh` |

## Instalar

Una sola vez y con internet. Después no hace falta conexión.

**Hace falta:** Ubuntu 24.04, gráfica NVIDIA de 12 GB o más, unos 25 GB libres, un SO-101 y dos cámaras USB que den 640×480 a 30 fps en MJPG.

Abre una terminal (`Ctrl+Alt+T`) y pega los bloques **de uno en uno**, esperando a que acabe cada uno. Los que empiezan por `sudo` piden la contraseña del ordenador, que no se ve mientras la escribes.

**1. Preparar Ubuntu**

Comprueba la gráfica. Tiene que salir una tabla con su nombre:
```
nvidia-smi
```
Si no sale, instala el driver con `sudo ubuntu-drivers install`, reinicia y vuelve a probar.

Instala git y da permiso para usar el brazo:
```
sudo apt install -y git wget && sudo usermod -aG dialout $USER
```
**Reinicia el ordenador** para que valga el permiso.

**2. LeRobot**

Instala Miniforge (sáltatelo si ya existe la carpeta `~/miniforge3`):
```
wget -O /tmp/miniforge.sh https://github.com/conda-forge/miniforge/releases/latest/download/Miniforge3-Linux-x86_64.sh && bash /tmp/miniforge.sh -b -p ~/miniforge3
```
Instala LeRobot (sáltatelo si ya tienes un entorno `lerobot` con la versión 0.7.0):
```
source ~/miniforge3/etc/profile.d/conda.sh && conda create -y -n lerobot python=3.12 && conda activate lerobot && pip install 'lerobot[pi,feetech,dataset]==0.7.0'
```
No lo actualices: el panel lee los mensajes de la 0.7.0.

**3. Este repositorio, el modelo y el tokenizer**

Descarga el repositorio y entra en su carpeta:
```
cd ~ && git clone https://github.com/Bravo-Robots/so101-pi05-cubos-por-color && cd so101-pi05-cubos-por-color
```
Descarga el modelo (9,4 GB, sin cuenta):
```
source ~/miniforge3/etc/profile.d/conda.sh && conda activate lerobot && hf download Panchesco4/pi05_so101_colores --local-dir modelo
```
El tokenizer convierte la frase en números. Es de Google y pide aceptar su licencia en [su página](https://huggingface.co/google/paligemma-3b-pt-224) con una cuenta de Hugging Face. Si ya lo tienes en otro equipo, copia su carpeta `tokenizer` dentro de esta y sáltate los tres bloques siguientes.

Entra con tu cuenta (te pedirá un token):
```
hf auth login
```
Descárgalo:
```
hf download google/paligemma-3b-pt-224 tokenizer.json tokenizer_config.json special_tokens_map.json tokenizer.model --local-dir tokenizer
```
Sal de tu cuenta:
```
hf auth logout
```
En los dos casos, dile al modelo dónde está:
```
sed -i "s#google/paligemma-3b-pt-224#$PWD/tokenizer#" modelo/*.json
```
No muevas la carpeta después de este paso.

**4. Las cámaras.** Las dos son iguales y el ordenador solo las distingue por el puerto, así que hay que decirle una vez cuál es cuál. Está explicado en [Enchufar los cables](#2-enchufar-los-cables).

**5. La calibración.** Con el brazo de este proyecto **no hay que hacer nada**: ya va en `calibracion/seguidor.json`, y `iniciar.sh` comprueba que coincide. Si avisa de que no coincide, o usas otro brazo, mira [Calibración](#calibración).

Con todo instalado, sigue en [Usar](#usar).

## Calibración

La calibración le dice a LeRobot dónde está el centro y hasta dónde llega cada articulación. Se guarda en dos sitios, los motores y `calibracion/seguidor.json`, y tienen que coincidir. **No recalibres este brazo si funciona**: el modelo aprendió con esta calibración y con otra puede fallar al coger.

Cierra el panel antes de empezar. Durante la calibración los motores se quedan sin fuerza: **sujeta el brazo**.

### Es el brazo de siempre, pero avisa de que no coincide

Alguien ha cambiado la calibración de los motores. Esto les devuelve la del archivo:
```
source ~/miniforge3/etc/profile.d/conda.sh && conda activate lerobot && cd ~/so101-pi05-cubos-por-color && lerobot-calibrate --robot.type=so101_follower --robot.id=seguidor --robot.calibration_dir=calibracion --robot.port=/dev/serial/by-id/usb-1a86_USB_Single_Serial_5B3E090058-if00
```
Cuando pregunte `Press ENTER to use provided calibration file…`, pulsa **Enter** sin escribir nada.

### Es otro brazo

1. Enchufa solo ese brazo y mira su nombre:
```
ls /dev/serial/by-id/
```
2. Abre `iniciar.sh` y pon ese nombre en la línea `BRAZO=/dev/serial/by-id/…`, al principio.
3. Lanza la calibración con ese mismo nombre al final, en lugar de `<TU_BRAZO>`:
```
source ~/miniforge3/etc/profile.d/conda.sh && conda activate lerobot && cd ~/so101-pi05-cubos-por-color && lerobot-calibrate --robot.type=so101_follower --robot.id=seguidor --robot.calibration_dir=calibracion --robot.port=/dev/serial/by-id/<TU_BRAZO>
```
4. Cuando pregunte `Press ENTER to use provided calibration file…`, **escribe `c` y pulsa Enter**. Con Enter a secas le grabaría la calibración del brazo anterior.
5. Coloca a mano todas las articulaciones en el centro de su recorrido, como en el dibujo que sale en la terminal, y pulsa Enter.
6. Mueve a mano cada articulación, de una en una, de un tope al otro: base, hombro, codo, muñeca arriba y abajo, y pinza. El giro de la muñeca no hace falta. Pulsa Enter al terminar.
7. Lanza `bash iniciar.sh` para comprobar que ya no avisa.

El modelo se entrenó con un solo brazo: con otro, aunque esté bien calibrado, puede acertar menos.

## Archivos

| Archivo | Qué hace |
|---|---|
| `iniciar.sh` | Comprueba las conexiones, carga el modelo y abre el panel. Los ajustes están al principio |
| `panel.py` | El panel. `python3 panel.py --probar` comprueba su lógica sin robot |
| `calibracion/` | Calibración del brazo |
| `imagenes/` | Las fotos de este README |

## Licencias
El modelo deriva de pi0.5 (Physical Intelligence) y de Gemma: se usa bajo los [términos de Gemma](https://ai.google.dev/gemma/terms). LeRobot es de Hugging Face (Apache 2.0).
