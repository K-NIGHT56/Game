import pygame as pg

class Door(pg.sprite.Sprite):
    """Класс двери, которая открывается после выполнения условий"""
    
    def __init__(self, x, y, sound_manager=None):
        pg.sprite.Sprite.__init__(self)
        self.sound_manager = sound_manager
        
        # Создаем фоновую стенку
        try:
            from objects import BackgroundPlatform
            self.bg_wall = BackgroundPlatform(x, y, 'brick')
        except Exception:
            # Запасной вариант если импорт не работает
            self.bg_wall = None
        
        # Загружаем текстуры двери
        try:
            # Закрытая дверь
            self.closed_image = pg.image.load('sprites/FON/location_1/door.png').convert_alpha()
            self.closed_image = pg.transform.scale(self.closed_image, (64, 64))
            
            # Открытая дверь с фоновой текстурой
            self.open_image = pg.Surface((64, 64), pg.SRCALPHA)
            # Загружаем фоновую текстуру brick
            try:
                bg_texture = pg.image.load('sprites/FON/location_1/brick.png').convert_alpha()
                bg_texture = pg.transform.scale(bg_texture, (64, 64))
                self.open_image.blit(bg_texture, (0, 0))
            except Exception:
                # Запасной фон если текстура не загрузилась
                self.open_image.fill(pg.Color("#888888"))
            
            # Добавляем изображение открытой двери поверх фона
            door_open_img = pg.image.load('sprites/FON/location_1/door_2.png').convert_alpha()
            door_open_img = pg.transform.scale(door_open_img, (64, 64))
            self.open_image.blit(door_open_img, (0, 0))
            
        except Exception:
            # Запасные текстуры если файлы не загрузились
            self.closed_image = pg.Surface((64, 64))
            self.closed_image.fill(pg.Color("#8B4513"))  # Коричневый для закрытой двери
            
            self.open_image = pg.Surface((64, 64))
            self.open_image.fill(pg.Color("#654321"))  # Темно-коричневый для открытой двери
        
        self.image = self.closed_image
        self.rect = pg.Rect(x, y, 64, 64)
        
        # Состояние двери
        self.is_open = False
        self.has_collision = True  # Изначально дверь закрыта и имеет коллизию
        
        # Условия для открытия
        self.conditions_met = False
        self.enemies_killed = 0
        self.princess_saved = False
        self.total_enemies = 0
        
    def set_conditions(self, total_enemies):
        """Устанавливает общее количество врагов для условий"""
        self.total_enemies = total_enemies
        
    def update_conditions(self, enemies_killed, princess_saved):
        """Обновляет условия открытия двери"""
        self.enemies_killed = enemies_killed
        self.princess_saved = princess_saved
        
        # Проверяем условия: все враги убиты И принцесса спасена
        new_conditions_met = (enemies_killed >= self.total_enemies and princess_saved)
        
        # Если условия только что выполнились - открываем дверь
        if new_conditions_met and not self.conditions_met:
            self.conditions_met = True
            self.open()
            
    def open(self):
        """Открывает дверь"""
        if not self.is_open:
            self.is_open = True
            self.has_collision = False  # УБИРАЕМ КОЛЛИЗИЮ при открытии
            self.image = self.open_image
            
            # Звук открытия двери
            if self.sound_manager:
                self.sound_manager.play_sound('door_open')
            print("Дверь открыта! Коллизия убрана.")
                
    def close(self):
        """Закрывает дверь"""
        self.is_open = False
        self.has_collision = True  # Возвращаем коллизию при закрытии
        self.image = self.closed_image
        
    def can_interact(self, player_rect):
        """Проверяет, может ли игрок взаимодействовать с дверью"""
        if self.is_open:
            return False
            
        dx = player_rect.centerx - self.rect.centerx
        dy = player_rect.centery - self.rect.centery
        distance = (dx * dx + dy * dy) ** 0.5
        return distance <= 100
        
    def get_interaction_text(self):
        """Возвращает текст для взаимодействия"""
        if not self.is_open:
            if self.conditions_met:
                return "Дверь открыта! Можете пройти"
            else:
                enemies_left = self.total_enemies - self.enemies_killed
                if not self.princess_saved:
                    return f"Дверь закрыта. Осталось врагов: {enemies_left}, спасите принцессу!"
                else:
                    return f"Дверь закрыта. Осталось врагов: {enemies_left}"
        return "Дверь открыта"