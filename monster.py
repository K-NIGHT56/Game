import pygame
import secrets
import pyganim

class FlyingEnemy(pygame.sprite.Sprite):
    def __init__(self, x, y, sound=None, particle_system=None): 
        super().__init__()
        self.sound = sound
        self.particle_system = particle_system
        
        # Создание поверхности для спрайта с прозрачностью
        self.image = pygame.Surface((64,64), pygame.SRCALPHA)
        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y
        
        # СИСТЕМА ДВИЖЕНИЯ И НАПРАВЛЕНИЯ
        # Случайный выбор начального направления взгляда
        self.touch = secrets.choice([True, False])
        
        # Установка начальной скорости в зависимости от направления
        if self.touch:
            self.xvel = 2    # Движение вправо
        else:
            self.xvel = -2   # Движение влево
            
        # Случайная начальная скорость по вертикали
        self.yvel = secrets.choice([-2, -1, 1, 2])
        
        # ЗАГРУЗКА АНИМАЦИЙ
        self.anim_fly_right = self.create_animation([
            ('sprites/monsters/fly/fly1.png', 0.2),
            ('sprites/monsters/fly/fly2.png', 0.2),
        ])
        
        self.anim_fly_left = self.flipped_animation([
            ('sprites/monsters/fly/fly1.png', 0.2),
            ('sprites/monsters/fly/fly2.png', 0.2),
        ])
        
        self.anim_hurt_right = self.create_animation([
            ('sprites/monsters/hurt/hurt.png', 0.1)
        ])
        
        self.anim_hurt_left = self.flipped_animation([
            ('sprites/monsters/hurt/hurt.png', 0.1)
        ])
        
        self.anim_die_right = self.create_animation([
            ('sprites/monsters/dead/dead.png', 0.3),
            ('sprites/monsters/dead/dead2.png', 0.3)
        ])
        
        self.anim_die_left = self.flipped_animation([
            ('sprites/monsters/dead/dead.png', 0.3),
            ('sprites/monsters/dead/dead2.png', 0.3)
        ])
        
        # СИСТЕМА ЗДОРОВЬЯ И СОСТОЯНИЙ
        self.max_health = 50
        self.health = self.max_health
        self.is_dead = False
        
        # ТАЙМЕРЫ
        self.hurt_timer = 0
        self.death_timer = 0
        self.death_animation_time = 0.6
        
        # ССЫЛКА НА ИГРОКА
        self.player_reference = None
        
    def create_animation(self, frames):
        actual_frames = []
        for frame in frames:
            image_path, delay = frame
            image = pygame.image.load(image_path).convert_alpha()
            actual_frames.append((image, delay))
        
        anim = pyganim.PygAnimation(actual_frames)
        anim.play()
        return anim
    
    def flipped_animation(self, frames):
        actual_frames = []
        for frame in frames:
            image_path, delay = frame
            image = pygame.image.load(image_path).convert_alpha()
            flipped_image = pygame.transform.flip(image, True, False)
            actual_frames.append((flipped_image, delay))
        
        anim = pyganim.PygAnimation(actual_frames)
        anim.play()
        return anim
    
    def take_damage(self, damage):
        if self.is_dead:
            return
            
        self.health -= damage
        self.hurt_timer = 10
        
        # Частицы при получении урона
        if self.particle_system:
            self.particle_system.add_particles(
                self.rect.centerx, self.rect.centery,
                'monster_hit', 8
            )
        
        if self.sound: 
            self.sound.play_sound('monster_hurt') 
        
        if self.health <= 0:
            self.health = 0
            if self.player_reference:
                self.player_reference.add_score(150)
            self.die()
    
    def die(self):
        self.is_dead = True
        self.xvel = 0
        self.yvel = 0
        
        # Частицы при смерти
        if self.particle_system:
            self.particle_system.add_particles(
                self.rect.centerx, self.rect.centery,
                'monster_hit', 15
            )
        
        if self.sound:  
            self.sound.play_sound('monster_death') 
    
    def update(self, platforms, player=None):
        if player:
            self.player_reference = player
            
        self.image.fill((0, 0, 0, 0))
        
        if self.is_dead:
            self.handle_death()
            return
        
        self.handle_animation()
        self.handle_movement(platforms)

    def handle_death(self):
        """Обработка анимации и состояния смерти"""
        self.draw_death_animation()
        self.death_timer += 1
        
        if self.death_timer >= self.death_animation_time * 60:
            self.kill()

    def draw_death_animation(self):
        """Рисует анимацию смерти"""
        if self.touch:
            self.anim_die_right.blit(self.image, (0, 0))
        else:
            self.anim_die_left.blit(self.image, (0, 0))

    def handle_animation(self):
        """Обрабатывает отображение анимаций"""
        if self.hurt_timer > 0:
            self.handle_hurt_animation()
        else:
            self.handle_fly_animation()

    def handle_hurt_animation(self):
        """Обрабатывает анимацию получения урона"""
        self.hurt_timer -= 1
        self.draw_hurt_animation()

    def draw_hurt_animation(self):
        """Рисует анимацию получения урона"""
        if self.touch:
            self.anim_hurt_right.blit(self.image, (0, 0))
        else:
            self.anim_hurt_left.blit(self.image, (0, 0))

    def handle_fly_animation(self):
        """Обрабатывает основную анимацию полета"""
        if self.touch:
            self.anim_fly_right.blit(self.image, (0, 0))
        else:
            self.anim_fly_left.blit(self.image, (0, 0))

    def handle_movement(self, platforms):
        """Обрабатывает движение монстра"""
        if self.is_dead:
            return
            
        old_x = self.rect.x
        old_y = self.rect.y
        
        self.move_horizontally(platforms, old_x)
        self.move_vertically(platforms, old_y)
        self.random_y_movement()

    def move_horizontally(self, platforms, old_x):
        """Обрабатывает движение по оси X"""
        self.rect.x += self.xvel
        
        if self.check_collision(platforms):
            self.rect.x = old_x
            self.xvel = -self.xvel
            self.touch = self.xvel > 0

    def move_vertically(self, platforms, old_y):
        """Обрабатывает движение по оси Y"""
        self.rect.y += self.yvel
        
        if self.check_collision(platforms):
            self.rect.y = old_y
            self.yvel = -self.yvel

    def check_collision(self, platforms):
        """Проверяет столкновение с платформами"""
        for p in platforms:
            if pygame.sprite.collide_rect(self, p):
                return True
        return False

    def random_y_movement(self):
        """Случайное изменение направления по Y"""
        if secrets.randbelow(100) < 1:  # 1% вероятность
            self.yvel = secrets.choice([-2, -1, 1, 2])