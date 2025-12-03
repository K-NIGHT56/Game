import pygame as pg

# Константы для объектов
PLATFORM_WIDTH = 64
PLATFORM_HEIGHT = 64

class BackgroundPlatform(pg.sprite.Sprite):
    """Класс для фоновых платформ без коллизии (задние стенки)"""
    
    def __init__(self, x, y, platform_type='brick'):
        pg.sprite.Sprite.__init__(self)
        
        self.platform_type = platform_type
        textures = {
            'brick': 'sprites/FON/location_1/brick.png',
            'zabor_1': 'sprites/FON/location_1/zabor_1.png',
            'zabor_2': 'sprites/FON/location_1/zabor_2.png',
            'zabor_3': 'sprites/FON/location_1/zabor_3.png',
            'musor': 'sprites/FON/location_1/musor.png',
            'trava': 'sprites/FON/location_1/trava.png',
            'canal': 'sprites/FON/location_1/canal.png',
            'bg_wall': 'sprites/FON/location_1/bgwall_2.png',
            'wall_2': 'sprites/FON/location_1/wall_2.png',  # Добавлено для подземелья
        }
        
        if platform_type in textures:
            try:
                self.image = pg.image.load(textures[platform_type]).convert_alpha()
                self.image = pg.transform.scale(self.image, (PLATFORM_WIDTH, PLATFORM_HEIGHT))
            except Exception:
                # Создаем запасное изображение
                self.image = pg.Surface((PLATFORM_WIDTH, PLATFORM_HEIGHT))
                self.image.fill(pg.Color("#888888"))
        else:
            # Создаем запасное изображение для неизвестных типов
            self.image = pg.Surface((PLATFORM_WIDTH, PLATFORM_HEIGHT))
            self.image.fill(pg.Color("#888888"))
        
        self.rect = pg.Rect(x, y, PLATFORM_WIDTH, PLATFORM_HEIGHT)

class Platform(pg.sprite.Sprite):
    """Базовый класс платформы"""
    
    def __init__(self, x, y):
        pg.sprite.Sprite.__init__(self)
        self.image = pg.Surface((PLATFORM_WIDTH, PLATFORM_HEIGHT))
        self.rect = pg.Rect(x, y, PLATFORM_WIDTH, PLATFORM_HEIGHT)

class TrashBin(pg.sprite.Sprite):
    """Класс мусорки на переднем плане с фоновой стенкой"""
    
    def __init__(self, x, y):
        pg.vsprite.Sprite.__init__(self)
        
        # Загружаем текстуру мусорки (декоративная, без коллизий)
        try:
            self.image = pg.image.load('sprites/FON/location_1/musor.png').convert_alpha()
            self.image = pg.transform.scale(self.image, (PLATFORM_WIDTH, PLATFORM_HEIGHT))
        except Exception:
            # Запасной вариант если текстура не загрузится
            self.image = pg.Surface((PLATFORM_WIDTH, PLATFORM_HEIGHT))
            self.image.fill(pg.Color("#654321"))  # Коричневый цвет
        
        self.rect = pg.Rect(x, y, PLATFORM_WIDTH, PLATFORM_HEIGHT)
        
        # Создаем фоновую стенку (как у аптечки и монстра)
        self.bg_wall = BackgroundPlatform(x, y, 'bg_wall')

class BreakableBox(pg.sprite.Sprite):
    """Класс разрушаемого ящика с фоновой стенкой"""
    
    def __init__(self, x, y, sound_manager=None, has_key=False, location_type=1, zone_type="street"):
        pg.sprite.Sprite.__init__(self)
        self.sound_manager = sound_manager
        self.has_key = has_key
        self.location_type = location_type
        self.zone_type = zone_type  # "street", "house", "underground"
        
        # Определяем текстуру фона в зависимости от зоны
        bg_textures = {
            "house": "bg_wall",     # Дом - кирпичная стена  
            "underground": "brick"  # Подземелье - стена канализации
        }
        # Для улицы (street) - НЕТ фоновой текстуры
        self.bg_type = bg_textures.get(zone_type, None)
        
        # Создаем фоновую стенку только если она нужна (не для улицы)
        self.bg_wall = None
        if self.bg_type:
            self.bg_wall = BackgroundPlatform(x, y, self.bg_type)
        
        # Загрузка текстуры ящика
        try:
            self.image = pg.image.load('sprites/FON/location_1/box.png').convert_alpha()
            self.image = pg.transform.scale(self.image, (PLATFORM_WIDTH, PLATFORM_HEIGHT))
            
            # Если в ящике есть ключ, добавляем визуальный индикатор
            if self.has_key:
                # Создаем копию изображения для модификации
                key_indicator = pg.Surface((16, 16), pg.SRCALPHA)
                key_indicator.fill((255, 255, 0, 180))  # Желтый полупрозрачный квадрат
                self.image.blit(key_indicator, (PLATFORM_WIDTH - 20, 10))
                
        except Exception:
            # Запасной вариант
            self.image = pg.Surface((PLATFORM_WIDTH, PLATFORM_HEIGHT), pg.SRCALPHA)  # Прозрачный фон
            if self.has_key:
                # Рисуем ящик с ключом
                self.image.fill(pg.Color("#DAA520"))  # Золотистый для ящика с ключом
            else:
                # Рисуем обычный ящик
                self.image.fill(pg.Color("#8B4513"))  # Коричневый для обычного ящика
        
        self.rect = pg.Rect(x, y, PLATFORM_WIDTH, PLATFORM_HEIGHT)
        
        # Свойства ящика
        self.health = 50
        self.is_broken = False
        self.max_health = 50

    def take_damage(self, damage, particle_system=None):
        """Получение урона ящиком"""
        if self.is_broken:
            return False
            
        self.health -= damage
        
        # Частицы при ударе (разные цвета для ящика с ключом)
        if particle_system:
            if self.has_key:
                # Золотистые частицы для ящика с ключом
                particle_system.add_particles(
                    self.rect.centerx, self.rect.centery,
                    'monster_hit', 5, color=(255, 215, 0)  # Золотой цвет
                )
            else:
                # Обычные частицы
                particle_system.add_particles(
                    self.rect.centerx, self.rect.centery,
                    'monster_hit', 5
                )
        
        if self.health <= 0:
            self.break_box(particle_system)
            return True  # Ящик сломан
        return False
    
    def break_box(self, particle_system=None):
        """Разрушение ящика"""
        self.is_broken = True
        
        # Частицы разрушения
        if particle_system:
            if self.has_key:
                particle_system.add_particles(
                    self.rect.centerx, self.rect.centery,
                    'monster_hit', 20, color=(255, 215, 0)
                )
            else:
                particle_system.add_particles(
                    self.rect.centerx, self.rect.centery,
                    'monster_hit', 15
                )
        
        # Звук разрушения
        if self.sound_manager:
            self.sound_manager.play_sound('box_hit')
        
        # УДАЛЯЕМ ящик из всех групп спрайтов
        self.kill()
        
        # Если есть фоновая стенка, она остается на месте
        # Если фоновой стенки нет (уличный ящик), то ничего не остается
        
        if hasattr(self, '_platforms_list_reference'):
            if self in self._platforms_list_reference:
                self._platforms_list_reference.remove(self)
        
        return self.has_key

class Key(pg.sprite.Sprite):
    """Класс ключа, который выпадает из ящика"""
    
    def __init__(self, x, y, sound_manager=None):
        pg.sprite.Sprite.__init__(self)
        self.sound_manager = sound_manager
        
        # Загрузка текстуры ключа
        try:
            # Загружаем спрайт-лист ключа (24 кадра по 32x32)
            key_sheet = pg.image.load('sprites/FON/location_1/key_32.png').convert_alpha()
            
            # Создаем список кадров анимации
            self.frames = []
            for i in range(24):  # 24 кадра
                frame = pg.Surface((32, 32), pg.SRCALPHA)
                # Вырезаем каждый кадр из спрайт-листа
                frame.blit(key_sheet, (0, 0), (i * 32, 0, 32, 32))
                self.frames.append(frame)
            
            # Настройки анимации
            self.current_frame = 0
            self.animation_speed = 0.1  # секунды на кадр
            self.last_update = pg.time.get_ticks()
            self.image = self.frames[self.current_frame]
            
        except Exception:
            # Запасной вариант - создаем простую анимацию
            self.frames = []
            for i in range(24):
                frame = pg.Surface((32, 32), pg.SRCALPHA)
                # Простая анимация - меняем оттенок и размер
                shade = 200 + (i * 2) % 55  # Меняем оттенок желтого
                size_mod = 2 if i % 2 == 0 else 0  # Легкое мерцание размера
                
                # Рисуем ключ
                pg.draw.rect(frame, (shade, shade, 0), (5, 10 + size_mod, 20, 5))  # Ручка
                pg.draw.rect(frame, (shade-50, shade-50, 0), (20, 5 + size_mod, 7, 20))  # Зубцы
                pg.draw.circle(frame, (shade-30, shade-30, 0), (10, 12 + size_mod), 3)  # Кольцо
                
                self.frames.append(frame)
            
            self.current_frame = 0
            self.animation_speed = 0.1
            self.last_update = pg.time.get_ticks()
            self.image = self.frames[self.current_frame]
        
        self.rect = pg.Rect(x, y, 32, 32)
        
        # Анимация парения
        self.float_timer = 0
        self.original_y = y
        self.collected = False
    
    def update(self, player=None, current_time=0):
        """Обновление состояния ключа"""
        if self.collected:
            return
        
        # ОБНОВЛЕНИЕ АНИМАЦИИ КАДРОВ КЛЮЧА
        now = pg.time.get_ticks()
        if now - self.last_update > self.animation_speed * 1000:
            self.last_update = now
            self.current_frame = (self.current_frame + 1) % len(self.frames)
            self.image = self.frames[self.current_frame]
        
        # АНИМАЦИЯ ПАРЕНИЯ (вверх-вниз)
        self.float_timer += 1
        if self.float_timer >= 60:
            self.float_timer = 0
            
        if self.float_timer < 30:
            self.rect.y = self.original_y - 3  # Поднимаемся
        else:
            self.rect.y = self.original_y + 1  # Опускаемся
            
        # ПРОВЕРКА СТОЛКНОВЕНИЯ С ИГРОКОМ
        if player and pg.sprite.collide_rect(self, player):
            self.collect(player)
    
    def collect(self, player):
        """Подбор ключа игроком"""
        self.collected = True
        player.has_key = True  # Даем игроку ключ
        
        # Звук подбора
        if self.sound_manager:
            self.sound_manager.play_sound('key')
        
        # Скрываем ключ
        self.kill()

class Cage(pg.sprite.Sprite):
    """Класс клетки, которая открывается ключом"""
    
    def __init__(self, x, y, location_type=1):
        pg.sprite.Sprite.__init__(self)
        
        # Создаем фоновую стенку с текстурой brick
        self.bg_wall = BackgroundPlatform(x, y, 'brick')
        
        # Загрузка текстуры клетки
        try:
            self.image = pg.image.load('sprites/FON/location_2/cell.png').convert_alpha()
            self.image = pg.transform.scale(self.image, (PLATFORM_WIDTH, PLATFORM_HEIGHT))
        except Exception:
            # Запасной вариант
            self.image = pg.Surface((PLATFORM_WIDTH, PLATFORM_HEIGHT), pg.SRCALPHA)
            self.image.fill((100, 100, 100, 200))  # Полупрозрачный серый
            # Рисуем решетку
            for i in range(0, PLATFORM_WIDTH, 8):
                pg.draw.line(self.image, (200, 200, 200), (i, 0), (i, PLATFORM_HEIGHT), 2)
            pg.draw.line(self.image, (200, 200, 200), (0, PLATFORM_HEIGHT//2), (PLATFORM_WIDTH, PLATFORM_HEIGHT//2), 2)
        
        self.rect = pg.Rect(x, y, PLATFORM_WIDTH, PLATFORM_HEIGHT)
        self.is_locked = True
        self.is_open = False
        self.has_collision = True  # Флаг наличия коллизии
    
    def try_open(self, player):
        """Попытка открыть клетку ключом"""
        if self.is_locked and player.has_key:
            self.open()
            return True
        return False
    
    def open(self, sound_manager=None):
        """Открытие клетки"""
        self.is_locked = False
        self.is_open = True
        self.has_collision = False  # Убираем коллизию
        
        
        if sound_manager:
            sound_manager.play_sound('cell_open')
        # Делаем клетку прозрачной или полностью убираем
        # self.image.set_alpha(100)  # Полупрозрачная
        # ИЛИ можно полностью скрыть:
        self.kill()
        
    def can_interact(self, player_rect):
        """Проверяет, может ли игрок взаимодействовать с клеткой"""
        dx = player_rect.centerx - self.rect.centerx
        dy = player_rect.centery - self.rect.centery
        distance = (dx * dx + dy * dy) ** 0.5
        return distance <= 100  # Дистанция взаимодействия
    
    def get_interaction_text(self, player):
        """Возвращает текст для взаимодействия"""
        if self.is_locked:
            if player.has_key:
                return "Нажмите E чтобы открыть"
            else:
                return "У вас нет ключа, найдите его!"
        else:
            return "Клетка открыта"