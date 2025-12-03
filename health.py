import pygame as pg

class HealthPack(pg.sprite.Sprite):
    def __init__(self, x, y, sound_manager=None):  # ИСПРАВЛЕНО: добавлен sound_manager
        # Инициализация родительского класса Sprite
        pg.sprite.Sprite.__init__(self)
        
        # Менеджер звуков
        self.sound_manager = sound_manager  # ИСПРАВЛЕНО: сохраняем sound_manager
        
        # Создание поверхности для спрайта с прозрачностью (альфа-канал)
        self.image = pg.Surface((32, 32), pg.SRCALPHA)
        # Прямоугольник для позиционирования и коллизии
        self.rect = pg.Rect(x, y, 32, 32)
        
        # ЗАГРУЗКА И ПОДГОТОВКА ГРАФИКИ АПТЕЧКИ
        # Загружаем спрайт аптечки из файла
        self.sprite_image = pg.image.load('sprites/food/apple.png').convert_alpha()
        # Масштабируем изображение до нужного размера (32x32 пикселя)
        self.sprite_image = pg.transform.scale(self.sprite_image, (32, 32))
        # Сохраняем оригинальное изображение для возможного повторного использования
        self.original_image = self.sprite_image.copy()
        
        # Отображаем изображение на поверхности спрайта
        self.image.blit(self.original_image, (0, 0))
        
        # СИСТЕМА АНИМАЦИИ ПЛАВАЮЩЕГО ДВИЖЕНИЯ
        self.float_timer = 0      # Таймер для управления анимацией
        self.original_y = y       # Сохраняем исходную позицию Y для анимации
        
        # Добавляем свойства для аптечки
        self.heal_amount = 25  # Количество здоровья, которое восстанавливает аптечка
        self.collected = False  # Флаг, была ли аптечка подобрана
        
    def update(self, player=None):
        """
        Основной метод обновления состояния аптечки
        Вызывается каждый кадр игры
        
        Args:
            player: ссылка на объект игрока для проверки столкновения (опционально)
        """
        # Если аптечка уже подобрана, ничего не делаем
        if self.collected:
            return
        
        # ПРОСТАЯ АНИМАЦИЯ ПЛАВАЮЩЕГО ДВИЖЕНИЯ ВВЕРХ-ВНИЗ
        self.float_timer += 1
        if self.float_timer >= 60:
            self.float_timer = 0
            
        # ЛОГИКА ДВИЖЕНИЯ ВВЕРХ-ВНИЗ:
        if self.float_timer < 30:
            self.rect.y = self.original_y - 5  # Поднимаемся на 5 пикселей
        else:
            self.rect.y = self.original_y + 2  # Опускаемся на 2 пикселя
            
        # ПРОВЕРКА СТОЛКНОВЕНИЯ С ИГРОКОМ
        if player and not self.collected:
            if pg.sprite.collide_rect(self, player):
                self.collect(player)
    
    def collect(self, player):
        """
        Обрабатывает подбор аптечки игроком
        """
        # Восстанавливаем здоровье игроку
        player.heal(self.heal_amount)
        
        # Воспроизводим звук подбора, если есть менеджер звуков
        if self.sound_manager:
            self.sound_manager.play_sound('health_pickup')  # ДОБАВЛЕНО: звук подбора
        
        # Помечаем аптечку как подобранную
        self.collected = True
        
        # Скрываем аптечку (удаляем из всех групп спрайтов)
        self.kill()