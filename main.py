import pygame 
from hero import Hero
from platform import create_level
from camera import Camera, camera_configure
from Fon import Background
from UI import HealthBar
from sound_game import Sound
from particles import ParticleSystem
from objects import Key
from princess import Princess  # ДОБАВЛЕНО: импорт принцессы

# Инициализация Pygame
pygame.init()

# Константы для размеров окна
WIDTH = 1200
HEIGHT = 700
DISPLAY = (WIDTH, HEIGHT)

# Константа дубликатов
BACK_BUTTON = "Назад"

# Создание игрового окна
screen = pygame.display.set_mode((DISPLAY))
pygame.display.set_caption("City Knight")
timer = pygame.time.Clock()

# Константы состояний игры
MENU = 0
PLAYING = 1
GAME_OVER = 2
LEVEL_COMPLETE = 3
LEVEL_SELECT = 4
SETTINGS = 5
PAUSE_MENU = 6
CONTROLS = 7  # ДОБАВЛЕНО: состояние управления

# Игровые переменные
game_status = MENU
current_level = 1
total_levels = 3
left = right = False
up = False
climb_up = False
sprint = False
menu_music_playing = False
unlocked_levels = 1

# Переменные для сохранения состояния игры
saved_game_state = None
previous_game_status = MENU

# Система рекордов
level_records = {1: 0, 2: 0, 3: 0}

# Создание менеджеров
sound = Sound()
bg_manager = Background(WIDTH, HEIGHT)
particle_system = ParticleSystem()

# Глобальные группы спрайтов
objects = pygame.sprite.Group()
enemies = pygame.sprite.Group()
health_packs = pygame.sprite.Group()
breakable_boxes = pygame.sprite.Group()
keys = pygame.sprite.Group()
princesses = pygame.sprite.Group()  # ДОБАВЛЕНО: группа для принцесс
doors = pygame.sprite.Group()

# Игровые объекты
camera = None
gamer = None
health_bar = None
platforms = []
zero_enemy_count = 0
killed_enemies = 0

class Button:
    def __init__(self, x, y, width, height, text, color=(100, 100, 200), hover_color=(150, 150, 255)):
        self.rect = pygame.Rect(x, y, width, height)
        self.text = text
        self.color = color
        self.hover_color = hover_color
        self.current_color = color
        self.font = pygame.font.Font(None, 36)
        
    def draw(self, surface):
        pygame.draw.rect(surface, self.current_color, self.rect, border_radius=10)
        pygame.draw.rect(surface, (255, 255, 255), self.rect, 2, border_radius=10)
        
        text_surf = self.font.render(self.text, True, (255, 255, 255))
        text_rect = text_surf.get_rect(center=self.rect.center)
        surface.blit(text_surf, text_rect)
        
    def is_hovered(self, pos):
        if self.rect.collidepoint(pos):
            self.current_color = self.hover_color
            return True
        self.current_color = self.color
        return False
        
    def is_clicked(self, pos, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            return self.rect.collidepoint(pos)
        return False

class PauseMenu:
    def __init__(self):
        self.visible = False
        self.background = pygame.Surface((400, 300), pygame.SRCALPHA)
        self.background.fill((0, 0, 0, 200))
        self.rect = self.background.get_rect(center=(WIDTH//2, HEIGHT//2))
        
        self.resume_button = Button(WIDTH//2 - 100, 250, 200, 50, "Продолжить")
        self.settings_button = Button(WIDTH//2 - 100, 320, 200, 50, "Настройки")
        self.menu_button = Button(WIDTH//2 - 100, 390, 200, 50, "В главное меню")
        
    def draw(self, surface):
        if self.visible:
            overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 128))
            surface.blit(overlay, (0, 0))
            
            surface.blit(self.background, self.rect)
            
            font = pygame.font.Font(None, 48)
            title = font.render("ПАУЗА", True, (255, 255, 255))
            title_rect = title.get_rect(center=(WIDTH//2, 200))
            surface.blit(title, title_rect)
            
            mouse_pos = pygame.mouse.get_pos()
            self.resume_button.is_hovered(mouse_pos)
            self.settings_button.is_hovered(mouse_pos)
            self.menu_button.is_hovered(mouse_pos)
            
            self.resume_button.draw(surface)
            self.settings_button.draw(surface)
            self.menu_button.draw(surface)
            
    def handle_event(self, event):
        if not self.visible:
            return None
            
        mouse_pos = pygame.mouse.get_pos()
        
        if self.resume_button.is_clicked(mouse_pos, event):
            self.visible = False
            return "resume"
        elif self.settings_button.is_clicked(mouse_pos, event):
            return "settings"
        elif self.menu_button.is_clicked(mouse_pos, event):
            return "menu"
        return None

def load_level(filename):
    """Загружает уровень из файла"""
    with open(filename, encoding='utf-8') as f:
        return [line.strip() for line in f if line.strip()]

def get_location_type(level_num):
    """Определяет тип локации по номеру уровня"""
    if level_num == 1:
        return 1  # Город
    elif level_num == 2:
        return 2  # Замок
    elif level_num == 3:
        return 3  # Пещеры
    else:
        return 1  # По умолчанию город

def next_level():
    """Переходит на следующий уровень"""
    global current_level, unlocked_levels, gamer, objects, enemies, health_packs, camera, health_bar, platforms, zero_enemy_count, killed_enemies, breakable_boxes, keys, princesses, doors
    
    if gamer and gamer.score > level_records[current_level]:
        level_records[current_level] = gamer.score
    
    new_level = current_level + 1
    if new_level > total_levels:
        new_level = 1
    
    if new_level > unlocked_levels:
        unlocked_levels = new_level
    
    # Очистка
    objects.empty()
    enemies.empty()
    health_packs.empty()
    breakable_boxes.empty()
    keys.empty()
    princesses.empty()  # ДОБАВЛЕНО: очистка принцесс
    doors.empty()
    particle_system.clear()
    platforms = []  # Очищаем список платформ
    
    # Загрузка уровня
    level_file = f'levels/level_{new_level}.txt'
    level = load_level(level_file)
    
    # Создание игрока
    gamer = Hero(100, 100, sound, particle_system)
    objects.add(gamer)
    
    # Создание уровня с правильным типом локации
    location_type = get_location_type(new_level)
    # ИЗМЕНЕНО: добавлен возврат princesses
    platforms, objects, enemies, health_packs, breakable_boxes, keys, _, princesses, doors = create_level(
        level, location_type, objects, enemies, health_packs, sound, particle_system
    )
    
    # Настройка фона и камеры
    bg_manager.set_background(0, new_level)
    bg_manager.reset_timer()
    total_level_width = len(level[0]) * 32
    total_level_height = len(level) * 32
    camera = Camera(camera_configure, total_level_width, total_level_height)
    
    # Создание UI
    health_bar = HealthBar(gamer)
    
    current_level = new_level
    zero_enemy_count = len(enemies)
    killed_enemies = 0
    
    return camera, gamer, health_bar, platforms

def reset_game():
    """Сбрасывает игру к началу"""
    global current_level, unlocked_levels, objects, enemies, health_packs, camera, gamer, health_bar, platforms, zero_enemy_count, killed_enemies, breakable_boxes, keys, princesses, doors
    
    # Очистка
    objects.empty()
    enemies.empty()
    health_packs.empty()
    breakable_boxes.empty()
    keys.empty()
    princesses.empty()
    doors.empty()  # ДОБАВЛЕНО: очистка дверей
    particle_system.clear()
    platforms = []  # Очищаем список платформ
    
    # Загрузка первого уровня
    level = load_level('levels/level_1.txt')
    
    # Создание игрока
    gamer = Hero(55, 55, sound, particle_system)
    objects.add(gamer)
    
    # Создание уровня для локации 1
    location_type = get_location_type(1)
    # ИЗМЕНЕНО: добавлен возврат doors
    platforms, objects, enemies, health_packs, breakable_boxes, keys, _, princesses, doors = create_level(
        level, location_type, objects, enemies, health_packs, sound, particle_system
    )
    
    # Настройка фона и камеры
    bg_manager.set_background(0, 1)
    bg_manager.reset_timer()
    total_level_width = len(level[0]) * 32
    total_level_height = len(level) * 32
    camera = Camera(camera_configure, total_level_width, total_level_height)
    
    # Создание UI
    health_bar = HealthBar(gamer)
    
    current_level = 1
    unlocked_levels = 1
    zero_enemy_count = len(enemies)
    killed_enemies = 0
    
    return camera, gamer, health_bar, platforms

def save_game_state():
    """Сохраняет текущее состояние игры"""
    global saved_game_state, previous_game_status
    saved_game_state = {
        'camera': camera,
        'gamer': gamer,
        'health_bar': health_bar,
        'platforms': platforms,
        'objects': objects.copy(),
        'enemies': enemies.copy(),
        'health_packs': health_packs.copy(),
        'breakable_boxes': breakable_boxes.copy(),
        'keys': keys.copy(),
        'princesses': princesses.copy(),  # ДОБАВЛЕНО: сохранение принцесс
        'current_level': current_level,
        'zero_enemy_count': zero_enemy_count,
        'killed_enemies': killed_enemies,
        'bg_manager_index': bg_manager.current_bg_index
    }
    previous_game_status = game_status

def restore_game_state():
    """Восстанавливает сохраненное состояние игры"""
    global camera, gamer, health_bar, platforms, objects, enemies, health_packs, breakable_boxes, keys, princesses
    global current_level, zero_enemy_count, killed_enemies
    
    if saved_game_state:
        camera = saved_game_state['camera']
        gamer = saved_game_state['gamer']
        health_bar = saved_game_state['health_bar']
        platforms = saved_game_state['platforms']
        objects = saved_game_state['objects']
        enemies = saved_game_state['enemies']
        health_packs = saved_game_state['health_packs']
        breakable_boxes = saved_game_state['breakable_boxes']
        keys = saved_game_state['keys']
        princesses = saved_game_state['princesses']  # ДОБАВЛЕНО: восстановление принцесс
        current_level = saved_game_state['current_level']
        zero_enemy_count = saved_game_state['zero_enemy_count']
        killed_enemies = saved_game_state['killed_enemies']
        bg_manager.current_bg_index = saved_game_state['bg_manager_index']

def menu_music():
    """Запускает музыку меню"""
    global menu_music_playing
    if not menu_music_playing:
        sound.play_music('sounds/menu.mp3')
        menu_music_playing = True

def stop_menu_music():
    """Останавливает музыку меню"""
    global menu_music_playing
    if menu_music_playing:
        sound.stop_music()
        menu_music_playing = False

def draw_main_menu():
    """Отрисовывает главное меню"""
    try:
        menu_bg = pygame.image.load('sprites/UI/Menu/menu.png').convert()
        menu_bg = pygame.transform.scale(menu_bg, (WIDTH, HEIGHT))
        screen.blit(menu_bg, (0, 0))
    except Exception:
        screen.fill((0, 0, 0))
    
    title_font = pygame.font.Font(None, 72)
    title_text = title_font.render("City Knight", True, "#B70000")
    title_rect = title_text.get_rect(center=(WIDTH//2, HEIGHT//4))
    screen.blit(title_text, title_rect)
    
    button_width, button_height = 200, 50
    center_x = WIDTH // 2 - button_width // 2
    
    play_button = Button(center_x, 300, button_width, button_height, "Играть")
    settings_button = Button(center_x, 370, button_width, button_height, "Настройки")
    controls_button = Button(center_x, 440, button_width, button_height, "Управление")  # ДОБАВЛЕНО: кнопка управления
    quit_button = Button(center_x, 510, button_width, button_height, "Выйти")
    
    mouse_pos = pygame.mouse.get_pos()
    play_button.is_hovered(mouse_pos)
    settings_button.is_hovered(mouse_pos)
    controls_button.is_hovered(mouse_pos)
    quit_button.is_hovered(mouse_pos)
    
    play_button.draw(screen)
    settings_button.draw(screen)
    controls_button.draw(screen)
    quit_button.draw(screen)
    
    return play_button, settings_button, controls_button, quit_button

def draw_level_select():
    """Отрисовывает меню выбора уровня"""
    try:
        level_select_bg = pygame.image.load('sprites/UI/Menu/menu.png').convert()
        level_select_bg = pygame.transform.scale(level_select_bg, (WIDTH, HEIGHT))
        screen.blit(level_select_bg, (0, 0))
    except Exception:
        for y in range(HEIGHT):
            color_value = int(50 + (y / HEIGHT) * 50)
            pygame.draw.line(screen, (0, 0, color_value), (0, y), (WIDTH, y))
    
    content_panel = pygame.Surface((550, 400), pygame.SRCALPHA)
    content_panel.fill((0, 0, 0, 180))
    screen.blit(content_panel, (WIDTH//2 - 275, HEIGHT//2 - 200))
    
    title_font = pygame.font.Font(None, 48)
    title_text = title_font.render("ВЫБЕРИТЕ УРОВЕНЬ", True, (255, 255, 255))
    title_rect = title_text.get_rect(center=(WIDTH//2, 120))
    screen.blit(title_text, title_rect)
    
    level_buttons = []
    button_width, button_height = 320, 65
    spacing = 15
    start_y = 170
    
    for i in range(total_levels):
        y = start_y + i * (button_height + spacing)
        
        if i + 1 <= unlocked_levels:
            if i + 1 == 1:
                text = f"Уровень {i + 1} - Город"
                score_text = f"Рекорд: {level_records[i+1]}"
            elif i + 1 == 2:
                text = f"Уровень {i + 1} - Замок"
                score_text = f"Рекорд: {level_records[i+1]}"
            else:
                text = f"Уровень {i + 1} - Пещеры" 
                score_text = "В разработке"  # ИСПРАВЛЕНО: только для уровня 3
            color = (80, 160, 80)
            hover_color = (100, 200, 100)
        else:
            text = f"Уровень {i + 1}"
            score_text = "Заблокирован"
            color = (80, 80, 80)
            hover_color = (100, 100, 100)
            
        button = Button(WIDTH//2 - button_width//2, y, button_width, button_height, text, color, hover_color)
        level_buttons.append((button, score_text))
    
    back_button = Button(WIDTH//2 - 100, 500, 200, 50, BACK_BUTTON, (150, 80, 80), (200, 100, 100))
    
    mouse_pos = pygame.mouse.get_pos()
    for button, _ in level_buttons:
        button.is_hovered(mouse_pos)
    back_button.is_hovered(mouse_pos)
    
    score_font = pygame.font.Font(None, 24)
    
    for i, (button, score_text) in enumerate(level_buttons):
        button.draw(screen)
        
        score_surf = score_font.render(score_text, True, (200, 200, 100))
        score_rect = score_surf.get_rect(center=(button.rect.centerx, button.rect.bottom + 10))
        screen.blit(score_surf, score_rect)
    
    back_button.draw(screen)
    
    return level_buttons, back_button

def draw_settings():
    """Отрисовывает меню настроек"""
    screen.fill((0, 0, 0))
    
    title_font = pygame.font.Font(None, 48)
    title_text = title_font.render("НАСТРОЙКИ", True, (255, 255, 255))
    title_rect = title_text.get_rect(center=(WIDTH//2, 100))
    screen.blit(title_text, title_rect)
    
    # ДОБАВЛЕНО: Информация о настройках громкости
    info_font = pygame.font.Font(None, 36)
    info_text = info_font.render("Громкость музыки и звуков регулируется в игре", True, (200, 200, 200))
    info_rect = info_text.get_rect(center=(WIDTH//2, 200))
    screen.blit(info_text, info_rect)
    
    info_text2 = info_font.render("Другие настройки будут добавлены в будущем", True, (200, 200, 200))
    info_rect2 = info_text2.get_rect(center=(WIDTH//2, 250))
    screen.blit(info_text2, info_rect2)
    
    controls_button = Button(WIDTH//2 - 100, 320, 200, 50, "Управление")
    back_button = Button(WIDTH//2 - 100, 390, 200, 50, BACK_BUTTON)
    
    mouse_pos = pygame.mouse.get_pos()
    controls_button.is_hovered(mouse_pos)
    back_button.is_hovered(mouse_pos)
    
    controls_button.draw(screen)
    back_button.draw(screen)
    
    return controls_button, back_button

def draw_controls():
    """Отрисовывает экран управления с разделением на колонки"""
    screen.fill((0, 0, 0))
    
    title_font = pygame.font.Font(None, 48)
    title_text = title_font.render("УПРАВЛЕНИЕ", True, (255, 255, 255))
    title_rect = title_text.get_rect(center=(WIDTH//2, 60))
    screen.blit(title_text, title_rect)
    
    # Создаем панель для управления
    controls_panel = pygame.Surface((800, 500), pygame.SRCALPHA)
    controls_panel.fill((0, 0, 0, 180))
    screen.blit(controls_panel, (WIDTH//2 - 400, HEIGHT//2 - 200))
    
    controls_font = pygame.font.Font(None, 32)
    small_font = pygame.font.Font(None, 28)
    
    # Определяем позиции для трех колонок
    left_col_x = WIDTH//2 - 350
    right_col_x = WIDTH//2 + 50
    system_col_x = WIDTH//2 - 150
    
    # ЛЕВАЯ КОЛОНКА - ДВИЖЕНИЕ
    movement_title = controls_font.render("ДВИЖЕНИЕ", True, (255, 255, 255))
    screen.blit(movement_title, (left_col_x, 120))
    
    movement_controls = [
        "A - Движение влево",
        "D - Движение вправо", 
        "ПРОБЕЛ - Прыжок",
        "W - Подъем на платформу",
        "SHIFT - Ускорение"
    ]
    
    for i, text in enumerate(movement_controls):
        text_surf = small_font.render(text, True, (200, 200, 200))
        screen.blit(text_surf, (left_col_x, 160 + i * 35))
    
    # ПРАВАЯ КОЛОНКА - ДЕЙСТВИЯ
    actions_title = controls_font.render("ДЕЙСТВИЯ", True, (255, 255, 255))
    screen.blit(actions_title, (right_col_x, 120))
    
    action_controls = [
        "ЛКМ - Атака",
        "E - Взаимодействие",
        "(принцесса, клетка)"
    ]
    
    for i, text in enumerate(action_controls):
        text_surf = small_font.render(text, True, (200, 200, 200))
        screen.blit(text_surf, (right_col_x, 160 + i * 35))
    
    # ЦЕНТРАЛЬНАЯ КОЛОНКА - СИСТЕМА (внизу)
    system_title = controls_font.render("СИСТЕМА", True, (255, 255, 255))
    screen.blit(system_title, (system_col_x, 350))
    
    system_controls = [
        "ESC - Пауза / Меню"
    ]
    
    for i, text in enumerate(system_controls):
        text_surf = small_font.render(text, True, (200, 200, 200))
        screen.blit(text_surf, (system_col_x, 390 + i * 35))
    
    # Дополнительная информация (в самом низу)
    info_font = pygame.font.Font(None, 24)
    info_text = [
        "• Разбивайте ящики для поиска ключей",
        "• Спасайте принцессу для открытия дверей", 
        "• Убивайте всех врагов для завершения уровня",
        "• Используйте ускорение для быстрого перемещения"
    ]
    
    for i, text in enumerate(info_text):
        text_surf = info_font.render(text, True, (150, 200, 255))
        text_rect = text_surf.get_rect(center=(WIDTH//2, 500 + i * 25))
        screen.blit(text_surf, text_rect)
    
    back_button = Button(WIDTH//2 - 100, 625, 200, 50, BACK_BUTTON)
    
    mouse_pos = pygame.mouse.get_pos()
    back_button.is_hovered(mouse_pos)
    back_button.draw(screen)
    
    return back_button

def draw_game_over():
    """Отрисовывает экран проигрыша"""
    screen.fill((0, 0, 0))
    
    game_over_font = pygame.font.Font(None, 72)
    game_over_text = game_over_font.render("ИГРА ОКОНЧЕНА", True, (255, 0, 0))
    game_over_rect = game_over_text.get_rect(center=(WIDTH//2, HEIGHT//3))
    screen.blit(game_over_text, game_over_rect)
    
    score_font = pygame.font.Font(None, 48)
    score_text = score_font.render(f"Очки: {gamer.score}", True, (255, 255, 255))
    score_rect = score_text.get_rect(center=(WIDTH//2, HEIGHT//2))
    screen.blit(score_text, score_rect)
    
    restart_font = pygame.font.Font(None, 36)
    restart_text = restart_font.render("Нажмите R для рестарта или ESC для выхода в меню", True, (200, 200, 200))
    restart_rect = restart_text.get_rect(center=(WIDTH//2, HEIGHT - 100))
    screen.blit(restart_text, restart_rect)

def draw_level_complete():
    """Отрисовывает экран завершения уровня"""
    if gamer.score > level_records[current_level]:
        level_records[current_level] = gamer.score
    
    screen.fill((0, 0, 0))
    
    complete_font = pygame.font.Font(None, 72)
    
    # Проверяем, был ли убит босс
    boss_killed = False
    for enemy in enemies:
        if hasattr(enemy, '__class__') and enemy.__class__.__name__ == 'Boss' and enemy.is_dead:
            boss_killed = True
            break
    
    if boss_killed:
        complete_text = complete_font.render("БОСС ПОБЕЖДЕН!", True, "#00FF00")  # ИЗМЕНЕНО: зеленый цвет
    else:
        complete_text = complete_font.render(f"УРОВЕНЬ {current_level} ПРОЙДЕН!", True, "#D9FF00")
    
    complete_rect = complete_text.get_rect(center=(WIDTH//2, HEIGHT//3))
    screen.blit(complete_text, complete_rect)
    
    stats_font = pygame.font.Font(None, 48)
    stats_text = stats_font.render(f"Очки: {gamer.score}", True, (255, 255, 255))
    stats_rect = stats_text.get_rect(center=(WIDTH//2, HEIGHT//2))
    screen.blit(stats_text, stats_rect)
    
    if gamer.score == level_records[current_level]:
        record_font = pygame.font.Font(None, 36)
        record_text = record_font.render("НОВЫЙ РЕКОРД!", True, "#00FF00")
        record_rect = record_text.get_rect(center=(WIDTH//2, HEIGHT//2 + 50))
        screen.blit(record_text, record_rect)
    
    continue_font = pygame.font.Font(None, 36)
    if current_level < total_levels and not boss_killed:
        continue_text = continue_font.render("Нажмите ПРОБЕЛ для перехода к следующему уровню", True, (200, 200, 200))
    elif boss_killed:
        continue_text = continue_font.render("Нажмите ESC для выхода в меню", True, (200, 200, 200))
    else:
        continue_text = continue_font.render("Нажмите ПРОБЕЛ для выхода в меню", True, (200, 200, 200))
    continue_rect = continue_text.get_rect(center=(WIDTH//2, HEIGHT - 100))
    screen.blit(continue_text, continue_rect)
    
def draw_interaction_text(surface, text):
    """Отрисовывает текст взаимодействия"""
    font = pygame.font.Font(None, 28)
    text_surf = font.render(text, True, (255, 255, 255))
    
    # Создаем фон для текста
    padding = 10
    bg_rect = text_surf.get_rect().inflate(padding*2, padding*2)
    bg_rect.center = (WIDTH // 2, HEIGHT - 100)
    
    # Рисуем фон
    pygame.draw.rect(surface, (0, 0, 0, 180), bg_rect, border_radius=5)
    pygame.draw.rect(surface, (255, 255, 255), bg_rect, 2, border_radius=5)
    
    # Рисуем текст
    text_rect = text_surf.get_rect(center=bg_rect.center)
    surface.blit(text_surf, text_rect)
    
def draw_ui(surface):
    """Отрисовывает интерфейс"""
    health_bar.draw(surface)
    
    score_font = pygame.font.Font(None, 36)
    score_text = score_font.render(f"Очки: {gamer.score}", True, (255, 255, 255))
    surface.blit(score_text, (10, 70))
    
    level_text = score_font.render(f"Уровень: {current_level}", True, (255, 255, 255))
    surface.blit(level_text, (WIDTH - 150, 10))
    
    enemy_text = score_font.render(f"Врагов: {len(enemies)}/{zero_enemy_count}", True, (255, 255, 255))
    surface.blit(enemy_text, (WIDTH - 200, 50))
    
    # Отображение статуса ключа
    key_status = "Есть" if gamer.has_key else "Нет"
    key_color = (0, 255, 0) if gamer.has_key else (255, 0, 0)
    key_text = score_font.render(f"Ключ: {key_status}", True, key_color)
    surface.blit(key_text, (WIDTH - 150, 90))
    
    # Отображение количества оставшихся ящиков с ключом
    key_boxes_remaining = 0
    for box in breakable_boxes:
        if box.has_key and not box.is_broken:
            key_boxes_remaining += 1
    
    if key_boxes_remaining > 0 and not gamer.has_key:
        box_text = score_font.render(f"Ящиков с ключом: {key_boxes_remaining}", True, (255, 215, 0))
        surface.blit(box_text, (WIDTH - 250, 130))
    
    # Отображение статуса ускорения
    if sprint:
        sprint_text = score_font.render("Ускорение", True, (0, 255, 0))
        surface.blit(sprint_text, (WIDTH - 150, 130 if key_boxes_remaining == 0 else 170))

# Инициализация игры
camera, gamer, health_bar, platforms = reset_game()
zero_enemy_count = len(enemies)

# Создание меню паузы
pause_menu = PauseMenu()

# Главный игровой цикл
running = True
while running:
    timer.tick(60)
    
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        
        # Обработка событий в главном меню
        if game_status == MENU:
            play_button, settings_button, controls_button, quit_button = draw_main_menu()
            
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                mouse_pos = pygame.mouse.get_pos()
                
                if play_button.is_clicked(mouse_pos, event):
                    game_status = LEVEL_SELECT
                    
                elif settings_button.is_clicked(mouse_pos, event):
                    previous_game_status = MENU
                    game_status = SETTINGS
                    
                elif controls_button.is_clicked(mouse_pos, event):  # ДОБАВЛЕНО: обработка кнопки управления
                    game_status = CONTROLS
                    
                elif quit_button.is_clicked(mouse_pos, event):
                    running = False
        
        # Обработка событий в выборе уровня
        elif game_status == LEVEL_SELECT:
            level_buttons, back_button = draw_level_select()
            
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                mouse_pos = pygame.mouse.get_pos()
                
                for i, (button, _) in enumerate(level_buttons):
                    if i + 1 <= unlocked_levels and button.is_clicked(mouse_pos, event):
                        # ДОБАВЛЕНО: проверка на уровень в разработке
                        if i + 1 == 3:  # Только уровень 3 в разработке
                            # Можно добавить сообщение или звук, что уровень в разработке
                            print(f"Уровень {i + 1} в разработке!")
                            continue
                            
                        current_level = i + 1
                        objects.empty()
                        enemies.empty()
                        health_packs.empty()
                        breakable_boxes.empty()
                        keys.empty()
                        princesses.empty()  # ДОБАВЛЕНО: очистка принцесс
                        particle_system.clear()
                        platforms = []  # Очищаем платформы
                        
                        level_file = f'levels/level_{current_level}.txt'
                        level = load_level(level_file)
                        gamer = Hero(250, 550, sound, particle_system)
                        objects.add(gamer)
                        
                        location_type = get_location_type(current_level)
                        # ИЗМЕНЕНО: добавлен возврат princesses
                        platforms, objects, enemies, health_packs, breakable_boxes, keys, cages, princesses, doors = create_level(
                            level, location_type, objects, enemies, health_packs, sound, particle_system
                        )
                        
                        bg_manager.set_background(0, current_level)
                        bg_manager.reset_timer()
                        total_level_width = len(level[0]) * 32
                        total_level_height = len(level) * 32
                        camera = Camera(camera_configure, total_level_width, total_level_height)
                        health_bar = HealthBar(gamer)
                        zero_enemy_count = len(enemies)
                        killed_enemies = 0
                        
                        game_status = PLAYING
                        stop_menu_music()
                        break
                        
                if back_button.is_clicked(mouse_pos, event):
                    game_status = MENU
        
        # Обработка событий в настройках
        elif game_status == SETTINGS:
            controls_button, back_button = draw_settings()
            
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                mouse_pos = pygame.mouse.get_pos()
                
                if controls_button.is_clicked(mouse_pos, event):
                    game_status = CONTROLS
                    
                elif back_button.is_clicked(mouse_pos, event):
                    if previous_game_status == PLAYING and saved_game_state:
                        restore_game_state()
                        game_status = PLAYING
                    else:
                        game_status = MENU
        
        # Обработка событий в управлении
        elif game_status == CONTROLS:
            back_button = draw_controls()
            
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                mouse_pos = pygame.mouse.get_pos()
                
                if back_button.is_clicked(mouse_pos, event):
                    if previous_game_status == PLAYING and saved_game_state:
                        restore_game_state()
                        game_status = PLAYING
                    else:
                        game_status = MENU
        
        # Обработка событий в игре
        elif game_status == PLAYING:
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_a: left = True
                elif event.key == pygame.K_d: right = True
                elif event.key == pygame.K_SPACE: up = True
                elif event.key == pygame.K_w: climb_up = True
                elif event.key == pygame.K_LSHIFT or event.key == pygame.K_RSHIFT: sprint = True
                elif event.key == pygame.K_ESCAPE: 
                    pause_menu.visible = True
            
            if event.type == pygame.KEYUP:
                if event.key == pygame.K_d: right = False
                elif event.key == pygame.K_a: left = False
                elif event.key == pygame.K_SPACE: up = False
                elif event.key == pygame.K_w: climb_up = False
                elif event.key == pygame.K_LSHIFT or event.key == pygame.K_RSHIFT: sprint = False
            
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                # Атака по врагам и разрушаемым ящикам
                gamer.attack(enemies)
                
                # Проверяем попадание по разрушаемым ящикам
                for box in breakable_boxes:
                    # Расчет расстояния до ящика
                    dx = gamer.rect.centerx - box.rect.centerx
                    dy = gamer.rect.centery - box.rect.centery
                    distance = (dx * dx + dy * dy) ** 0.5
                    
                    # Если ящик в радиусе атаки - наносим урон
                    if distance <= gamer.attack_range:
                        if box.take_damage(gamer.attack_damage, particle_system):
                            # Ящик разрушен - проверяем, выпал ли ключ
                            if box.has_key:
                                # Создаем ключ на месте ящика
                                key = Key(box.rect.x, box.rect.y, sound)
                                objects.add(key)
                                keys.add(key)
            
            # ДОБАВЛЕНО: Проверка взаимодействия с принцессой
            for princess in princesses:
                if princess.can_interact(gamer.rect) and pygame.key.get_pressed()[pygame.K_e]:
                    princess.interact(gamer)
                    break
            
            # ДОБАВЛЕНО: Проверка взаимодействия с клеткой (ближайшая)
            if pygame.key.get_pressed()[pygame.K_e]:
                closest_cage = None
                min_distance = float('inf')
                
                # Находим ближайшую клетку к игроку
                for obj in objects:
                    if hasattr(obj, '__class__') and obj.__class__.__name__ == 'Cage' and obj.is_locked:
                        if obj.can_interact(gamer.rect):
                            # Расчет расстояния до клетки
                            dx = gamer.rect.centerx - obj.rect.centerx
                            dy = gamer.rect.centery - obj.rect.centery
                            distance = (dx * dx + dy * dy) ** 0.5
                            
                            # Сохраняем ближайшую клетку
                            if distance < min_distance:
                                min_distance = distance
                                closest_cage = obj
                
                # Взаимодействуем только с ближайшей клеткой
                if closest_cage and min_distance <= 100:  # Дистанция взаимодействия
                    if closest_cage.try_open(gamer):
                        # Клетка открыта
                        gamer.has_key = False  # Ключ использован
                        # Можно добавить звук открытия клетки
                        if sound:
                            sound.play_sound('cell_open')
                        if closest_cage in platforms:
                            platforms.remove(closest_cage)
            
            pause_result = pause_menu.handle_event(event)
        
            if pause_result == "settings":
                save_game_state()
                game_status = SETTINGS
                pause_menu.visible = False
            elif pause_result == "menu":
                game_status = MENU
                pause_menu.visible = False
                menu_music()
                if hasattr(gamer, 'run_sound_playing') and gamer.run_sound_playing and sound:
                    sound.stop_sound('hero_run')
                    gamer.run_sound_playing = False
        
        # Обработка событий Game Over
        elif game_status == GAME_OVER:
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_r:
                    game_status = PLAYING
                    camera, gamer, health_bar, platforms = reset_game()
                    zero_enemy_count = len(enemies)
                    killed_enemies = 0
                elif event.key == pygame.K_ESCAPE:
                    game_status = MENU
                    menu_music()
                    if hasattr(gamer, 'run_sound_playing') and gamer.run_sound_playing and sound:
                        sound.stop_sound('hero_run')
                        gamer.run_sound_playing = False
        
        # Обработка событий завершения уровня
        elif game_status == LEVEL_COMPLETE and event.type == pygame.KEYDOWN:
                # Проверяем, был ли убит босс
                boss_killed = False
                for enemy in enemies:
                    if hasattr(enemy, '__class__') and enemy.__class__.__name__ == 'Boss' and enemy.is_dead:
                        boss_killed = True
                        break
                
                if boss_killed and event.key == pygame.K_ESCAPE:
                    game_status = MENU
                    menu_music()
                    # Останавливаем звук бега если играл
                    if hasattr(gamer, 'run_sound_playing') and gamer.run_sound_playing and sound:
                        sound.stop_sound('hero_run')
                        gamer.run_sound_playing = False
                elif event.key == pygame.K_SPACE:
                    if current_level < total_levels and not boss_killed:
                        camera, gamer, health_bar, platforms = next_level()
                        game_status = PLAYING
                        zero_enemy_count = len(enemies)
                        killed_enemies = 0
                    else:
                        game_status = MENU
                        menu_music()
                        # Останавливаем звук бега если играл
                        if hasattr(gamer, 'run_sound_playing') and gamer.run_sound_playing and sound:
                            sound.stop_sound('hero_run')
                            gamer.run_sound_playing = False
    
    # Отрисовка состояний игры
    if game_status == MENU:
        menu_music()
        draw_main_menu()
    
    elif game_status == LEVEL_SELECT:
        draw_level_select()
    
    elif game_status == SETTINGS:
        draw_settings()
    
    elif game_status == CONTROLS:  # ДОБАВЛЕНО: отрисовка экрана управления
        draw_controls()
    
    elif game_status == PLAYING:
        # Инициализируем interaction_text в начале блока
        interaction_text = None
        
        if not gamer.is_dead:
            # Если нажата W и герой цепляется, начинаем подъем
            if climb_up and gamer.is_climbing and not gamer.is_climbing_up:
                gamer.start_climbing_up()
            
            gamer.update(left, right, up, climb_up, sprint, platforms, enemies)
        
        for enemy in enemies:
            enemy.update(platforms, gamer)
        
        for health_pack in health_packs:
            health_pack.update(gamer)
        
        # Обновление ключей
        for key in keys:
            key.update(gamer, pygame.time.get_ticks())
        
        # ДОБАВЛЕНО: Обновление принцесс
        for princess in princesses:
            princess.update()
        
        particle_system.update()
        
        # УДАЛЕНО: Автоматический переход при убийстве всех монстров
        # if len(enemies) == 0 and zero_enemy_count > 0:
        #     game_status = LEVEL_COMPLETE
        
        camera.update(gamer)
    
        # Проверка смерти босса
        boss_killed = False
        for enemy in enemies:
            if hasattr(enemy, '__class__') and enemy.__class__.__name__ == 'Boss' and enemy.is_dead:
                boss_killed = True
                break
        
        if boss_killed:
            game_status = LEVEL_COMPLETE
            # Останавливаем звук бега если играл
            if hasattr(gamer, 'run_sound_playing') and gamer.run_sound_playing and sound:
                sound.stop_sound('hero_run')
                gamer.run_sound_playing = False
            
        for door in doors:
            # Передаем количество убитых врагов и статус принцессы
            killed_count = zero_enemy_count - len(enemies)
            princess_saved_status = any(p.is_saved for p in princesses)
            door.update_conditions(killed_count, princess_saved_status)
        
        # ДОБАВЛЕНО: Проверка перехода на следующий уровень через открытую дверь
        for door in doors:
            if door.is_open and pygame.sprite.collide_rect(gamer, door):
                if current_level < total_levels:
                    # Сохраняем счет перед переходом
                    current_score = gamer.score
                    
                    # Переходим на следующий уровень
                    camera, gamer, health_bar, platforms = next_level()
                    zero_enemy_count = len(enemies)
                    killed_enemies = 0
                    
                    # Восстанавливаем счет игрока
                    gamer.score = current_score
                    
                    # Можно добавить звук перехода на уровень
                    if sound:
                        sound.play_sound('door_open')
                break
        
        # Теперь эта переменная уже объявлена в начале блока
        if not gamer.is_dead:
            for obj in objects:
                if hasattr(obj, '__class__') and obj.__class__.__name__ == 'Cage' and obj.is_locked:
                    if obj.can_interact(gamer.rect):
                        interaction_text = obj.get_interaction_text(gamer)
                        break
        
        # Получаем фон с учетом текущего уровня (автопереключение только для уровня 1)
        current_bg = bg_manager.get_current_background(current_level)
        if current_bg:
            screen.blit(current_bg, (0, 0))
        
        # РАЗДЕЛЕНИЕ ОБЪЕКТОВ НА ФОНОВЫЕ И ОСНОВНЫЕ
        background_objects = []
        foreground_objects = []
        
        for obj in objects:
            # Если объект является задней стенкой (BackgroundPlatform), добавляем его в фоновые объекты
            if hasattr(obj, '__class__') and obj.__class__.__name__ == 'BackgroundPlatform':
                background_objects.append(obj)
            else:
                foreground_objects.append(obj)
        
        # Сначала отрисовываем фоновые объекты (задние стенки)
        for obj in background_objects:
            screen.blit(obj.image, camera.apply(obj))
        
        # Затем отрисовываем основные объекты (игрок, враги, платформы и т.д.)
        for obj in foreground_objects:
            if obj == gamer:
                screen.blit(obj.image, (camera.apply(obj).x - 16, camera.apply(obj).y))
            else:
                screen.blit(obj.image, camera.apply(obj))
        
        # Отрисовка полосок здоровья боссов ПОСЛЕ отрисовки объектов
        for enemy in enemies:
            if hasattr(enemy, '__class__') and enemy.__class__.__name__ == 'Boss':
                enemy.draw_health_bar(screen, camera)
        
        particle_system.draw(screen, camera)
        
        draw_ui(screen)
        
        # Отрисовка диалога принцессы
        for princess in princesses:
            dialogue = princess.get_current_dialogue()
            if dialogue:
                # Создаем фон для текста
                font = pygame.font.Font(None, 28)
                text_surf = font.render(dialogue, True, (255, 255, 255))
                
                padding = 10
                bg_rect = text_surf.get_rect().inflate(padding*2, padding*2)
                bg_rect.center = (WIDTH // 2, HEIGHT - 150)
                
                # Рисуем фон
                pygame.draw.rect(screen, (0, 0, 0, 180), bg_rect, border_radius=5)
                pygame.draw.rect(screen, (255, 255, 255), bg_rect, 2, border_radius=5)
                
                # Рисуем текст
                text_rect = text_surf.get_rect(center=bg_rect.center)
                screen.blit(text_surf, text_rect)
        
        # Проверка возможности взаимодействия с принцессой
        if not gamer.is_dead:
            for princess in princesses:
                if princess.can_interact(gamer.rect):
                    interaction_text = princess.get_interaction_text()
                    draw_interaction_text(screen, interaction_text)
                    break
        
        for door in doors:
            if door.can_interact(gamer.rect):
                interaction_text = door.get_interaction_text()
                draw_interaction_text(screen, interaction_text)
                break
            
        if interaction_text:
            draw_interaction_text(screen, interaction_text)
        
        pause_menu.draw(screen)
        
        if gamer.is_dead:
            game_status = GAME_OVER
    
    elif game_status == GAME_OVER:
        draw_game_over()
    
    elif game_status == LEVEL_COMPLETE:
        draw_level_complete()
    
    pygame.display.update()

pygame.quit()