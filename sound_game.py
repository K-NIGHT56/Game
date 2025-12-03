import pygame
import os

class Sound:
    """
    КЛАСС ДЛЯ УПРАВЛЕНИЯ ВСЕМИ ЗВУКАМИ В ИГРЕ
    Централизованное управление звуковыми эффектами и музыкой
    """
    
    # КОНСТАНТЫ ДЛЯ ПУТЕЙ К ЗВУКОВЫМ ФАЙЛАМ
    SOUNDS_PATH = 'sounds/'
    
    # ЗВУКИ ДЛЯ ГЕРОЯ
    HERO_ATTACK = 'hero_attack.wav'
    HERO_JUMP = 'jump.mp3'
    HERO_HURT = 'hero_hurt.mp3'
    HERO_DEATH = 'hero_dead.mp3'
    HERO_RUN = 'hero_run.mp3'
    
    # ЗВУКИ ДЛЯ МОНСТРОВ
    MONSTER_HURT = 'monstr_dead.wav'
    MONSTER_DEATH = 'monstr_dead.wav'
    
    # ЗВУКИ ДЛЯ ПРЕДМЕТОВ
    HEALTH_PICKUP = 'health.wav'
    DOOR_OPEN = 'cell.mp3'
    
    # ЗВУКИ ДЛЯ ЯЩИКОВ И КЛЮЧЕЙ
    BOX_HIT = 'box.mp3'
    KEY_PICKUP = 'podbor.mp3'
    CELL_OPEN = 'cell.mp3'
    
    def __init__(self):
        """Инициализация миксера и загрузка всех звуков"""
        # Инициализация миксера PyGame
        pygame.mixer.init(frequency=22050, size=-16, channels=2, buffer=512)
        
        # Словари для хранения звуков и музыки
        self.sounds = {}
        self.music = {}
        
        # Громкость по умолчанию
        self.sound_volume = 0.7
        self.music_volume = 0.5
        
        # Загрузка всех звуков при создании
        self.load_sounds()
    
    def load_sounds(self):
        """Загрузка всех звуковых эффектов и музыки"""
        try:
            # ФУНКЦИЯ ДЛЯ СОЗДАНИЯ ПОЛНОГО ПУТИ
            def sound_path(filename):
                return f"{self.SOUNDS_PATH}{filename}"
            
            # ЗВУКИ ДЛЯ ГЕРОЯ
            self.sounds['hero_attack'] = pygame.mixer.Sound(sound_path(self.HERO_ATTACK))
            self.sounds['hero_jump'] = pygame.mixer.Sound(sound_path(self.HERO_JUMP))
            self.sounds['hero_hurt'] = pygame.mixer.Sound(sound_path(self.HERO_HURT))
            self.sounds['hero_death'] = pygame.mixer.Sound(sound_path(self.HERO_DEATH))
            self.sounds['hero_run'] = pygame.mixer.Sound(sound_path(self.HERO_RUN))
            
            # ЗВУКИ ДЛЯ МОНСТРОВ
            self.sounds['monster_hurt'] = pygame.mixer.Sound(sound_path(self.MONSTER_HURT))
            self.sounds['monster_death'] = pygame.mixer.Sound(sound_path(self.MONSTER_DEATH))
            
            # ЗВУКИ ДЛЯ ПРЕДМЕТОВ
            self.sounds['health_pickup'] = pygame.mixer.Sound(sound_path(self.HEALTH_PICKUP))
            self.sounds['door_open'] = pygame.mixer.Sound(sound_path(self.DOOR_OPEN))
            
            # ЗВУКИ ДЛЯ ЯЩИКОВ И КЛЮЧЕЙ
            self.sounds['box_hit'] = pygame.mixer.Sound(sound_path(self.BOX_HIT))
            self.sounds['key'] = pygame.mixer.Sound(sound_path(self.KEY_PICKUP))
            self.sounds['cell_open'] = pygame.mixer.Sound(sound_path(self.CELL_OPEN))
            
            # ЗВУКИ ДЛЯ ИНТЕРФЕЙСА
            self.sounds['menu_select'] = pygame.mixer.Sound(sound_path(self.HERO_ATTACK))  # Запасной звук
            self.sounds['button_click'] = pygame.mixer.Sound(sound_path(self.HERO_ATTACK))  # Запасной звук
            
            # Установка громкости для звуков
            for sound in self.sounds.values():
                sound.set_volume(self.sound_volume)
                
            print("Все звуки успешно загружены!")
            
        except pygame.error as e:
            print(f"Ошибка загрузки звуков: {e}")
    
    def play_sound(self, sound_name, loops=0):
        """
        Воспроизведение звукового эффекта
        sound_name: название звука из словаря sounds
        loops: количество повторений (0 - один раз, -1 - бесконечно)
        """
        if sound_name in self.sounds:
            self.sounds[sound_name].play(loops=loops)
    
    def stop_sound(self, sound_name):
        """Остановка конкретного звука"""
        if sound_name in self.sounds:
            self.sounds[sound_name].stop()
    
    def play_music(self, music_path, loops=-1):
        """
        Воспроизведение фоновой музыки
        
        Args:
            music_path: полный путь к файлу музыки
            loops: количество повторений (-1 - бесконечно)
        """
        try:
            if os.path.exists(music_path):
                pygame.mixer.music.load(music_path)
                pygame.mixer.music.set_volume(self.music_volume)
                pygame.mixer.music.play(loops=loops)
                print(f"Музыка загружена: {music_path}")
            else:
                print(f"Файл музыки не найден: {music_path}")
        except pygame.error as e:
            print(f"Ошибка загрузки музыки {music_path}: {e}")
    
    def stop_music(self):
        """Остановка фоновой музыки"""
        pygame.mixer.music.stop()
    
    def pause_music(self):
        """Пауза музыки"""
        pygame.mixer.music.pause()
    
    def unpause_music(self):
        """Продолжение музыки после паузы"""
        pygame.mixer.music.unpause()
    
    def set_sound_volume(self, volume):
        """
        Установка громкости звуковых эффектов
        
        Args:
            volume: громкость от 0.0 до 1.0
        """
        self.sound_volume = max(0.0, min(1.0, volume))
        for sound in self.sounds.values():
            sound.set_volume(self.sound_volume)
    
    def set_music_volume(self, volume):
        """
        Установка громкости музыки
        
        Args:
            volume: громкость от 0.0 до 1.0
        """
        self.music_volume = max(0.0, min(1.0, volume))
        pygame.mixer.music.set_volume(self.music_volume)
    
    def fadeout_music(self, fade_time=1000):
        """
        Плавное затухание музыки
        
        Args:
            fade_time: время затухания в миллисекундах
        """
        pygame.mixer.music.fadeout(fade_time)