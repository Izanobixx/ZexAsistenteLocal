# overlay-ventana

## Qué
Zex deja de ser solo una CLI y aparece en pantalla como un fantasmita flotante de cristal: pequeño, transparente y tranquilo en una esquina. Con un atajo o un clic se despliega en un panel con el briefing del día, las entregas y los correos. No molesta, tiene personalidad y se adapta al escritorio que tenga detrás.

## Por qué
Es la épica E5 de SPEC.md. La CLI obliga a abrir una terminal y acordarse de los comandos. El overlay trae la información a la vista sin robar la atención, y es la cara del producto (portfolio).

## Criterios de aceptación
- CA1: Dado `zex overlay`, cuando se lanza, entonces aparece una ventana sin bordes, siempre encima, transparente, que no aparece en la barra de tareas y no le quita el foco a la ventana activa.
- CA2: Dado el fantasma en reposo, cuando el ratón no está encima, entonces los clics lo atraviesan y llegan a la ventana de debajo; al pasar el ratón por encima se vuelve interactivo.
- CA3: Dado el fantasma en reposo, entonces tiene una animación de respiración o flotación lenta y continua; nunca se queda estático ni se mueve tan rápido que distraiga.
- CA4: Dado `zex overlay --alternar` (la orden que el usuario asigna a una tecla en su escritorio), cuando se ejecuta con el overlay abierto, entonces el fantasma se despliega en panel o se recoge, con una animación de muelle (spring) de menos de 400 ms.
- CA5: Dado el panel desplegado, entonces muestra los tres bloques del briefing (entregas próximas, correos no leídos, ranking) leyendo las mismas funciones del núcleo que `zex briefing`, sin lógica propia (D-005).
- CA6: Dado un cambio de tema del sistema (claro u oscuro, color de acento), cuando ocurre con el overlay abierto, entonces el cristal, el texto y el brillo del borde se recolorean solos sin reiniciar. En Omarchy se usan los colores del tema activo; en Windows, el acento del sistema.
- CA7: Dado lo que hay detrás del fantasma, entonces el texto mantiene un contraste legible (WCAG AA) tanto sobre fondos claros como oscuros.
- CA8: Dado el fantasma, entonces tiene estados con expresión propia: reposo, pensando (mientras el LLM trabaja), aviso (hay algo nuevo: se asoma o rebota una vez) y dormido (modo no molestar). Cada estado se distingue sin leer texto.
- CA9: Dada una ventana a pantalla completa en primer plano, entonces el fantasma se oculta y vuelve al salir de ella.
- CA10: Dado `zex overlay` en Linux (Wayland con Hyprland, y X11) y en Windows 10 y 11, entonces funciona en todos; lo que dependa de la plataforma (transparencia, desenfoque, clics que atraviesan, tema) va detrás de una interfaz con una implementación por sistema (D-006).
- CA11: Dado un compositor que no desenfoca por sí mismo el fondo de una ventana (Hyprland sin regla), cuando se ejecuta `zex overlay --regla-compositor`, entonces imprime la regla de Hyprland que activa el desenfoque para Zex. Zex nunca edita la configuración del escritorio por su cuenta.

## Comportamiento del LLM (si aplica)
Este change no añade llamadas al LLM. El estado "pensando" solo refleja llamadas que ya existen en el núcleo.

## Permisos y datos
- Conectores: los mismos que `zex briefing`, en lectura. El overlay no envía, borra ni publica nada (D-001).
- Muestra en pantalla resúmenes de correos: con el modo no molestar o una pantalla compartida tiene que poder ocultarse al momento (el atajo de alternar sirve).

## Fuera de alcance
- Chat libre con Zex dentro del panel: es `overlay-chat`.
- Hotkey global registrada por la propia app: en Wayland depende del compositor; el usuario asigna `zex overlay --alternar` a la tecla que quiera.
- Arrastrar el fantasma con física, sonidos y skins: posibles extras para después.

## Notas de diseño para el arquitecto
- Estética "liquid glass": fondo desenfocado y tintado con el acento del entorno, borde con brillo especular que se mueve un poco con la animación, esquinas muy redondeadas, sombra suave. Nada de neón ni degradados morados genéricos (skill sin-slop).
- Animación jugosa: muelles con un poco de rebote, squash and stretch al aparecer y al recibir un aviso, 60 fps, y respetar la opción de reducir el movimiento del sistema.
- Personalidad: dos ojos que parpadean y miran hacia el ratón; microtextos cortos con el tono de Zex, sin emojis.
- Stack: PySide6 y Qt Quick (D-013).
