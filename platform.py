import pygame as pg
from monster import FlyingEnemy
from health import HealthPack
from objects import BreakableBox, BackgroundPlatform, Cage
from princess import Princess
from door import Door as GameDoor
from boss import Boss
import pygame
import secrets

# Константы для платформ
PLATFORM_WIDTH = 64
PLATFORM_HEIGHT = 64

# КОНСТАНТЫ ДЛЯ ПУТЕЙ К ТЕКСТУРАМ
LOCATION1_BASE_PATH = 'sprites/FON/location_1/'
LOCATION3_BASE_PATH = 'sprites/FON/location_3/'

# Текстуры для локации 1
LOCATION1_TEXTURES = {
    'floor': f'{LOCATION1_BASE_PATH}floor.png',
    'wall': f'{LOCATION1_BASE_PATH}wall.png',
    'grass': f'{LOCATION1_BASE_PATH}grass.png',
    'brick': f'{LOCATION1_BASE_PATH}brick.png',
    'floor_2': f'{LOCATION1_BASE_PATH}floor_2.png',
    'wall_2': f'{LOCATION1_BASE_PATH}wall_2.png',
    'stenka': f'{LOCATION1_BASE_PATH}stenka.png',
    'zabor_1': f'{LOCATION1_BASE_PATH}zabor_1.png',
    'zabor_2': f'{LOCATION1_BASE_PATH}zabor_2.png',
    'zabor_3': f'{LOCATION1_BASE_PATH}zabor_3.png',
    'musor': f'{LOCATION1_BASE_PATH}musor.png',
    'trava': f'{LOCATION1_BASE_PATH}trava.png',
    'canal': f'{LOCATION1_BASE_PATH}canal.png',
    'roof1': f'{LOCATION1_BASE_PATH}roof.png',
    'roof2': f'{LOCATION1_BASE_PATH}roof_2.png',
    'roof3': f'{LOCATION1_BASE_PATH}roof_3.png',
    'roof4': f'{LOCATION1_BASE_PATH}roof_4.png',
    'roof5': f'{LOCATION1_BASE_PATH}roof_5.png',
    'bg_wall': f'{LOCATION1_BASE_PATH}bgwall_2.png',
    'wall3': f'{LOCATION1_BASE_PATH}wall_3.png',
    'window': f'{LOCATION1_BASE_PATH}window.png',
    'box': f'{LOCATION1_BASE_PATH}box.png',
    'door': f'{LOCATION1_BASE_PATH}door.png',
    'door_2': f'{LOCATION1_BASE_PATH}door_2.png',
    'bed': f'{LOCATION1_BASE_PATH}bed.png'
}

# Текстуры для локации 3
LOCATION3_TEXTURES = {
    'rock': f'{LOCATION3_BASE_PATH}rock.png',
    'crystal': f'{LOCATION3_BASE_PATH}crystal.png',
    'lava': f'{LOCATION3_BASE_PATH}lava.png',
    'moss': f'{LOCATION3_BASE_PATH}moss.png'
}

class LevelCreationContext:
    """Контекст для создания объектов уровня"""
    def __init__(self, platform_class, location_type, sound, particle_system,
                 objects, enemies, health_packs, platforms, 
                 breakable_boxes, cages, princesses, doors):
        self.platform_class = platform_class
        self.location_type = location_type
        self.sound = sound
        self.particle_system = particle_system
        self.objects = objects
        self.enemies = enemies
        self.health_packs = health_packs
        self.platforms = platforms
        self.breakable_boxes = breakable_boxes
        self.cages = cages
        self.princesses = princesses
        self.doors = doors

class Platform(pg.sprite.Sprite):
    """Базовый класс платформы"""
    
    def __init__(self, x, y):
        pg.sprite.Sprite.__init__(self)
        self.image = pg.Surface((PLATFORM_WIDTH, PLATFORM_HEIGHT))
        self.rect = pg.Rect(x, y, PLATFORM_WIDTH, PLATFORM_HEIGHT)

class Location1Platform(Platform):
    """Платформы для локации 1 (город)"""
    
    def __init__(self, x, y, platform_type='floor'):
        super().__init__(x, y)
        
        self.platform_type = platform_type
        
        # Используем константы для путей к текстурам
        if platform_type in LOCATION1_TEXTURES:
            try:
                self.image = pygame.image.load(LOCATION1_TEXTURES[platform_type]).convert_alpha()
                self.image = pg.transform.scale(self.image, (PLATFORM_WIDTH, PLATFORM_HEIGHT))
            except Exception:
                self.image.fill(pg.Color("#888888"))
        else:
            self.image.fill(pg.Color("#888888"))

class Location2Platform(Platform):
    """Платформы для локации 2 (замок) - используем текстуры из локации 1"""
    
    def __init__(self, x, y, platform_type='stone'):
        super().__init__(x, y)
        
        self.platform_type = platform_type
        
        # Используем текстуры из локации 1 для локации 2 через константы
        textures_from_location1 = {
            'stone': LOCATION1_TEXTURES['brick'],
            'brick_red': LOCATION1_TEXTURES['wall'],
            'wood': LOCATION1_TEXTURES['floor'],
            'marble': LOCATION1_TEXTURES['floor_2'],
            'floor': LOCATION1_TEXTURES['floor'],
            'wall': LOCATION1_TEXTURES['wall'],
            'grass': LOCATION1_TEXTURES['grass'],
            'brick': LOCATION1_TEXTURES['brick'],
            'floor_2': LOCATION1_TEXTURES['floor_2'],
            'wall_2': LOCATION1_TEXTURES['wall_2'],
            'stenka': LOCATION1_TEXTURES['stenka'],
            'roof1': LOCATION1_TEXTURES['roof1'],
            'roof2': LOCATION1_TEXTURES['roof2'],
            'roof3': LOCATION1_TEXTURES['roof3'],
            'roof4': LOCATION1_TEXTURES['roof4'],
            'roof5': LOCATION1_TEXTURES['roof5'],
            'wall3': LOCATION1_TEXTURES['wall3'],
            'window': LOCATION1_TEXTURES['window'],
            'bg_wall': LOCATION1_TEXTURES['bg_wall']
        }
        
        if platform_type in textures_from_location1:
            try:
                self.image = pygame.image.load(textures_from_location1[platform_type]).convert_alpha()
                self.image = pg.transform.scale(self.image, (PLATFORM_WIDTH, PLATFORM_HEIGHT))
            except Exception:
                # Запасные цвета для разных типов платформ
                colors = {
                    'stone': "#666666",
                    'brick_red': "#994444", 
                    'wood': "#8B4513",
                    'marble': "#CCCCCC",
                    'floor': "#888888",
                    'wall': "#666666",
                    'grass': "#44AA44",
                    'brick': "#888888",
                    'floor_2': "#999999",
                    'wall_2': "#777777",
                    'stenka': "#555555",
                    'roof1': "#996633",
                    'roof2': "#995533", 
                    'roof3': "#994433",
                    'roof4': "#993333",
                    'roof5': "#992233",
                    'wall3': "#666666",
                    'window': "#87CEEB",
                    'bg_wall': "#888888"
                }
                color = colors.get(platform_type, "#666666")
                self.image.fill(pg.Color(color))
        else:
            self.image.fill(pg.Color("#666666"))

class Location3Platform(Platform):
    """Платформы для локации 3 (пещеры)"""
    
    def __init__(self, x, y, platform_type='rock'):
        super().__init__(x, y)
        
        self.platform_type = platform_type
        
        if platform_type in LOCATION3_TEXTURES:
            try:
                self.image = pygame.image.load(LOCATION3_TEXTURES[platform_type]).convert_alpha()
                self.image = pg.transform.scale(self.image, (PLATFORM_WIDTH, PLATFORM_HEIGHT))
            except Exception:
                # Запасные цвета для разных типов платформ
                colors = {
                    'rock': "#555555",
                    'crystal': "#44AAFF",
                    'lava': "#FF4400",
                    'moss': "#44AA44"
                }
                color = colors.get(platform_type, "#555555")
                self.image.fill(pg.Color(color))
        else:
            self.image.fill(pg.Color("#555555"))

class TrashBin(pg.sprite.Sprite):
    """Класс мусорки на переднем плане с фоновой стенкой"""
    
    def __init__(self, x, y):
        pg.sprite.Sprite.__init__(self)
        
        # Используем константу для пути к текстуре
        try:
            self.image = pygame.image.load(LOCATION1_TEXTURES['musor']).convert_alpha()
            self.image = pg.transform.scale(self.image, (PLATFORM_WIDTH, PLATFORM_HEIGHT))
        except Exception:
            # Запасной вариант если текстура не загрузится
            self.image = pg.Surface((PLATFORM_WIDTH, PLATFORM_HEIGHT))
            self.image.fill(pg.Color("#654321"))
        
        self.rect = pg.Rect(x, y, PLATFORM_WIDTH, PLATFORM_HEIGHT)
        
        # Создаем фоновую стенку
        self.bg_wall = BackgroundPlatform(x, y, 'bg_wall')

class Box(pg.sprite.Sprite):
    """Класс ящика (декоративный объект)"""
    
    def __init__(self, x, y):
        pg.sprite.Sprite.__init__(self)
        
        # Используем константу для пути к текстуре
        try:
            self.image = pygame.image.load(LOCATION1_TEXTURES['box']).convert_alpha()
            self.image = pg.transform.scale(self.image, (PLATFORM_WIDTH, PLATFORM_HEIGHT))
        except Exception:
            # Запасной вариант если текстура не загрузится
            self.image = pg.Surface((PLATFORM_WIDTH, PLATFORM_HEIGHT))
            self.image.fill(pg.Color("#8B4513"))
        
        self.rect = pg.Rect(x, y, PLATFORM_WIDTH, PLATFORM_HEIGHT)
        
        # Создаем фоновую стенку
        self.bg_wall = BackgroundPlatform(x, y, 'bg_wall')

class Door(pg.sprite.Sprite):
    """Класс двери (декоративный объект)"""
    
    def __init__(self, x, y, door_type='door'):
        pg.sprite.Sprite.__init__(self)
        
        self.door_type = door_type
        
        # Используем константы для путей к текстурам
        try:
            texture_key = 'door' if door_type == 'door' else 'door_2'
            self.image = pygame.image.load(LOCATION1_TEXTURES[texture_key]).convert_alpha()
            self.image = pg.transform.scale(self.image, (PLATFORM_WIDTH, PLATFORM_HEIGHT))
        except Exception:
            # Запасной вариант если текстура не загрузится
            self.image = pg.Surface((PLATFORM_WIDTH, PLATFORM_HEIGHT))
            if door_type == 'door':
                self.image.fill(pg.Color("#8B4513"))
            else:
                self.image.fill(pg.Color("#654321"))
        
        self.rect = pg.Rect(x, y, PLATFORM_WIDTH, PLATFORM_HEIGHT)
        
        # Создаем фоновую стенку
        self.bg_wall = BackgroundPlatform(x, y, 'bg_wall')

class Bed(pg.sprite.Sprite):
    """Класс кровати (декоративный объект)"""
    
    def __init__(self, x, y):
        pg.sprite.Sprite.__init__(self)
        
        # Используем константу для пути к текстуре
        try:
            self.image = pygame.image.load(LOCATION1_TEXTURES['bed']).convert_alpha()
            self.image = pg.transform.scale(self.image, (PLATFORM_WIDTH, PLATFORM_HEIGHT))
        except Exception:
            # Запасной вариант если текстура не загрузится
            self.image = pg.Surface((PLATFORM_WIDTH, PLATFORM_HEIGHT))
            self.image.fill(pg.Color("#4169E1"))
        
        self.rect = pg.Rect(x, y, PLATFORM_WIDTH, PLATFORM_HEIGHT)
        
        # Создаем фоновую стенку
        self.bg_wall = BackgroundPlatform(x, y, 'bg_wall')

class Window(pg.sprite.Sprite):
    """Класс окна (декоративный объект)"""
    
    def __init__(self, x, y):
        pg.sprite.Sprite.__init__(self)
        
        # Используем константу для пути к текстуре
        try:
            self.image = pygame.image.load(LOCATION1_TEXTURES['window']).convert_alpha()
            self.image = pg.transform.scale(self.image, (PLATFORM_WIDTH, PLATFORM_HEIGHT))
        except Exception:
            # Запасной вариант если текстура не загрузится
            self.image = pg.Surface((PLATFORM_WIDTH, PLATFORM_HEIGHT))
            self.image.fill(pg.Color("#87CEEB"))
        
        self.rect = pg.Rect(x, y, PLATFORM_WIDTH, PLATFORM_HEIGHT)
        
        # Окно не имеет фоновой стенки
        self.bg_wall = None

def initialize_groups(objects, enemies, health_packs):
    """Инициализирует группы объектов"""
    if objects is None:
        objects = pygame.sprite.Group()
    if enemies is None:
        enemies = pygame.sprite.Group()
    if health_packs is None:
        health_packs = pygame.sprite.Group()
    return objects, enemies, health_packs

def create_level(level, location_type=1, objects=None, enemies=None, health_packs=None, sound=None, particle_system=None):
    """
    Создает объекты уровня для указанной локации
    """
    # Инициализация групп
    objects, enemies, health_packs = initialize_groups(objects, enemies, health_packs)
    
    # Основные структуры данных
    platforms = []
    breakable_boxes = pygame.sprite.Group()
    keys = pygame.sprite.Group()
    cages = pygame.sprite.Group()
    doors = pygame.sprite.Group()
    princesses = pygame.sprite.Group()
    
    # Данные для анализа
    underground_areas = []
    house_areas = []
    box_positions = []
    
    # Получаем класс платформы
    location_classes = {
        1: Location1Platform,
        2: Location2Platform,
        3: Location3Platform
    }
    platform_class = location_classes.get(location_type, Location1Platform)
    
    # Создаем контекст
    context = LevelCreationContext(
        platform_class=platform_class,
        location_type=location_type,
        sound=sound,
        particle_system=particle_system,
        objects=objects,
        enemies=enemies,
        health_packs=health_packs,
        platforms=platforms,
        breakable_boxes=breakable_boxes,
        cages=cages,
        princesses=princesses,
        doors=doors
    )
    
    # ОДИН ПРОХОД: анализируем и создаем объекты
    process_level_first_pass(level, context, underground_areas, house_areas, box_positions)
    
    # После первого прохода выбираем случайный ящик для ключа
    key_box_position = None
    if box_positions:
        key_box_position = secrets.choice(box_positions)
    
    # Второй проход для создания разрушаемых ящиков с учетом зон
    process_level_second_pass(level, underground_areas, house_areas, 
                             key_box_position, sound, location_type,
                             objects, breakable_boxes, platforms)
    
    return platforms, objects, enemies, health_packs, breakable_boxes, keys, cages, princesses, doors

def process_level_first_pass(level, context, underground_areas, house_areas, box_positions):
    """Первый проход по уровню: анализ и создание объектов"""
    y = 0
    for row in level:
        x = 0
        for col in row:
            analyze_cell_for_zones(col, x, y, underground_areas, house_areas)
            
            if col == "X":
                box_positions.append((x, y))
            
            create_object_for_cell(col, x, y, context)
            
            x += 64
        y += 64

def process_level_second_pass(level, underground_areas, house_areas, 
                             key_box_position, sound, location_type,
                             objects, breakable_boxes, platforms):
    """Второй проход: создание разрушаемых ящиков"""
    y = 0
    for row in level:
        x = 0
        for col in row:
            if col == "X":
                create_breakable_box_with_zones(x, y, underground_areas, house_areas, 
                                              key_box_position, sound, location_type,
                                              objects, breakable_boxes, platforms)
            x += 64
        y += 64

def analyze_cell_for_zones(col, x, y, underground_areas, house_areas):
    """Анализирует клетку для определения зон"""
    # Определяем подземелье
    if col == "t" or col == "2":
        underground_areas.append((x, y))
    
    # Определяем дом
    house_symbols = {"o", "n", "i", "w", "e", "r", "y", "u"}
    if col in house_symbols:
        house_areas.append((x, y))

def create_object_for_cell(col, x, y, context):
    """Создает объект для клетки (кроме разрушаемых ящиков)"""
    # Словарь обработчиков для каждого типа объектов
    handlers = {
        '*': lambda: create_basic_platform(x, y, 'floor', context),
        '1': lambda: create_basic_platform(x, y, 'wall', context),
        'g': lambda: create_basic_platform(x, y, 'grass', context),
        'b': lambda: create_background_platform(x, y, 'brick', context),
        'c': lambda: create_basic_platform(x, y, 'crystal', context),
        'f': lambda: create_flying_enemy(x, y, context),
        'a': lambda: create_health_pack(x, y, context),
        't': lambda: create_basic_platform(x, y, 'floor_2', context),
        '2': lambda: create_basic_platform(x, y, 'wall_2', context),
        's': lambda: create_basic_platform(x, y, 'stenka', context),
        '-': lambda: create_background_platform(x, y, 'zabor_1', context),
        '.': lambda: create_background_platform(x, y, 'zabor_2', context),
        '=': lambda: create_background_platform(x, y, 'zabor_3', context),
        'k': lambda: create_background_platform(x, y, 'canal', context),
        'q': lambda: create_background_platform(x, y, 'trava', context),
        'm': lambda: create_trash_bin(x, y, context),
        'w': lambda: create_basic_platform(x, y, 'roof1', context),
        'e': lambda: create_basic_platform(x, y, 'roof2', context),
        'r': lambda: create_basic_platform(x, y, 'roof3', context),
        'y': lambda: create_basic_platform(x, y, 'roof4', context),
        'u': lambda: create_basic_platform(x, y, 'roof5', context),
        'i': lambda: create_background_platform(x, y, 'bg_wall', context),
        'o': lambda: create_basic_platform(x, y, 'wall3', context),
        'x': lambda: create_decorative_box(x, y, context),
        'n': lambda: create_window(x, y, context),
        'C': lambda: create_cage(x, y, context),
        'P': lambda: create_princess(x, y, context),
        'D': lambda: create_door(x, y, context),
        'B': lambda: create_boss(x, y, context)
    }
    
    if col in handlers:
        handlers[col]()

def create_basic_platform(x, y, platform_type, context):
    """Создает базовую платформу"""
    pf = context.platform_class(x, y, platform_type)
    context.objects.add(pf)
    context.platforms.append(pf)

def create_background_platform(x, y, platform_type, context):
    """Создает фоновую платформу"""
    pf = BackgroundPlatform(x, y, platform_type)
    context.objects.add(pf)

def create_flying_enemy(x, y, context):
    """Создает летающего врага"""
    pf = BackgroundPlatform(x, y, 'brick')
    context.objects.add(pf)
    enemy_y = y - 100
    enemy = FlyingEnemy(x, enemy_y, context.sound, context.particle_system)
    context.objects.add(enemy)
    context.enemies.add(enemy)

def create_health_pack(x, y, context):
    """Создает аптечку"""
    pf = BackgroundPlatform(x, y, 'brick')
    context.objects.add(pf)
    health_pack = HealthPack(x, y, context.sound)
    context.objects.add(health_pack)
    context.health_packs.add(health_pack)

def create_trash_bin(x, y, context):
    """Создает мусорку"""
    pf = BackgroundPlatform(x, y, 'bg_wall')
    context.objects.add(pf)
    context.platforms.append(pf)
    trash_bin = TrashBin(x, y)
    context.objects.add(trash_bin)
    add_background_wall_if_exists(trash_bin, context.objects)

def create_decorative_box(x, y, context):
    """Создает декоративный ящик"""
    pf = BackgroundPlatform(x, y, 'bg_wall')
    context.objects.add(pf)
    context.platforms.append(pf)
    box = Box(x, y)
    context.objects.add(box)
    add_background_wall_if_exists(box, context.objects)

def create_window(x, y, context):
    """Создает окно"""
    window = Window(x, y)
    context.objects.add(window)

def create_cage(x, y, context):
    """Создает клетку"""
    cage = Cage(x, y, context.location_type)
    context.objects.add(cage)
    add_background_wall_if_exists(cage, context.objects)
    context.cages.add(cage)
    if cage.has_collision:
        context.platforms.append(cage)

def create_princess(x, y, context):
    """Создает принцессу"""
    pf = BackgroundPlatform(x, y, 'brick')
    context.objects.add(pf)
    princess = Princess(x, y, context.sound)
    context.objects.add(princess)
    context.princesses.add(princess)

def create_door(x, y, context):
    """Создает дверь"""
    door = GameDoor(x, y, context.sound)
    door.set_conditions(len(context.enemies))
    context.objects.add(door)
    context.doors.add(door)
    add_background_wall_if_exists(door, context.objects)

def create_boss(x, y, context):
    """Создает босса"""
    pf = BackgroundPlatform(x, y, 'brick')
    context.objects.add(pf)
    boss = Boss(x, y - 64, context.sound, context.particle_system)
    context.objects.add(boss)
    context.enemies.add(boss)

def add_background_wall_if_exists(obj, objects):
    """Добавляет фоновую стенку если она существует"""
    if hasattr(obj, 'bg_wall') and obj.bg_wall is not None:
        objects.add(obj.bg_wall)

def create_breakable_box_with_zones(x, y, underground_areas, house_areas, 
                                  key_box_position, sound, location_type,
                                  objects, breakable_boxes, platforms):
    """Создает разрушаемый ящик с учетом зон"""
    # Определяем зону
    zone_type = "street"
    if is_in_area(x, y, underground_areas, 64):
        zone_type = "underground"
    elif is_in_area(x, y, house_areas, 64):
        zone_type = "house"
    
    has_key = (x, y) == key_box_position
    
    # Создаем ящик
    breakable_box = BreakableBox(x, y, sound, has_key, location_type, zone_type)
    breakable_box._platforms_list_reference = platforms
    
    objects.add(breakable_box)
    add_background_wall_if_exists(breakable_box, objects)
    breakable_boxes.add(breakable_box)
    platforms.append(breakable_box)

def is_in_area(x, y, area_points, radius):
    """Проверяет, находится ли точка в указанной области"""
    for ax, ay in area_points:
        if abs(ax - x) <= radius and abs(ay - y) <= radius:
            return True
    return False