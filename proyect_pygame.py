#--- Importamos la librería pygame y sus módulos necesarios ---
from pygame import * 
import random #libreria random
from json import * #libreria json
init() #inicializa pygame

#--- Encabezado principal ---
window = display.set_mode((1100, 600)) #ventana
display.set_caption('The Hauted House') #título de la ventana
# Nota meti las imagenes en una carpeta llamada assets, para que sea mas comodo
# pero no estaran las imagenes, asi como lo tienes aqui, la debes llamar con el nombre de la carpeta antes
# ejemplo assets/background.jpg, assets/principal_menu_bg.jpg, etc.
background = transform.scale(image.load('assets/background.jpg'), (1100, 600)) #fondo de pantalla

#gestion de FPS por segundo
clock = time.Clock() #reloj interno
FPS = 60 #frames por segundo

#--- Clase de Sprites ---
class Character(sprite.Sprite):
    def __init__(self,image_path, x, y, width, height, speed): #caracteristicas de los personajes y elementos del juego6
        super().__init__() #clase padre
        # te voy a a crear una variable de la ruta, para que no modificar todo
        urlPath = 'assets/' + image_path #ruta de la imagen
        # debes hacer los mismo con los sonidos
        self.image = transform.scale(image.load(urlPath), (width, height)) #se carga la imagen y sus elementos
        self.rect = self.image.get_rect() #se obtiene el rectángulo del sprite
        self.rect.topleft = (x, y) #se establece la posición del sprite
        self.speed = speed #velocidad del sprite
        
    #Métodos de la clase Character
    def draw(self): #Dibuja la imagen en la ventana
        window.blit(self.image, self.rect) #se dibuja el sprite en la ventana con sus coordenadas
        
    def update(self): #se actualiza la posición del sprite según su velocidad
        if self.speed: #si tiene velocidad
            self.rect.x += self.speed #se actualiza la posición del sprite según su velocidad en el eje x
        
    def remove(self): #elimina el sprite de la pantalla
        self.image = Surface((0, 0)) #cambia la imagen a una superficie vacía
        self.rect = self.image.get_rect() #actualiza el rectángulo del sprite
        
  
#--- Personajes y elementos del juego ---

#Primera escena del juego: menú principal
menu_principal = Character('principal_menu_bg.jpg', 93, 0, 916, 600, 0) #fondo del menu principal
button_play = Character('button_play.png', 470, 450, 160, 48, 0) #botón de jugar
button_exit = Character('button_exit.png', 470, 510, 160, 48, 0) #botón de salir
title = Character('title.png', 340, 45, 400, 400, 0) #título del juego
escen_1 = True #variable para controlar la transición a la primera escena

#Segunda escena del juego: la casa embrujada
haunted_house = Character('house_bg.jpg', 120, 0, 855, 600, 0) #fondo de la casa embrujada
text_box = Character('text_box.png', 280, 200, 540, 190, 0) #caja de texto para diálogos
font_text = font.SysFont('Arial', 24) #fuente para el texto de los diálogos
dialogue_text = font_text.render('¡Bienvenido!, Hazle click a los fantasmas para eliminarlos', True, (255, 255, 255)) #texto del diálogo
dialogue_text2 = font_text.render('Buena suerte!', True, (255, 255, 255)) #texto del diálogo
dialogue_text3 = font_text.render('(Presiona ESPACIO para continuar)', True, (255, 255, 255)) #texto del diálogo
escen_2 = False #variable para controlar la transición a la segunda escena

#tercera escena del juego: los fantasmas
heart1 = Character('heart.png', 530, 60, 50, 50, 0) #corazón 1
heart2 = Character('heart.png', 530, 230, 50, 50, 0) #corazón 2
heart3 = Character('heart.png', 530, 440, 50, 50, 0) #corazón 3
hearts = [heart1, heart2, heart3] #lista de corazones
score = Character('score.png', 120, 0, 120, 50, 0) #puntuación
points_value = 0 #puntos
points = font_text.render(str(points_value), True, (255, 255, 255)) #puntos iniciales
escen_3 = False #variable para controlar la transición a la tercera escena

#cuarta escena del juego: Game Over
text_box_go = Character('game_over_bg.png', 120, 0, 855, 600, 0) #caja de texto para Game Over
game_over = Character('game_over_logo.png', 340, 45, 410, 260, 0) #pantalla de Game Over
button_retry = Character('button_retry.png', 470, 450, 160, 50, 0) #botón de reintentar
dieds = 0 #contador de muertes
max_score = font_text.render('Max Score: 0', True, (255, 255, 255)) #texto de puntuación máxima
score_total = font_text.render('Score: 0', True, (255, 255, 255)) #texto de puntuación total
escen_4 = False #variable para controlar la transición a la cuarta escena


#--- Gestión de fantasmas ---

ghosts = [] # Lista para fantasmas generados dinámicamente

# Parámetros de spawn infinito
SPAWN_INTERVAL_MS = 4000  # spawn cada 4000 ms (4 segundos)
last_spawn_time = 0 #tiempo del spawn

# Puntos de spawn para fantasmas que van hacia la derecha (a la izquierda de la ventana)
SPAWN_X = 120  # x inicial fuera de la pantalla por la izquierda
SPAWN_POINTS_RIGHT = [ (SPAWN_X, 20), (SPAWN_X, 180), (SPAWN_X, 430) ] #Puntos de spawn para los fantasmas de la derecha

# Puntos de spawn para fantasmas que van hacia la izquierda (a la derecha de la ventana)
SPAWN_X_RIGHT = 870  # x inicial fuera de la pantalla por la derecha
SPAWN_POINTS_LEFT = [ (SPAWN_X_RIGHT, 20), (SPAWN_X_RIGHT, 180), (SPAWN_X_RIGHT, 430) ] #Puntos de spawn para los fantasmas de la izquierda

# Escalado de velocidad con el tiempo (solo mediante este mecanismo)
SPEED_INCREASE_INTERVAL_MS = 20000  # cada 20 segundos aumenta la velocidad base
SPEED_INCREASE_PER_INTERVAL = 1     # unidades de velocidad añadidas por intervalo
scene3_start_time = None            # se establecerá al entrar en escena 3


# Funciones para spawn infinito de fantasmas con aplicación de bonus de velocidad
def spawn_ghost_right_infinite():
    x, y = random.choice(SPAWN_POINTS_RIGHT) #coordenadas de spawn para fantasmas que van hacia la derecha
    base_speed = 1  # velocidad base para fantasmas que van hacia la derecha
    try:
        g = Character('ghost-right.png', x, y, 100, 130, base_speed) #creamos el fantasma de la derecha
        g.base_speed = base_speed # Guardamos la velocidad base para poder aumentarla sólo por el mecanismo temporal
        # Al crear el fantasma aplicamos el bonus actual si la escena ya empezó
        if scene3_start_time is not None: #si la escena 3 ya empezó, calculamos el bonus de velocidad
            elapsed = time.get_ticks() - scene3_start_time #tiempo transcurrido desde que empezó la escena 3
            bonus = (elapsed // SPEED_INCREASE_INTERVAL_MS) * SPEED_INCREASE_PER_INTERVAL #calculamos el bonus de velocidad según el tiempo transcurrido
            g.speed = g.base_speed + bonus #aplicamos el bonus de velocidad al fantasma
        ghosts.append(g) #agregamos el fantasma a la lista de fantasmas
    except Exception as ex: 
        print(f"Error al crear fantasma de la derecha: {ex}") #en caso de que ocurra un error al crear el fantasma, se imprime el error en la consola

# Función para spawn infinito de fantasmas con aplicación de bonus de velocidad
def spawn_ghost_left_infinite():
    x, y = random.choice(SPAWN_POINTS_LEFT) #coordenadas de spawn para fantasmas que van hacia la izquierda
    base_speed = 1 # velocidad base para fantasmas que van hacia la izquierda
    try:
        g = Character('ghost-left.png', x, y, 100, 130, -base_speed) #creamos el fantasma de la izquierda con velocidad negativa para que se mueva hacia la izquierda
        # Guardamos la velocidad base como magnitud positiva y la dirección como -1
        g.base_speed = base_speed # Guardamos la velocidad base para poder aumentarla sólo por el mecanismo temporal
        g.direction = -1 # Guardamos la dirección para determinar el signo de la velocidad
        # Al crear el fantasma aplicamos el bonus actual si la escena ya empezó
        if scene3_start_time is not None: #si la escena 3 ya empezó, calculamos el bonus de velocidad
            elapsed = time.get_ticks() - scene3_start_time #tiempo transcurrido desde que empezó la escena 3
            bonus = (elapsed // SPEED_INCREASE_INTERVAL_MS) * SPEED_INCREASE_PER_INTERVAL #calculamos el bonus de velocidad según el tiempo transcurrido
            g.speed = - (g.base_speed + bonus) #aplicamos el bonus de velocidad al fantasma con signo negativo para que se mueva hacia la izquierda
        ghosts.append(g) #agregamos el fantasma a la lista de fantasmas
    except Exception as ex:
        print(f"Error al crear fantasma izquierdo: {ex}") #en caso de que ocurra un error al crear el fantasma, se imprime el error en la consola

#--- Música de fondo ---

url = 'assets/' #ruta de la carpeta de assets
mixer.music.load(url + 'gameplay_bg.mp3') #carga la música de fondo
mixer.music.play(-1) #reproduce la música en bucle
kill_sound = mixer.Sound(url + 'kill.mp3') #carga el sonido de matar fantasmas
heart_sound = mixer.Sound(url + 'broken_heart.mp3') #carga el sonido de recoger corazón
game_over_sound = mixer.Sound(url + 'game_over.mp3') #carga el sonido de Game Over
click = mixer.Sound(url + 'click_button.mp3') #carga el sonido de click


#--- Bucle principal del juego ---

game = True #variable para controlar el bucle principal del juego
while game: #bucle principal del juego
    
    #--- Esenas del Juego ---
    
    window.blit(background, (0, 0))#se dibuja la pantalla de inicio
    if escen_1 == True: #si se ha activado la primera escena
        menu_principal.draw() #dibuja el fondo del menú principal
        button_play.draw() #dibuja el botón de jugar
        button_exit.draw() #dibuja el botón de salir
        title.draw() #dibuja el título del juego
        
    if escen_2 == True: #si se ha activado la transición a la segunda escena
        haunted_house.draw() #dibuja el fondo de la casa embrujada
        text_box.draw() #dibuja la caja de texto para diálogos
        window.blit(dialogue_text, (300, 220)) #dibuja el texto del diálogo
        window.blit(dialogue_text2, (300, 260)) #dibuja el texto del diálogo
        window.blit(dialogue_text3, (300, 340)) #dibuja el texto del diálogo
        
    if escen_3 == True: #si se ha activado la transición a la tercera escena
        # Spawn infinito: crear nuevos fantasmas cada cierto intervalo
        now = time.get_ticks() #obtenemos el tiempo actual en milisegundos
        
        # Calcular bonus de velocidad según el tiempo desde que empezó la escena 3
        if scene3_start_time is not None: #si la escena 3 ya empezó, calculamos el bonus de velocidad
            elapsed = now - scene3_start_time #tiempo transcurrido desde que empezó la escena 3
            bonus = (elapsed // SPEED_INCREASE_INTERVAL_MS) * SPEED_INCREASE_PER_INTERVAL #calculamos el bonus de velocidad según el tiempo transcurrido
        else:
            bonus = 0 #si la escena 3 no ha empezado, no hay bonus de velocidad

        if now - last_spawn_time >= SPAWN_INTERVAL_MS: #si ha pasado el intervalo de tiempo para generar nuevos fantasmas
            # Generamos ambos tipos: uno hacia la derecha y otro hacia la izquierda
            spawn_ghost_right_infinite() #generamos un fantasma que se mueve hacia la derecha
            spawn_ghost_left_infinite() #generamos un fantasma que se mueve hacia la izquierda
            last_spawn_time = now #actualizamos el tiempo del último spawn

        # Actualizar y dibujar fantasmas generados; aplicar bonus de velocidad y eliminarlos al salir de pantalla
        for g in ghosts[:]: #por cada fantasma en la lista de fantasmas
            # Determinar signo según dirección (por defecto 1 = derecha)
            sign = getattr(g, 'direction', 1) #si el fantasma tiene atributo 'direction', usamos su valor; si no, asumimos que va hacia la derecha
            if hasattr(g, 'base_speed'): #si el fantasma tiene atributo 'base_speed', aplicamos el bonus de velocidad
                g.speed = sign * (g.base_speed + bonus) #aplicamos el bonus de velocidad al fantasma según su dirección
            g.update() #actualiza la posición del fantasma según su velocidad
            g.draw() #dibuja el fantasma en la ventana
            # Eliminación según dirección
            if sign == 1: #si el fantasma se mueve hacia la derecha
                if g.rect.left > 870: #si el fantasma se sale por la derecha de la pantalla
                    ghosts.remove(g) #elimina el fantasma de la lista de fantasmas
            else: 
                if g.rect.right < 230: #si el fantasma se sale por la izquierda de la pantalla
                    ghosts.remove(g) #elimina el fantasma de la lista de fantasmas
                    
            for h in hearts[:]: #verifica si el fantasma colisiona con algún corazón
                if g.rect.colliderect(h.rect): #si el fantasma colisiona con algún corazón
                    try:
                        h.remove() #elimina el corazón colisionado
                        hearts.remove(h) #elimina el corazón de la lista de corazones
                        heart_sound.play() #reproduce el sonido de recoger corazón
                        dieds += 1 #incrementa el contador de muertes
                    except Exception:
                        pass
                    break  # Salir del bucle de corazones después de una colisión
                
        # Dibuja los elementos fijos de la escena 3 (corazones y puntuación)
        heart1.draw() #dibuja el corazón 1
        heart2.draw() #dibuja el corazón 2
        heart3.draw() #dibuja el corazón 3
        score.draw() #dibuja la puntuación
        window.blit(points, (150, 10)) #dibuja los puntos obtenidos
                
    if escen_4 == True: #si se ha activado la transición a la cuarta escena
        text_box_go.draw() #dibuja la caja de texto para Game Over
        game_over.draw() #dibuja la pantalla de Game Over
        button_retry.draw() #dibuja el botón de reintentar
        button_exit.draw() #dibuja el botón de salir
        mixer.music.stop() #detiene la música de fondo
        game_over_sound.play() #reproduce el sonido de Game Over
        score_total = font_text.render(f'Score: {points_value}', True, (255, 255, 255)) #actualiza el texto de puntuación total
        window.blit(score_total, (490, 380)) #dibuja la puntuación total
        
        with open(url + 'max_score.json', 'r', encoding="utf-8") as f: #abre el archivo de puntuación máxima
            data = load(f) #carga los datos del archivo de puntuación máxima
            max_score_value = data.get('max_score', 0) #obtiene la puntuación máxima del archivo, si no existe, se establece en 0
            
        with open(url + 'max_score.json', 'w', encoding="utf-8") as f: #abre el archivo de puntuación máxima en modo escritura
            data = {'max_score': max(points_value, max_score_value)} #actualiza la puntuación máxima si es mayor que la anterior
            dump(data, f) #guarda los datos en el archivo de puntuación máxima
            max_score_value = data['max_score'] #actualiza el valor de la puntuación máxima
        max_score = font_text.render(f'Max Score: {max_score_value}', True, (255, 255, 255)) #actualiza el texto de puntuación máxima
        window.blit(max_score, (490, 340)) #dibuja la puntuación máxima
    
    #--- Gestión de eventos ---
    
    if mouse.get_pressed()[0]: #si se hace clic con el botón izquierdo del mouse
        if button_play.rect.collidepoint(mouse.get_pos()) and escen_1 == True: #si el mouse está sobre el botón de jugar
            click.play() #reproduce el sonido de click
            escen_1 = False #desactiva la primera escena
            escen_2 = True #activa la transición a la segunda escena
      
        elif button_exit.rect.collidepoint(mouse.get_pos()) and escen_1 == True: #si el mouse está sobre el botón de salir
            click.play() #reproduce el sonido de click
            game = False #termina el bucle principal del juego
            mixer.music.stop() #detiene la música de fondo
            
        elif button_retry.rect.collidepoint(mouse.get_pos()) and escen_4 == True: #si el mouse está sobre el botón de reintentar
            click.play() #reproduce el sonido de click
            # Reiniciar variables y estados para volver a la escena 3
            escen_4 = False #desactiva la cuarta escena
            escen_3 = True #activa la transición a la tercera escena
            dieds = 0 #reinicia el contador de muertes
            # Reiniciar puntos y actualizar el texto de puntuación
            points_value = 0 #reinicia los puntos
            points = font_text.render(str(points_value), True, (255, 255, 255)) #actualiza el texto de puntuación
            # Restaurar corazones eliminados
            heart1 = Character('heart.png', 530, 60, 50, 50, 0) #corazón 1
            heart2 = Character('heart.png', 530, 230, 50, 50, 0) #corazón 2
            heart3 = Character('heart.png', 530, 440, 50, 50, 0) #corazón 3
            hearts = [heart1, heart2, heart3] #lista de corazones
            ghosts.clear() # Limpiar fantasmas existentes
            scene3_start_time = None  # Reiniciar tiempo de inicio de la escena 3
            last_spawn_time = 0  # Reiniciar contador de spawn
            mixer.music.play(-1) #reproduce la música de fondo nuevamente
            
        elif button_exit.rect.collidepoint(mouse.get_pos()) and escen_4 == True: #si el mouse está sobre el botón de salir
            click.play() #reproduce el sonido de click
            game = False #termina el bucle principal del juego
            mixer.music.stop() #detiene la música de fondo
            game_over_sound.stop() #detiene el sonido de Game Over si estaba sonando
    
    
    if key.get_pressed()[K_SPACE] and escen_2 == True: #si se presiona la tecla ESPACIO y se ha activado la transición a la segunda escena
        text_box.remove() #elimina la caja de texto para diálogos
        dialogue_text = font_text.render('', True, (255, 255, 255)) #limpia el texto del diálogo
        dialogue_text2 = font_text.render('', True, (255, 255, 255)) #limpia el texto del diálogo
        dialogue_text3 = font_text.render('', True, (255, 255, 255)) #limpia el texto del diálogo
        escen_3 = True #activa la transición a la tercera escena
        scene3_start_time = time.get_ticks() # Registrar momento de inicio de la escena 3 para escalado de velocidad
        last_spawn_time = scene3_start_time # Reiniciar contador de spawn para no spawnear inmediatamente
    
    
    if dieds == 3: #si se han perdido los tres corazones
        escen_3 = False #desactiva la tercera escena
        escen_4 = True #activa la transición a la cuarta escena

           
    for e in event.get(): #bucle para manejar eventos
        # Manejo de clicks en escena 3: eliminamos el fantasma clickeado y actualizamos puntos
        if e.type == MOUSEBUTTONDOWN and e.button == 1 and escen_3: #si se hace clic con el botón izquierdo del mouse y se ha activado la transición a la tercera escena
            for g in ghosts[:]: #por cada fantasma en la lista de fantasmas
                if g.rect.collidepoint(e.pos): #si el mouse está sobre el fantasma
                    try:
                        g.remove() #elimina el fantasma clickeado
                        ghosts.remove(g) #elimina el fantasma de la lista de fantasmas
                        kill_sound.play() #reproduce el sonido de matar fantasmas
                    except Exception:
                        pass #en caso de que ocurra un error al eliminar el fantasma, se ignora el error
                    try:
                        ghosts.remove(g) #elimina el fantasma de la lista de fantasmas
                        kill_sound.play() #reproduce el sonido de matar fantasmas
                    except ValueError:
                        pass #en caso de que ocurra un error al eliminar el fantasma, se ignora el error
                    # Actualizar puntaje de forma segura
                    points_value += 10 #incrementa los puntos en 10 por cada fantasma eliminado
                    points = font_text.render(str(points_value), True, (255, 255, 255)) #actualiza el texto de puntuación
                    break

        if e.type == QUIT: #si se cierra la ventana
            game = False #termina el bucle principal del juego
            mixer.music.stop() #detiene la música de fondo
    

    display.update() #actualiza la pantalla
    clock.tick(FPS) #controla los FPS del juego