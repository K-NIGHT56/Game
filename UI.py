import pygame

class HealthBar:
    """
    КЛАСС ДЛЯ ОТОБРАЖЕНИЯ ПОЛОСКИ ЗДОРОВЬЯ ИГРОКА
    """
    
    def __init__(self, player):
        """
        Инициализация полоски здоровья
        player: ссылка на объект игрока для отслеживания здоровья
        """
        self.player = player  # Сохраняем ссылку на игрока для доступа к его здоровью
        
        # ЗАГРУЗКА СПРАЙТ-ЛИСТА С ПОЛОСКАМИ ЗДОРОВЬЯ
        self.hp_sheet = pygame.image.load('sprites/UI/hp/dragonhpbar.png').convert_alpha()
        
        # РАЗМЕРЫ ОДНОГО КАДРА В СПРАЙТ-ЛИСТЕ
        self.frame_width = 112    # Ширина одного состояния здоровья в пикселях
        self.frame_height = 32    # Высота одного состояния здоровья в пикселях
        self.total_frames = 8     # Общее количество состояний в спрайт-листе
        
        # РАЗМЕРЫ И ПОЗИЦИЯ НА ЭКРАНЕ
        self.bar_width = 250      # Ширина полоски здоровья на экране
        self.bar_height = 50      # Высота полоски здоровья на экране
        self.x = 10               # Позиция X на экране (от левого края)
        self.y = 10               # Позиция Y на экране (от верхнего края)
        
    def draw(self, surface):
        """
        ВЫЧИСЛЕНИЕ ТЕКУЩЕГО СОСТОЯНИЯ ЗДОРОВЬЯ В ПРОЦЕНТАХ
        От 0.0 (0%) до 1.0 (100%)
        """
        health_percent = self.player.health / self.player.max_health
        
        # ОПРЕДЕЛЕНИЕ ИНДЕКСА КАДРА ИЗ СПРАЙТ-ЛИСТА
        # Умножаем процент на (total_frames - 1) чтобы получить индекс от 0 до 7
        frame_index = int(health_percent * (self.total_frames - 1))
        # Ограничиваем индекс в допустимых пределах (0-7)
        frame_index = max(0, min(frame_index, self.total_frames - 1))
        
        frame_index = (self.total_frames - 1) - frame_index
        
        # ИЗВЛЕЧЕНИЕ НУЖНОГО КАДРА ИЗ СПРАЙТ-ЛИСТА
        frame_rect = pygame.Rect(
            frame_index * self.frame_width,  # X позиция кадра в спрайт-листе
            0,                               # Y позиция (все кадры в одном ряду)
            self.frame_width,                # Ширина вырезаемой области
            self.frame_height                # Высота вырезаемой области
        )
        # Вырезаем нужный кадр из спрайт-листа
        current_frame = self.hp_sheet.subsurface(frame_rect)
        
        # МАСШТАБИРОВАНИЕ КАДРА ДО РАЗМЕРОВ ЭКРАННОЙ ПОЛОСКИ
        scaled_frame = pygame.transform.scale(
            current_frame, 
            (self.bar_width, self.bar_height)
        )
        
        # ОТРИСОВКА ПОЛОСКИ ЗДОРОВЬЯ НА ЭКРАНЕ
        surface.blit(scaled_frame, (self.x, self.y))
        
        # ОТОБРАЖЕНИЕ ТЕКСТА С ТОЧНЫМ КОЛИЧЕСТВОМ ЗДОРОВЬЯ
        font = pygame.font.Font(None, 28)  # Создание шрифта среднего размера
        # Форматирование текста: "текущее_здоровье/максимальное_здоровье"
        health_text = f"{int(self.player.health)}/{self.player.max_health}"
        # Создание поверхности с текстом (белый цвет)
        text_surface = font.render(health_text, True, (255, 255, 255))
        # Отрисовка текста справа от полоски здоровья
        surface.blit(text_surface, (self.x + self.bar_width + 10, self.y + 10))