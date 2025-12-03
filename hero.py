import pygame
import pyganim

# Константы для персонажа
MOVE_SPEED = 5          # Скорость движения по горизонтали
SPRINT_SPEED = 15        # Скорость при ускорении
WIDTH = 64              # Ширина спрайта персонажа
HEIGHT = 64             # Высота спрайта персонажа
COLOR = "#D0D70C"       # Цвет фона для прозрачности
JUMP_POWER = 10         # Сила прыжка
SPRINT_JUMP_POWER = 13  # Сила прыжка при ускорении
GRAVITY = 0.3           # Сила гравитации (ускорение падения)

# Константы для коллизии (отдельный прямоугольник для физики)
COLLISION_WIDTH = 32    # Узкая ширина для коллизии (только тело)
COLLISION_HEIGHT = 58   # Высота коллизии (можно немного уменьшить сверху)
COLLISION_OFFSET_X = 16 # Смещение по X для центрирования

# Списки анимаций с путями к файлам и временем задержки между кадрами
ANIMATION_RUN = [('sprites/hero/Run/run_1.png', 0.1),
                 ('sprites/hero/Run/run_2.png', 0.1),
                 ('sprites/hero/Run/run_3.png', 0.1),
                 ('sprites/hero/Run/run_4.png', 0.1),
                 ('sprites/hero/Run/run_5.png', 0.1),
                 ('sprites/hero/Run/run_6.png', 0.1)]

ANIMATION_IDLE = [('sprites/hero/Idle/idle_1.png', 0.3),
                  ('sprites/hero/Idle/idle_2.png', 0.3),
                  ('sprites/hero/Idle/idle_3.png', 0.3)]

ANIMATION_JUMP = [('sprites/hero/Jump/Jump.png', 0.3)]

ANIMATION_DEATH = [('sprites/hero/Death/deat_1.png', 0.5),
                   ('sprites/hero/Death/deat_2.png', 0.5),
                   ('sprites/hero/Death/deat_3.png', 0.5)]

ANIMATION_ATTACK = [('sprites/hero/Attack/attack_1.png', 0.1),
                    ('sprites/hero/Attack/attack_2.png', 0.1),
                    ('sprites/hero/Attack/attack_3.png', 0.1)]

ANIMATION_HURT = [('sprites/hero/Hurt/Hurt.png', 0.2)]

ANIMATION_CLIMB = [('sprites/hero/climb/climb_1.png', 0.1),
                   ('sprites/hero/climb/climb_2.png', 0.1),
                   ('sprites/hero/climb/climb_3.png', 0.1),
                   ('sprites/hero/climb/climb_4.png', 0.1),
                   ('sprites/hero/climb/climb_5.png', 0.1)]

class Hero(pygame.sprite.Sprite):
    def __init__(self, x, y, sound=None, particle_system=None):
        # Инициализация родительского класса Sprite
        pygame.sprite.Sprite.__init__(self)
        
        # Менеджер звуков
        self.sound = sound
        
        # Система частиц
        self.particle_system = particle_system
        self.walk_particle_timer = 0
        self.has_key = False 
        # Переменные движения и физики
        self.xvel = 0           # Скорость по оси X
        self.yvel = 0           # Скорость по оси Y
        self.onGround = False   # Флаг нахождения на земле
        self.startX = x         # Начальная позиция X (для респавна)
        self.startY = y         # Начальная позиция Y (для респавна)
        self.facing_right = True  # Направление взгляда (True - вправо, False - влево)
        
        # НОВЫЕ ПЕРЕМЕННЫЕ ДЛЯ УСКОРЕНИЯ
        self.is_sprinting = False  # Флаг ускорения
        self.sprint_particles_timer = 0  # Таймер для частиц при ускорении
        
        # НОВЫЕ ПЕРЕМЕННЫЕ ДЛЯ ЦЕПЛЯНИЯ И ПОДЪЕМА
        self.is_climbing = False      # Флаг цепляния за платформу
        self.is_climbing_up = False   # Флаг активного подъема
        self.climb_timer = 0          # Таймер цепляния
        self.max_climb_time = 180     # Максимальное время цепляния (3 секунды при 60 FPS)
        self.climb_platform = None    # Платформа, за которую цепляется герой
        self.can_climb = True         # Может ли герой цепляться
        self.climb_cooldown = 0       # Перезарядка между цепляниями
        self.climb_offset_x = 0       # Смещение по X относительно платформы
        self.climb_speed = 3          # Скорость подъема
        
        # Система здоровья персонажа
        self.max_health = 100       # Максимальное здоровье
        self.health = self.max_health  # Текущее здоровье
        self.is_dead = False        # Флаг смерти
        self.invincible = False     # Флаг неуязвимости (после получения урона)
        self.invincible_timer = 0   # Таймер неуязвимости
        self.hurt_timer = 0         # Таймер анимации получения урона
        
        # Система очков
        self.score = 0              # Текущее количество очков
        
        # Система атаки
        self.attack_range = 80      # Дистанция атаки
        self.attack_damage = 25     # Урон за атаку
        self.attack_cooldown = 0    # Таймер перезарядки атаки
        self.attack_duration = 0    # Длительность анимации атаки
        self.can_attack_anytime = True  # Возможность атаковать в любое время
        
        # Создание поверхности для спрайта (визуальный размер)
        self.image = pygame.Surface((WIDTH, HEIGHT))
        self.image.fill(pygame.Color(COLOR))
        
        # ОСНОВНОЙ rect для физики и коллизий (уже и смещен)
        self.rect = pygame.Rect(
            x + COLLISION_OFFSET_X, 
            y, 
            COLLISION_WIDTH, 
            COLLISION_HEIGHT
        )
        
        # Дополнительный rect для отрисовки (полный размер спрайта)
        self.draw_rect = pygame.Rect(x, y, WIDTH, HEIGHT)
        
        self.image.set_colorkey(pygame.Color(COLOR))  # Установка прозрачного цвета
        
        # Инициализация анимаций для разных состояний и направлений
        self.animRight = pyganim.PygAnimation(ANIMATION_RUN)
        self.animRight.play()
        
        self.animIdleRight = pyganim.PygAnimation(ANIMATION_IDLE)
        self.animIdleRight.play()
        
        self.animJumpRight = pyganim.PygAnimation(ANIMATION_JUMP)
        self.animJumpRight.play()
        
        self.animDeath = pyganim.PygAnimation(ANIMATION_DEATH)
        self.animDeath.play()
        
        self.animAttackRight = pyganim.PygAnimation(ANIMATION_ATTACK)
        self.animAttackRight.play()
        
        self.animHurtRight = pyganim.PygAnimation(ANIMATION_HURT)
        self.animHurtRight.play()
        
        # ДОБАВЛЯЕМ АНИМАЦИИ ПОДЪЕМА
        self.animClimbRight = pyganim.PygAnimation(ANIMATION_CLIMB)
        self.animClimbRight.play()
        
        self.animClimbLeft = self.flipped_anim(ANIMATION_CLIMB)
        self.animClimbLeft.play()
        
        # Создание зеркальных анимаций для движения влево
        self.animLeft = self.flipped_anim(ANIMATION_RUN)
        self.animIdleLeft = self.flipped_anim(ANIMATION_IDLE)
        self.animJumpLeft = self.flipped_anim(ANIMATION_JUMP)
        self.animAttackLeft = self.flipped_anim(ANIMATION_ATTACK)
        self.animHurtLeft = self.flipped_anim(ANIMATION_HURT)
        
        # Переменные для управления звуком бега
        self.is_running = False
        self.run_sound_playing = False
        
    def flipped_anim(self, animation):
        """
        Создает перевернутую по горизонтали анимацию
        для отображения персонажа, смотрящего влево
        """
        flipped_frames = []
        for frame in animation:
            image_path, delay = frame
            # Загрузка и переворот изображения
            original_image = pygame.image.load(image_path)
            flipped_image = pygame.transform.flip(original_image, True, False)
            flipped_frames.append((flipped_image, delay))
        
        # Создание и запуск анимации
        flipped_anim = pyganim.PygAnimation(flipped_frames)
        flipped_anim.play()
        return flipped_anim
        
    def start_climbing(self, platform, from_side=False):
        """Начинает цепляние за платформу"""
        if not self.is_climbing and not self.onGround and self.can_climb and self.climb_cooldown <= 0:
            self.is_climbing = True
            self.is_climbing_up = False  # Начинаем с обычного цепляния, не подъема
            self.climb_timer = self.max_climb_time
            self.climb_platform = platform
            self.xvel = 0
            self.yvel = 0
            
            # Позиционируем героя относительно платформы
            if from_side:
                # Цепляемся сбоку - выравниваем по краю платформы
                if self.rect.centerx < platform.rect.centerx:
                    # Цепляемся за левый край
                    self.rect.right = platform.rect.left
                    self.facing_right = True  # Смотрим вправо при цеплянии за левый край
                else:
                    # Цепляемся за правый край
                    self.rect.left = platform.rect.right
                    self.facing_right = False  # Смотрим влево при цеплянии за правый край
            else:
                # Цепляемся снизу - позиционируем под платформой
                self.rect.top = platform.rect.bottom - 10  # Небольшой отступ
            
            # Сохраняем смещение относительно платформы
            self.climb_offset_x = self.rect.centerx - platform.rect.centerx
            return True
        return False
    
    def start_climbing_up(self):
        """Начинает подъем на платформу"""
        if self.is_climbing and not self.is_climbing_up:
            self.is_climbing_up = True
            # Можно добавить звук подъема
            if self.sound:
                self.sound.play_sound('hero_climb')
            return True
        return False
    
    def stop_climbing(self):
        """Прекращает цепляние"""
        if self.is_climbing:
            # Сохраняем состояние перед изменением
            was_climbing_up = self.is_climbing_up
            current_platform = self.climb_platform
            
            self.is_climbing = False
            self.is_climbing_up = False
            self.climb_platform = None
            self.climb_timer = 0
            self.climb_cooldown = 30  # Небольшая перезарядка
            
            # Если мы закончили подъем, позиционируем над платформой
            if was_climbing_up and current_platform:
                self.rect.bottom = current_platform.rect.top
                self.onGround = True
            else:
                # Небольшый толчок вниз при отпускании без подъема
                self.yvel = 2
    
    def check_climb_opportunity(self, platforms):
        """Проверяет возможность цепляния за ближайшие платформы"""
        if self.is_climbing or self.onGround or self.climb_cooldown > 0:
            return None, False
            
        for platform in platforms:
            # ПРОВЕРКА ЦЕПЛЯНИЯ СНИЗУ
            if (self.rect.top < platform.rect.bottom and 
                self.rect.bottom > platform.rect.top and
                abs(self.rect.centerx - platform.rect.centerx) < 40 and
                platform.rect.top - self.rect.top < 100):  # Максимальная дистанция для цепляния снизу
                return platform, False
            
            # ПРОВЕРКА ЦЕПЛЯНИЯ СБОКУ
            if (self.rect.right > platform.rect.left - 20 and 
                self.rect.left < platform.rect.right + 20 and
                self.rect.bottom > platform.rect.top and
                self.rect.top < platform.rect.bottom and
                abs(self.rect.centery - platform.rect.centery) < 30):  # Максимальная разница по высоте
                return platform, True
        
        return None, False
        
    def add_score(self, points):
        """
        Добавляет очки к текущему счету игрока
        points: количество очков для добавления
        """
        self.score += points
        
    def attack(self, enemies=None):
        """
        Выполняет атаку. Теперь можно атаковать даже без врагов поблизости
        """
        if not self.can_attack():
            return False
        
        self.start_attack_animation()
        self.spawn_attack_particles()
        
        if enemies:
            self.attack_enemies(enemies)
        
        return True

    def can_attack(self):
        """Проверка возможности атаки"""
        return not (self.attack_cooldown > 0 or self.is_dead or self.is_climbing)

    def start_attack_animation(self):
        """Запускает анимацию и перезарядку атаки"""
        self.attack_cooldown = 20  # ~0.33 секунды при 60 FPS
        self.attack_duration = 15  # ~0.25 секунды анимации
        
        # Воспроизведение звука атаки
        if self.sound:
            self.sound.play_sound('hero_attack')

    def spawn_attack_particles(self):
        """Создает частицы атаки"""
        if not self.particle_system:
            return
            
        if self.facing_right:
            attack_x = self.draw_rect.right + 10
        else:
            attack_x = self.draw_rect.left - 10
        attack_y = self.draw_rect.centery
        
        self.particle_system.add_particles(attack_x, attack_y, 'attack', 15)

    def attack_enemies(self, enemies):
        """Атакует врагов в радиусе действия"""
        for enemy in enemies:
            if self.is_enemy_in_range(enemy):
                enemy.take_damage(self.attack_damage)
                self.spawn_hit_particles(enemy)

    def is_enemy_in_range(self, enemy):
        """Проверяет, находится ли враг в радиусе атаки"""
        dx = self.rect.centerx - enemy.rect.centerx
        dy = self.rect.centery - enemy.rect.centery
        distance = (dx * dx + dy * dy) ** 0.5
        return distance <= self.attack_range

    def spawn_hit_particles(self, enemy):
        """Создает частицы при попадании по врагу"""
        if self.particle_system:
            self.particle_system.add_particles(
                enemy.rect.centerx, enemy.rect.centery, 
                'monster_hit', 10
            )
        
    def take_damage(self, damage):
        """
        Обрабатывает получение урона персонажем
        """
        # Проверка условий получения урона
        if self.invincible or self.is_dead or self.is_climbing:
            return
            
        # Уменьшение здоровья
        self.health -= damage
        
        # Активация анимации получения урона
        self.hurt_timer = 20  # ~0.33 секунды при 60 FPS
        
        # Воспроизведение звука получения урона
        if self.sound:
            self.sound.play_sound('hero_hurt')
        
        # Проверка смерти (здоровье <= 0)
        if self.health <= 0:
            self.die()
        else:
            # Активация неуязвимости после получения урона
            self.invincible = True
            self.invincible_timer = 60  # 1 секунда при 60 FPS
            
    def die(self):
        # Смерть персонажа
        self.is_dead = True
        self.xvel = 0   # Остановка движения
        self.yvel = 0
        # Воспроизведение звука смерти
        if self.sound:
            self.sound.play_sound('hero_death')  
            
    def heal(self, amount):
        """
        Восстанавливает здоровье персонажа
        amount: количество восстанавливаемого здоровья
        """
        self.health += amount
        # Ограничение здоровья максимальным значением
        if self.health > self.max_health:
            self.health = self.max_health
        
    def update(self, left, right, up, climb_up, sprint, platforms, enemies):
        """
        Основной метод обновления состояния персонажа
        Вызывается каждый кадр игры
        """
        if self.is_dead:
            self.handle_death()
            return
        
        self.update_sprint_state(left, right, sprint)
        self.update_timers()
        self.handle_climbing(up, climb_up, platforms)
        self.handle_enemy_collisions(enemies)
        self.update_facing_direction(left, right)
        self.handle_jump(up)
        self.handle_particles(left, right)
        self.handle_animation_selection(left, right, up)
        self.handle_physics(left, right, platforms)

    def handle_death(self):
        """Обработка состояния смерти"""
        self.image.fill(pygame.Color(COLOR))
        self.animDeath.blit(self.image, (0, 0))

    def update_sprint_state(self, left, right, sprint):
        """Обновляет состояние ускорения"""
        self.is_sprinting = sprint and (left or right) and self.onGround

    def update_timers(self):
        """Обновляет все таймеры"""
        if self.climb_cooldown > 0:
            self.climb_cooldown -= 1
        
        if self.invincible:
            self.invincible_timer -= 1
            if self.invincible_timer <= 0:
                self.invincible = False
        
        if self.hurt_timer > 0:
            self.hurt_timer -= 1
        
        if self.attack_cooldown > 0:
            self.attack_cooldown -= 1
        
        if self.attack_duration > 0:
            self.attack_duration -= 1

    def handle_climbing(self, up, climb_up, platforms):
        """Обрабатывает логику цепляния и подъема"""
        self.update_climb_cooldown()
        
        if self.is_climbing:
            self.handle_active_climbing(up, climb_up)
        elif self.can_start_climbing(up):
            self.try_start_climbing(up, platforms)
        
        self.handle_jump_sound(up)

    def update_climb_cooldown(self):
        """Обновляет перезарядку цепляния"""
        if self.climb_cooldown > 0:
            self.climb_cooldown -= 1

    def handle_active_climbing(self, up, climb_up):
        """Обрабатывает активное цепляние"""
        self.climb_timer -= 1
        self.xvel = 0
        
        if self.is_climbing_up:
            self.handle_climbing_up()
        
        if self.should_stop_climbing(up):
            self.stop_climbing()

    def handle_climbing_up(self):
        """Обрабатывает подъем на платформу"""
        self.rect.y -= self.climb_speed
        
        if self.climb_platform and self.rect.bottom <= self.climb_platform.rect.top:
            self.stop_climbing()

    def should_stop_climbing(self, up):
        """Определяет, должно ли прекратиться цепляние"""
        return (
            self.climb_timer <= 0 or 
            not up or
            (self.onGround and not self.is_climbing_up) or
            self.climb_platform is None
        )

    def can_start_climbing(self, up):
        """Проверяет возможность начать цепляние"""
        return (not self.is_climbing and 
                not self.onGround and 
                up and 
                self.climb_cooldown <= 0)

    def try_start_climbing(self, up, platforms):
        """Пытается начать цепляние"""
        climb_platform, from_side = self.check_climb_opportunity(platforms)
        if climb_platform:
            self.start_climbing(climb_platform, from_side)

    def handle_jump_sound(self, up):
        """Воспроизводит звук прыжка"""
        if up and self.onGround and self.sound and not self.is_climbing:
            self.sound.play_sound('hero_jump')

    def handle_enemy_collisions(self, enemies):
        """Обрабатывает столкновения с врагами"""
        if self.invincible or self.is_dead or self.is_climbing:
            return
        
        for enemy in enemies:
            if not enemy.is_dead and pygame.sprite.collide_rect(self, enemy):
                self.take_damage(10)
                break

    def update_facing_direction(self, left, right):
        """Обновляет направление взгляда персонажа"""
        if not self.is_climbing:
            if left:
                self.facing_right = False
            elif right:
                self.facing_right = True

    def handle_jump(self, up):
        """Обрабатывает прыжок"""
        if not self.can_jump(up):
            return
        
        jump_power = SPRINT_JUMP_POWER if self.is_sprinting else JUMP_POWER
        self.yvel = -jump_power
        
        if self.particle_system:
            self.particle_system.add_particles(self.rect.centerx, self.rect.bottom, 'jump', 8)

    def can_jump(self, up):
        """Проверяет возможность прыжка"""
        return up and self.onGround and not self.is_climbing

    def handle_particles(self, left, right):
        """Обрабатывает частицы для разных действий"""
        self.handle_walk_particles(left, right)
        self.handle_sprint_particles()

    def handle_walk_particles(self, left, right):
        """Обрабатывает частицы при ходьбе"""
        if not (left or right) or not self.onGround or self.is_climbing:
            return
        
        self.walk_particle_timer += 1
        if self.walk_particle_timer < 5:
            return
        
        if not self.particle_system:
            self.walk_particle_timer = 0
            return
        
        foot_y = self.rect.bottom - 5
        foot_x = self.rect.left + 10 if self.facing_right else self.rect.right - 10
        self.particle_system.add_particles(foot_x, foot_y, 'walk', 3)
        self.walk_particle_timer = 0

    def handle_sprint_particles(self):
        """Обрабатывает частицы при ускорении"""
        if not self.is_sprinting or not self.onGround:
            return
        
        self.sprint_particles_timer += 1
        if self.sprint_particles_timer < 3:
            return
        
        if not self.particle_system:
            self.sprint_particles_timer = 0
            return
        
        foot_y = self.rect.bottom - 5
        foot_x = self.rect.left + 5 if self.facing_right else self.rect.right - 5
        self.particle_system.add_particles(foot_x, foot_y, 'walk', 2, color=(255, 200, 50))
        self.sprint_particles_timer = 0

    def handle_animation_selection(self, left, right, up):
        """Выбирает и отрисовывает текущую анимацию"""
        self.image.fill(pygame.Color(COLOR))
        
        if self.is_climbing_up or self.is_climbing:
            self.draw_climbing_animation()
        elif self.hurt_timer > 0:
            self.draw_hurt_animation()
        elif self.attack_duration > 0:
            self.draw_attack_animation()
        elif left and not self.is_climbing:
            self.draw_left_movement_animation(up)
        elif right and not self.is_climbing:
            self.draw_right_movement_animation(up)
        else:
            self.draw_idle_or_jump_animation(up)

    def draw_climbing_animation(self):
        """Рисует анимацию подъема/цепляния"""
        if self.facing_right:
            self.animClimbRight.blit(self.image, (0, 0))
        else:
            self.animClimbLeft.blit(self.image, (0, 0))

    def draw_hurt_animation(self):
        """Рисует анимацию получения урона"""
        if self.facing_right:
            self.animHurtRight.blit(self.image, (0, 0))
        else:
            self.animHurtLeft.blit(self.image, (0, 0))

    def draw_attack_animation(self):
        """Рисует анимацию атаки"""
        if self.facing_right:
            self.animAttackRight.blit(self.image, (0, 0))
        else:
            self.animAttackLeft.blit(self.image, (0, 0))

    def draw_left_movement_animation(self, up):
        """Рисует анимацию движения влево"""
        move_speed = SPRINT_SPEED if self.is_sprinting else MOVE_SPEED
        self.xvel = -move_speed
        
        if up:
            self.animJumpLeft.blit(self.image, (0, 0))
        else:
            self.animLeft.blit(self.image, (0, 0))

    def draw_right_movement_animation(self, up):
        """Рисует анимацию движения вправо"""
        move_speed = SPRINT_SPEED if self.is_sprinting else MOVE_SPEED
        self.xvel = move_speed
        
        if up:
            self.animJumpRight.blit(self.image, (0, 0))
        else:
            self.animRight.blit(self.image, (0, 0))

    def draw_idle_or_jump_animation(self, up):
        """Рисует анимацию покоя или прыжка на месте"""
        if not self.is_climbing:
            self.xvel = 0
        
        if not up and not self.is_climbing:
            self.draw_idle_animation()
        elif up and not self.is_climbing:
            self.draw_jump_in_place_animation()

    def draw_idle_animation(self):
        """Рисует анимацию покоя"""
        if self.facing_right:
            self.animIdleRight.blit(self.image, (0, 0))
        else:
            self.animIdleLeft.blit(self.image, (0, 0))

    def draw_jump_in_place_animation(self):
        """Рисует анимацию прыжка на месте"""
        if self.facing_right:
            self.animJumpRight.blit(self.image, (0, 0))
        else:
            self.animJumpLeft.blit(self.image, (0, 0))

    def handle_physics(self, left, right, platforms):
        """Обрабатывает физику движения"""
        if self.is_climbing:
            return
        
        self.apply_gravity()
        self.move_horizontally(left, right, platforms)
        self.move_vertically(platforms)

    def apply_gravity(self):
        """Применяет гравитацию"""
        if not self.onGround:
            self.yvel += GRAVITY
        self.onGround = False

    def move_horizontally(self, left, right, platforms):
        """Двигает персонажа по горизонтали"""
        if not self.is_climbing:
            if left:
                self.xvel = -self.get_move_speed()
            elif right:
                self.xvel = self.get_move_speed()
        
        if self.xvel != 0:
            self.rect.x += self.xvel
            self.collide(self.xvel, 0, platforms)

    def get_move_speed(self):
        """Возвращает скорость движения в зависимости от состояния"""
        return SPRINT_SPEED if self.is_sprinting else MOVE_SPEED

    def move_vertically(self, platforms):
        """Двигает персонажа по вертикали"""
        self.rect.y += self.yvel
        self.collide(0, self.yvel, platforms)
        
        # Синхронизация draw_rect с rect (для отрисовки)
        self.draw_rect.x = self.rect.x - COLLISION_OFFSET_X
        self.draw_rect.y = self.rect.y
        
    def collide(self, xvel, yvel, platforms):
        """
        Обрабатывает столкновения с платформами
        xvel: скорость движения по X
        yvel: скорость движения по Y
        platforms: список платформ для проверки
        """
        for p in platforms:
            if pygame.sprite.collide_rect(self, p):
                # Столкновение при движении вправо
                if xvel > 0:
                    self.rect.right = p.rect.left  # Остановка у левого края платформы
                    
                # Столкновение при движении влево
                if xvel < 0:
                    self.rect.left = p.rect.right  # Остановка у правого края платформы
                    
                # Столкновение при движении вниз (падение на платформу)
                if yvel > 0:
                    self.rect.bottom = p.rect.top  # Остановка на верхней границе платформы
                    self.onGround = True           # Установка флага "на земле"
                    self.yvel = 0                  # Обнуление вертикальной скорости
                    
                # Столкновение при движении вверх (удар головой)
                if yvel < 0:
                    self.rect.top = p.rect.bottom  # Остановка у нижней границы платформы
                    self.yvel = 0                  # Обнуление вертикальной скорости
    
    def get_draw_position(self):
        """
        Возвращает позицию для отрисовки с учетом смещения коллизии
        """
        return (self.rect.x - COLLISION_OFFSET_X, self.rect.y)