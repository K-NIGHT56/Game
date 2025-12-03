import pygame
import time

class Background:
    """
    КЛАСС ДЛЯ УПРАВЛЕНИЯ ФОНАМИ УРОВНЕЙ
    Для уровня 1 фон меняется автоматически каждые 15 секунд
    Для уровней 2 и 3 используется статичный фон
    """
    
    def __init__(self, screen_width, screen_height):
        self.screen_width = screen_width
        self.screen_height = screen_height
        self.backgrounds = []
        self.current_bg_index = 0
        self.last_switch_time = 0
        self.switch_interval = 15  # 15 секунд для переключения фона
        self.load_backgrounds()
    
    def load_backgrounds(self):
        """Загружает фоны для всех локаций"""
        bg_paths = [
            'sprites/FON/location_1/city.png',      # Локация 1: Город - фон 1
            'sprites/FON/location_1/city_2.png',    # Локация 1: Город - фон 2
            'sprites/FON/location_2/castle.png',    # Локация 2: Замок  
            'sprites/FON/location_3/cave.png'       # Локация 3: Пещеры
        ]
        
        for path in bg_paths:
            try:
                bg_image = pygame.image.load(path).convert()
                bg_image = pygame.transform.scale(bg_image, (self.screen_width, self.screen_height))
                self.backgrounds.append(bg_image)
            except (pygame.error, OSError) as error:
                # Создаем запасной фон если изображение не загрузилось
                print(f"Не удалось загрузить фоновое изображение {path}: {error}")
                fallback_bg = pygame.Surface((self.screen_width, self.screen_height))
                if 'location_1' in path and 'city_2' not in path:
                    fallback_bg.fill((100, 150, 200))  # Синий для города
                elif 'location_1' in path and 'city_2' in path:
                    fallback_bg.fill((80, 130, 180))   # Темно-синий для города 2
                elif 'location_2' in path:
                    fallback_bg.fill((150, 100, 100))  # Красный для замка
                elif 'location_3' in path:
                    fallback_bg.fill((80, 80, 100))    # Темный для пещер
                else:
                    fallback_bg.fill((0, 0, 0))
                self.backgrounds.append(fallback_bg)
        
        self.last_switch_time = time.time()
    
    def get_current_background(self, current_level=1):
        """
        Возвращает текущее фоновое изображение
        Для уровня 1 автоматически переключает фон каждые 15 секунд
        """
        if current_level == 1 and len(self.backgrounds) >= 2:
            # Для уровня 1 проверяем, нужно ли переключить фон
            current_time = time.time()
            if current_time - self.last_switch_time >= self.switch_interval:
                self.current_bg_index = (self.current_bg_index + 1) % 2  # Только между 0 и 1
                self.last_switch_time = current_time
            return self.backgrounds[self.current_bg_index]
        
        elif current_level == 2 and len(self.backgrounds) >= 3:
            # Для уровня 2 всегда возвращаем фон замка
            return self.backgrounds[2]
        
        elif current_level == 3 and len(self.backgrounds) >= 4:
            # Для уровня 3 всегда возвращаем фон пещер
            return self.backgrounds[3]
        
        # Запасной вариант
        if self.backgrounds:
            return self.backgrounds[0]
        return None
    
    def switch_background(self):
        """Ручное переключение фона (только для уровня 1)"""
        if len(self.backgrounds) >= 2:
            self.current_bg_index = (self.current_bg_index + 1) % 2
            self.last_switch_time = time.time()
            return True
        return False
    
    def set_background(self, index, current_level=1):
        """
        Устанавливает конкретный фон по индексу
        Для уровня 1 доступны только индексы 0 и 1
        """
        if current_level == 1 and 0 <= index < 2:  # Объединенная проверка
            # Только первые два фона для уровня 1
            self.current_bg_index = index
            self.last_switch_time = time.time()
            return True
        elif current_level == 2 and len(self.backgrounds) >= 3:  # Объединенная проверка
            self.current_bg_index = 2  # Фиксированный фон для уровня 2
            return True
        elif current_level == 3 and len(self.backgrounds) >= 4:  # Объединенная проверка
            self.current_bg_index = 3  # Фиксированный фон для уровня 3
            return True
        return False
    
    def get_background_count(self):
        return len(self.backgrounds)
    
    def reset_timer(self):
        """Сбрасывает таймер переключения фона"""
        self.last_switch_time = time.time()