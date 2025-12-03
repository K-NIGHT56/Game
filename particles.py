import pygame
import secrets

class ParticleSystem:
    """Система управления частицами"""
    
    def __init__(self):
        self.particles = []
    
    def add_particles(self, x, y, particle_type, count=5, color=None):
        """Добавляет частицы в указанной позиции"""
        colors = {
            'walk': [(200, 200, 200), (180, 180, 180), (160, 160, 160)],  # Серые оттенки для пыли
            'jump': [(255, 255, 200), (255, 240, 150), (255, 230, 100)],  # Желтые оттенки для прыжка
            'attack': [(255, 100, 50), (255, 150, 50), (255, 200, 50)],   # Оранжевые/красные для атаки
            'monster_hit': [(255, 50, 50), (200, 0, 0), (150, 0, 0)]      # Красные для попадания по монстру
        }
        
        if color:
            particle_color = color
        else:
            particle_color = secrets.choice(colors.get(particle_type, [(255, 255, 255)]))
        
        for _ in range(count):
            # Используем secrets.randbelow() для диапазонов
            # Для диапазона -10 до 10: randbelow(21) - 10 (21 значений от 0 до 20, минус 10)
            # Для диапазона -5 до 5: randbelow(11) - 5 (11 значений от 0 до 10, минус 5)
            # Для размера 2-6: randbelow(5) + 2 (5 значений от 0 до 4, плюс 2)
            
            particle = {
                'x': x + (secrets.randbelow(21) - 10),  # -10 до 10
                'y': y + (secrets.randbelow(11) - 5),   # -5 до 5
                'size': secrets.randbelow(5) + 2,       # 2 до 6
                'color': particle_color,
                'speed_x': (secrets.randbelow(401) / 100) - 2,  # -2.0 до 2.0
                'speed_y': (secrets.randbelow(301) / 100) - 3,  # -3.0 до 0.0
                'life': secrets.randbelow(21) + 20,     # 20 до 40
                'gravity': 0.1,
                'type': particle_type
            }
            self.particles.append(particle)
    
    def update(self):
        """Обновляет состояние всех частиц"""
        for particle in self.particles[:]:
            particle['x'] += particle['speed_x']
            particle['y'] += particle['speed_y']
            particle['speed_y'] += particle['gravity']
            particle['life'] -= 1
            
            if particle['life'] <= 0:
                self.particles.remove(particle)
    
    def draw(self, surface, camera=None):
        """Отрисовывает все частицы"""
        for particle in self.particles:
            # Применяем трансформацию камеры если она предоставлена
            if camera:
                screen_x = particle['x'] + camera.state.x
                screen_y = particle['y'] + camera.state.y
            else:
                screen_x = particle['x']
                screen_y = particle['y']
            
            # Прозрачность в зависимости от оставшейся жизни
            alpha = min(255, particle['life'] * 6)
            
            # Создаем поверхность с альфа-каналом
            particle_surface = pygame.Surface((particle['size'], particle['size']), pygame.SRCALPHA)
            pygame.draw.circle(particle_surface, (*particle['color'], alpha), 
                             (particle['size']//2, particle['size']//2), 
                             particle['size']//2)
            
            surface.blit(particle_surface, (int(screen_x), int(screen_y)))
    
    def clear(self):
        """Очищает все частицы"""
        self.particles.clear()