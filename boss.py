import pygame
import pyganim
import math

class Boss(pygame.sprite.Sprite):
    def __init__(self, x, y, sound=None, particle_system=None):
        pygame.sprite.Sprite.__init__(self)
        
        self.sound = sound
        self.particle_system = particle_system
        
        # Размеры босса
        self.width = 128
        self.height = 128
        
        # Создание поверхности для спрайта
        self.image = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        self.rect = pygame.Rect(x, y, self.width, self.height)
        
        # Система здоровья босса
        self.max_health = 500
        self.health = self.max_health
        self.is_dead = False
        
        # Система атаки
        self.attack_damage = 3
        self.attack_cooldown = 0
        self.attack_range = 80  # Дистанция атаки
        self.attack_rate = 30   # Частота атак (в кадрах)
        
        # Скорость движения
        self.speed = 2
        self.chase_speed = 3    # Скорость преследования
        
        # Таймеры и состояния
        self.hurt_timer = 0
        self.invincible_timer = 0
        self.is_invincible = False
        
        # Направление взгляда
        self.facing_right = True
        
        # Загрузка анимаций
        self.load_animations()
        
        # Ссылка на игрока для преследования
        self.player_reference = None
        
    def load_animations(self):
        """Загрузка анимаций босса"""
        
        # Анимация idle (ожидания)
        idle_frames = []
        try:
            # Создаем простую анимацию из цветных прямоугольников
            colors = [(200, 0, 0), (220, 0, 0), (240, 0, 0), (220, 0, 0)]
            for i, color in enumerate(colors):
                frame_surface = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
                # Рисуем тело босса
                pygame.draw.ellipse(frame_surface, color, (10, 10, 108, 108))
                # Глаза
                pygame.draw.ellipse(frame_surface, (255, 255, 0), (30, 40, 20, 20))
                pygame.draw.ellipse(frame_surface, (255, 255, 0), (78, 40, 20, 20))
                # Рот
                mouth_y = 60 + (i * 2)  # Анимируем рот
                pygame.draw.arc(frame_surface, (100, 0, 0), (40, mouth_y, 48, 30), 0, math.pi, 3)
                
                idle_frames.append((frame_surface, 0.2))
                
        except Exception as e:
            print(f"Ошибка загрузки анимации босса: {e}")
            # Запасная анимация
            for i in range(4):
                frame_surface = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
                color_val = 200 + (i * 10)
                frame_surface.fill((color_val, 0, 0, 200))
                idle_frames.append((frame_surface, 0.2))
        
        self.anim_idle = pyganim.PygAnimation(idle_frames)
        self.anim_idle.play()
        
        # Анимация получения урона
        hurt_frames = []
        for i in range(3):
            frame_surface = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
            frame_surface.fill((255, 100, 100, 200))  # Красный при уроне
            hurt_frames.append((frame_surface, 0.1))
            
        self.anim_hurt = pyganim.PygAnimation(hurt_frames)
        self.anim_hurt.play()
        
        # Анимация смерти
        death_frames = []
        for i in range(5):
            frame_surface = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
            alpha = 200 - (i * 40)
            frame_surface.fill((150, 0, 0, alpha))
            death_frames.append((frame_surface, 0.2))
            
        self.anim_death = pyganim.PygAnimation(death_frames)
        self.anim_death.play()
    
    def take_damage(self, damage):
        """Обработка получения урона боссом"""
        if self.is_dead or self.is_invincible:
            return
            
        self.health -= damage
        self.hurt_timer = 15
        self.is_invincible = True
        self.invincible_timer = 30  # 0.5 секунды неуязвимости
        
        # Частицы при получении урона
        if self.particle_system:
            self.particle_system.add_particles(
                self.rect.centerx, self.rect.centery,
                'monster_hit', 15, color=(255, 50, 50)
            )
        
        if self.sound:
            self.sound.play_sound('monster_hurt')
        
        if self.health <= 0:
            self.health = 0
            self.die()
    
    def die(self):
        """Смерть босса"""
        self.is_dead = True
        
        # Частицы при смерти
        if self.particle_system:
            self.particle_system.add_particles(
                self.rect.centerx, self.rect.centery,
                'monster_hit', 30, color=(255, 0, 0)
            )
        
        if self.sound:
            self.sound.play_sound('monster_death')
    
    def draw_health_bar(self, surface, camera):
        """Отрисовка полоски здоровья босса"""
        if self.is_dead:
            return
            
        # Позиция полоски здоровья над боссом (в мировых координатах)
        bar_width = 120
        bar_height = 12
        bar_x = self.rect.centerx - bar_width // 2
        bar_y = self.rect.top - 25
        
        # Применяем трансформацию камеры
        screen_x = bar_x + camera.state.x
        screen_y = bar_y + camera.state.y
        
        # Фон полоски (черный)
        pygame.draw.rect(surface, (0, 0, 0), (screen_x, screen_y, bar_width, bar_height))
        
        # Заливка полоски (красный)
        health_percent = self.health / self.max_health
        fill_width = int(bar_width * health_percent)
        if fill_width > 0:
            # Градиент от зеленого к красному в зависимости от здоровья
            if health_percent > 0.5:
                # Зеленый -> желтый
                green = 255
                red = int(255 * (1 - (health_percent - 0.5) * 2))
            else:
                # Желтый -> красный
                red = 255
                green = int(255 * (health_percent * 2))
            
            color = (red, green, 0)
            pygame.draw.rect(surface, color, (screen_x, screen_y, fill_width, bar_height))
        
        # Рамка полоски (белая)
        pygame.draw.rect(surface, (255, 255, 255), (screen_x, screen_y, bar_width, bar_height), 2)
        
        # Текст с текущим здоровьем
        font = pygame.font.Font(None, 24)
        health_text = f"{int(self.health)}/{self.max_health}"
        text_surface = font.render(health_text, True, (255, 255, 255))
        text_rect = text_surface.get_rect(center=(screen_x + bar_width // 2, screen_y - 10))
        surface.blit(text_surface, text_rect)
    
    def update(self, platforms, player=None):
        """Обновление состояния босса"""
        if self.is_dead:
            # Обработка анимации смерти
            self.image.fill((0, 0, 0, 0))
            self.anim_death.blit(self.image, (0, 0))
            return
            
        # Сохраняем ссылку на игрока
        if player:
            self.player_reference = player
        
        # Обновление таймеров
        if self.hurt_timer > 0:
            self.hurt_timer -= 1
            
        if self.is_invincible:
            self.invincible_timer -= 1
            if self.invincible_timer <= 0:
                self.is_invincible = False
        
        if self.attack_cooldown > 0:
            self.attack_cooldown -= 1
        
        # Очистка изображения
        self.image.fill((0, 0, 0, 0))
        
        # Выбор анимации
        if self.hurt_timer > 0:
            self.anim_hurt.blit(self.image, (0, 0))
        else:
            self.anim_idle.blit(self.image, (0, 0))
        
        # ПРЕСЛЕДОВАНИЕ ИГРОКА
        if self.player_reference and not self.is_dead:
            self.chase_player()
            
        # ПРОВЕРКА СТОЛКНОВЕНИЙ С ПЛАТФОРМАМИ
        self.handle_collisions(platforms)
        
        # АТАКА ИГРОКА
        if self.player_reference and self.attack_cooldown <= 0:
            self.attack_player()
    
    def chase_player(self):
        """Преследование игрока"""
        if self.is_dead:
            return
            
        player = self.player_reference
        
        # Расчет направления к игроку
        dx = player.rect.centerx - self.rect.centerx
        dy = player.rect.centery - self.rect.centery
        
        # Обновление направления взгляда
        self.facing_right = dx > 0
        
        # Нормализация направления
        distance = max(1, math.sqrt(dx * dx + dy * dy))  # Избегаем деления на 0
        
        # Движение к игроку (только если достаточно далеко)
        if distance > self.attack_range / 2:
            move_x = (dx / distance) * self.chase_speed
            move_y = (dy / distance) * self.chase_speed
            
            # Сохраняем старую позицию Y для возможной обработки коллизий
            # Переменная old_x не используется, заменяем её на _
            _, _ = self.rect.x, self.rect.y
            
            # Движение
            self.rect.x += move_x
            self.rect.y += move_y
            
            # ВАРИАНТ: Если нужно использовать старую позицию для коллизий
            # можно добавить обработку здесь
            # if self.check_collision_with_walls():
            #     self.rect.x, self.rect.y = old_x, old_y  # Откат позиции
    
    def attack_player(self):
        """Атака игрока"""
        if not self.player_reference or self.is_dead:
            return
            
        player = self.player_reference
        
        # Расчет расстояния до игрока
        dx = self.rect.centerx - player.rect.centerx
        dy = self.rect.centery - player.rect.centery
        distance = math.sqrt(dx * dx + dy * dy)
        
        # Если игрок в радиусе атаки - наносим урон
        if distance <= self.attack_range:
            player.take_damage(self.attack_damage)
            self.attack_cooldown = self.attack_rate
            
            # Частицы атаки
            if self.particle_system:
                self.particle_system.add_particles(
                    player.rect.centerx, player.rect.centery,
                    'monster_hit', 10, color=(255, 0, 0)
                )
            
            # Звук атаки
            if self.sound:
                self.sound.play_sound('monster_attack')
    
    def handle_collisions(self, platforms):
        """Обработка столкновений с платформами"""
        for platform in platforms:
            if pygame.sprite.collide_rect(self, platform):
                self.resolve_collision(platform)
    
    def resolve_collision(self, platform):
        """Разрешение отдельного столкновения"""
        dx = self.rect.centerx - platform.rect.centerx
        dy = self.rect.centery - platform.rect.centery
        
        # Определяем сторону столкновения и обрабатываем
        if abs(dx) > abs(dy):  # Горизонтальное столкновение
            self.rect.left = platform.rect.right if dx > 0 else self.rect.left
            self.rect.right = platform.rect.left if dx < 0 else self.rect.right
        else:  # Вертикальное столкновение
            self.rect.top = platform.rect.bottom if dy > 0 else self.rect.top
            self.rect.bottom = platform.rect.top if dy < 0 else self.rect.bottom
                
                
    def get_health_percentage(self):
        """Возвращает процент здоровья босса"""
        return self.health / self.max_health
