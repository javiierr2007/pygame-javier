# 🚀 Space Survival Invader - Proyecto Pygame

Juego arcade de supervivencia espacial en 2D desarrollado con **Python** y **Pygame** para **1 o 2 jugadores en local**. El proyecto parte de un juego base de esquivar obstáculos con 9 retos iniciales y amplía la experiencia con mecánicas completas estilo *Space Invaders*: disparos de jugadores, meteoritos giratorios que se parten, naves enemigas que disparan, fondo espacial en movimiento, efectos de sonido y un sistema de **4 niveles desbloqueables**.

---

## 🎥 Gameplay de demostración

https://github.com/javiierr2007/pygame-javier/raw/main/demostraci%C3%B3n_juego.mp4


---

> **Sobre los efectos de sonido:** Si creas una carpeta llamada `sounds/` junto a `game.py` y colocas dentro los archivos `shoot.wav`, `explosion.wav` y `damage.wav`, el juego los reproducirá automáticamente. Si no existen, el programa lo detecta de forma segura y sigue funcionando sin ningún error.

---

## 🕹️ Controles del juego

### Controles de los jugadores
| Acción | Jugador 1 (Nave Azul) | Jugador 2 (Nave Verde) |
| :--- | :---: | :---: |
| Mover arriba | Flecha `ARRIBA` | `W` |
| Mover abajo | Flecha `ABAJO` | `S` |
| Mover izquierda | Flecha `IZQUIERDA` | `A` |
| Mover derecha | Flecha `DERECHA` | `D` |
| Disparar láser | `ESPACIO` | `F` |

### Controles generales y de menú
| Acción | Tecla |
| :--- | :---: |
| Elegir nivel en el menú inicial | Flechas `ARRIBA` / `ABAJO` o teclas `1`–`4` |
| Iniciar nivel / Pasar al siguiente nivel | `ENTER` o `ESPACIO` |
| Pausar / Reanudar partida | `ESC` |
| Reintentar nivel actual (en Game Over) | `R` |
| Volver al menú principal (en Game Over / Nivel superado) | `ESC` |
| Subir velocidad del Jugador 1 | `M` |
| Bajar velocidad del Jugador 1 | `N` |

---

## 📂 Estructura de archivos del proyecto

El código está dividido en 4 archivos de Python organizados y comentados en inglés utilizando comandos sencillos de Pygame:

- **`game.py`**: Archivo principal. Contiene el bucle del juego a 60 FPS, el menú inicial de selección de niveles, los estados del juego (`menu`, `playing`, `level_clear`, `game_over`, `victory`), el HUD en pantalla, la detección de colisiones y el cronómetro de supervivencia de 1 minuto y 30 segundos.
- **`entities.py`**: Define las clases de los sprites del juego (`Player`, `PlayerBullet`, `Meteorite`, `EnemyShip` y `EnemyBullet`), incluyendo el dibujo de las naves espaciales, la rotación de los meteoritos, su división al recibir disparos y las máscaras de colisión.
- **`levels.py`**: Contiene la configuración de dificultad y colores de los **4 niveles** (`LEVELS`), la clase `ScrollingBackground` para el fondo espacial en movimiento y las funciones `load_unlocked_level()` y `save_unlocked_level()` para guardar el progreso en `progress.json`.
- **`sound_fx.py`**: Implementa la clase `SoundManager`, encargada de inicializar `pygame.mixer` y cargar y reproducir de forma segura los efectos de sonido.

---

## 📖 Explicación detallada de cada funcionalidad

### 1. Background de juego (`levels.py` y `game.py`)
Cada uno de los 4 niveles cuenta con su propia ambientación espacial definida en el diccionario `LEVELS` dentro de `levels.py`:
- **Nivel 1 (*Outer Belt*):** Espacio azul oscuro con estrellas azuladas.
- **Nivel 2 (*Crimson Nebula*):** Nebulosa rojiza/carmesí.
- **Nivel 3 (*Emerald Sector*):** Sector espacial verde esmeralda.
- **Nivel 4 (*Solar Core*):** Núcleo solar en tonos cálidos ámbar.

### 2. Jugador dispara y destruye meteoritos para conseguir puntos extras (`entities.py` y `game.py`)
- Ambos jugadores controlan una nave espacial dibujada mediante polígonos (`pygame.draw.polygon`) con alas, fuselaje, cabina y propulsor.
- El **Jugador 1** dispara con `ESPACIO` y el **Jugador 2** con `F`. Ambos cuentan con un *cooldown* de `260 ms` entre disparos.
- Al impactar un disparo contra un meteorito, este se destruye y suma puntos extras al marcador según su tamaño (`+5` puntos el grande, `+10` el mediano y `+15` el pequeño). Destruir una nave enemiga suma `+20` puntos extras.

### 3. Sonidos: Disparo, explosión de meteorito y daño (`sound_fx.py`)
La clase `SoundManager` gestiona los tres efectos de sonido solicitados mediante `pygame.mixer.Sound`:
- **Disparo (`shoot.wav`):** Suena cada vez que cualquiera de los dos jugadores dispara un láser.
- **Explosión de meteorito (`explosion.wav`):** Suena cuando un proyectil impacta y destruye o parte un meteorito o una nave enemiga.
- **Daño (`damage.wav`):** Suena cuando una nave jugadora recibe un impacto que provoca *Game Over* o cuando se intenta seleccionar en el menú un nivel bloqueado.

### 4. Meteoritos que giran y colisiones precisas (`entities.py` y `game.py`)
- Cada instancia de `Meteorite` se dibuja sobre una superficie transparente (`pygame.SRCALPHA`) y gira continuamente en cada fotograma mediante `pygame.transform.rotate(self.base_image, self.angle)`.
- Para evitar colisiones falsas con las esquinas vacías de las imágenes rotadas, cada sprite actualiza su máscara de píxeles con `pygame.mask.from_surface(self.image)` y todos los choques se comprueban con `pygame.sprite.collide_mask`.

### 5. Meteoritos que se parten (`entities.py` y `game.py`)
- Los meteoritos tienen 3 niveles de tamaño (`tier`):
  - **`tier = 3` (Grande):** Al recibir un disparo, llama al método `split()` y se parte en **2 meteoritos medianos** (`tier = 2`) que salen separados hacia la izquierda y hacia la derecha.
  - **`tier = 2` (Mediano):** Al recibir un disparo, se parte en **2 meteoritos pequeños** (`tier = 1`).
  - **`tier = 1` (Pequeño):** Al recibir un disparo, se destruye por completo.

### 6. Naves enemigas que disparan (`entities.py` y `game.py`)
- La clase `EnemyShip` aparece periódicamente en la parte superior de la pantalla según la frecuencia de cada nivel (`enemy_spawn_ms`).
- Desciende hasta su altura de patrulla, se mueve horizontalmente rebotando en los bordes izquierdo y derecho y dispara proyectiles rojos (`EnemyBullet`) hacia abajo mediante `try_shoot()`.

### 7. Fondo en movimiento (`levels.py`)
- La clase `ScrollingBackground` genera 80 estrellas con distintas posiciones y tamaños.
- En cada fotograma activo (`update()`), todas las estrellas bajan a la velocidad del nivel (`scroll_speed`) y reaparecen en la parte superior al salir por abajo, creando sensación de movimiento continuo por el espacio (y deteniéndose cuando el juego está en pausa).

### 8. Funcionalidad opcional: 4 niveles, 1 min 30 seg y menú con bloqueo (`levels.py` y `game.py`)
- **4 niveles progresivos:** Configurados del 1 al 4 en `LEVELS`, aumentando la velocidad de los meteoritos, la frecuencia de aparición y la cadencia de disparo de las naves enemigas.
- **Superar nivel tras 1 minuto y 30 segundos (`01:30`):** La constante `LEVEL_DURATION_SECONDS = 90` controla el tiempo activo de supervivencia (descontando el tiempo pausado con `ESC`). Al llegar a `01:30`, el nivel se da por superado (`level_clear`).
- **Menú inicial y desbloqueo secuencial:** Al abrir `game.py` aparece un menú con los 4 niveles. Solo se puede acceder al Nivel 1 al principio; al completar cada nivel se desbloquea el siguiente y el avance se guarda en `progress.json`.

---

## ✅ Retos base incluidos del proyecto anterior

Además de todas las novedades de *Space Invaders*, el juego mantiene los 9 retos originales integrados:
1. **Límites de pantalla:** Ningún jugador puede salirse por los bordes de la ventana (`800x600`).
2. **Obstáculos de tamaño variable:** Meteoritos de distintos tamaños y velocidades.
3. **Detección de colisiones:** Cualquier impacto de Jugador 1 o Jugador 2 con meteoritos, naves enemigas o disparos enemigos termina la partida.
4. **Pausa con `ESC`:** Congela el movimiento, los disparos, el fondo y el cronómetro de supervivencia.
5. **Reinicio rápido con `R`:** Permite volver a intentar el nivel actual tras un *Game Over*.
6. **Cronómetro en tiempo real:** Muestra el tiempo sobrevivido y el tiempo restante para completar el nivel.
7. **Dificultad progresiva dentro del nivel:** Cada 10 puntos se reduce el tiempo de aparición de meteoritos hasta un límite mínimo.
8. **Ajuste de velocidad de P1 (`M` / `N`):** Permite subir o bajar la velocidad de la nave azul entre 2 y 12 tanto jugando como en pausa.
9. **Récord de puntuación (`High Score`):** Conserva la máxima puntuación obtenida durante la sesión.