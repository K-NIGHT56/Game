import pygame
import pyganim
from objects import BackgroundPlatform

class Princess(pygame.sprite.Sprite):
    def __init__(self, x, y, sound=None):
        pygame.sprite.Sprite.__init__(self)
        
        self.sound = sound
        self.x = x
        self.y = y
        
        # Размеры спрайта принцессы
        self.width = 64
        self.height = 64
        
        # Создание поверхности для спрайта
        self.image = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        self.rect = pygame.Rect(x, y, self.width, self.height)
        
        # Создаем фоновую стенку (как у других объектов)
        self.bg_wall = self.create_background_wall(x, y)
        
        # Загрузка и подготовка анимации
        self.load_animations()
        
        # Таймер для анимации плавающего движения
        self.float_timer = 0
        self.original_y = y
        
        # Переменные для диалога
        self.dialogues = [
            "Спасибо, что спас меня!",
            "Но это не конец... Под землёй пробудилось древнее зло!",
            "Нужно его победить!"
        ]
        self.current_dialogue = 0
        self.show_dialogue = False
        self.dialogue_timer = 0
        self.dialogue_duration = 3000  # 3 секунды на каждую реплику
        self.is_saved = False
        
    def create_background_wall(self, x, y):
        """Создает фоновую стенку для принцессы"""
        try:
            # Создаем временный спрайт для загрузки текстуры
            return BackgroundPlatform(x, y, 'brick')
        except Exception:
            # Запасной вариант если импорт не работает
            bg_surface = pygame.Surface((64, 64))
            bg_surface.fill((100, 100, 100))  # Серый цвет как запасной вариант
            return bg_surface
        
    def load_animations(self):
        """Загрузка анимаций принцессы"""
        
        # Создаем список кадров для анимации idle
        idle_frames = []
        
        try:
            # Загружаем все 5 кадров принцессы
            for i in range(1, 6):
                frame_path = f'sprites/princess/idle/princess_{i}.png'
                frame_image = pygame.image.load(frame_path).convert_alpha()
                frame_image = pygame.transform.scale(frame_image, (self.width, self.height))
                idle_frames.append((frame_image, 0.2))  # 0.2 секунды на кадр
                
        except pygame.error:
            # Запасная анимация если изображения не загрузились
            print("Не удалось загрузить изображения принцессы, создаю запасную анимацию")
            colors = [(255, 200, 200), (255, 180, 180), (255, 200, 200), (255, 220, 220), (255, 200, 200)]
            for i, color in enumerate(colors):
                frame_surface = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
                # Рисуем простую фигуру принцессы
                pygame.draw.ellipse(frame_surface, color, (10, 10, 44, 44))  # Голова
                pygame.draw.rect(frame_surface, (200, 150, 200), (15, 54, 34, 20))  # Тело
                pygame.draw.rect(frame_surface, (150, 100, 150), (20, 54, 24, 5))  # Платье
                idle_frames.append((frame_surface, 0.3))
        
        # Создаем анимацию
        self.anim_idle = pyganim.PygAnimation(idle_frames)
        self.anim_idle.play()
        
    def update(self):
        """Обновление состояния принцессы"""
        # Обновляем анимацию
        self.image.fill((0, 0, 0, 0))  # Очищаем с прозрачностью
        self.anim_idle.blit(self.image, (0, 0))
        
        # Анимация легкого плавающего движения
        self.float_timer += 1
        if self.float_timer >= 60:
            self.float_timer = 0
            
        # Плавное движение вверх-вниз
        if self.float_timer < 30:
            self.rect.y = self.original_y - 2
        else:
            self.rect.y = self.original_y + 1
            
        # Обновление таймера диалога
        if self.show_dialogue:
            self.dialogue_timer += 1
            if self.dialogue_timer >= self.dialogue_duration / 16.67:  # ~60 FPS
                self.dialogue_timer = 0
                self.current_dialogue += 1
                if self.current_dialogue >= len(self.dialogues):
                    self.show_dialogue = False
                    self.current_dialogue = 0
    
    def interact(self, player):
        """Взаимодействие игрока с принцессой"""
        if not self.is_saved:
            self.is_saved = True
            self.show_dialogue = True
            self.dialogue_timer = 0
            self.current_dialogue = 0
            
            # Можно добавить звук спасения
            if self.sound:
                self.sound.play_sound('princess_saved')
            
            return True
        return False
    
    def get_current_dialogue(self):
        """Возвращает текущую реплику диалога"""
        if self.show_dialogue and self.current_dialogue < len(self.dialogues):
            return self.dialogues[self.current_dialogue]
        return None
    
    def can_interact(self, player_rect):
        """Проверяет, может ли игрок взаимодействовать с принцессой"""
        if self.is_saved:
            return False
            
        dx = player_rect.centerx - self.rect.centerx
        dy = player_rect.centery - self.rect.centery
        distance = (dx * dx + dy * dy) ** 0.5
        return distance <= 80  # Дистанция взаимодействия
    
    def get_interaction_text(self):
        """Возвращает текст подсказки для взаимодействия"""
        if not self.is_saved:
            return "Нажмите E чтобы спасти принцессу"
        return "Принцесса спасена!"