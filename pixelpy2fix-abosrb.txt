import pygame
import random
import math
from settings import WIDTH, HEIGHT, PIXEL_SIZE, PI

# ------------------- PIXEL CLASS -------------------

class Pixel:
    def __init__(self, x, y, mass, speed):
        self.x = x
        self.y = y
        self.mass = mass
        self.speed = float(speed) # Kept as float for precise energy calculation
        
        # Realistic Energy System (Kinetic Energy): E = 1/2 * Mass * Speed^2
        self.energy = 0.5 * self.mass * (self.speed ** 2)
        
        # Lists and flags to manage fusion and breakout
        self.to_delete = False
        self.new_pixels = []
        
        self.update_color()

        # Velocity based on mass
        self.vx = random.uniform(-1, 1)
        self.vy = random.uniform(-1, 1)

    def update_color(self):
        # We ensure color values stay within the valid 0-255 range using max and min
        # Note: Since Energy scales quadratically now, pixels might get brighter much faster.
        color_intensity = int(max(0, min(255, self.energy * 2.55)))
        self.color = (color_intensity, color_intensity, color_intensity)

    def update(self):
        # ENERGY SYSTEM: 
        # Since Energy is conserved (E = 0.5 * m * v^2), if mass changes, speed automatically adapts.
        # Rearranging the formula for speed gives: v = sqrt(2E / m)
        if self.mass > 0.1:
            self.speed = math.sqrt((2 * self.energy) / self.mass)
            
        self.update_color()
        
        # Movement
        movement_steps = max(1, int(self.speed))
        for i in range(movement_steps):
            # Heavier pixels move slower
            self.x += self.vx / self.mass
            self.y += self.vy / self.mass

        # Bounce off walls (with constraints to avoid getting stuck)
        if self.x <= 0 or self.x >= WIDTH - 1:
            self.vx *= -1
            self.x = max(0, min(self.x, WIDTH - 1))

        if self.y <= 0 or self.y >= HEIGHT - 1:
            self.vy *= -1
            self.y = max(0, min(self.y, HEIGHT - 1))

    def check_collision(self, other):
        if self.to_delete or other.to_delete:
            return
            
        dx = self.x - other.x
        dy = self.y - other.y
        dist = math.hypot(dx, dy)
        
        # Radius relies on the 1 mass = 1 size rule
        r1 = (self.mass * PIXEL_SIZE) / 2
        r2 = (other.mass * PIXEL_SIZE) / 2
        
        if dist < r1 + r2:
            # 2. The faster they collide, the less energy is transferred
            rel_vx = self.vx - other.vx
            rel_vy = self.vy - other.vy
            rel_v = math.hypot(rel_vx, rel_vy)
            
            contact_time = 1.0 / (rel_v + 1.0) # Slower collision = higher contact time
            
            # 3. Fuse if similar and enough contact
            mass_diff = abs(self.mass - other.mass)
            if mass_diff < 2.0 and contact_time > 0.5:
                # Merge logic
                self.mass += other.mass
                self.energy += other.energy # Total energy is conserved
                self.vx = (self.vx + other.vx) / 2
                self.vy = (self.vy + other.vy) / 2
                other.to_delete = True
                
                # Check if the newly fused mass is unstable
                self.check_breakout()
                return
                
            # 1. Big gives mass to small, small gives speed to big
            if self.mass > other.mass:
                big, small = self, other
            else:
                big, small = other, self
                
            transfer_rate = contact_time * 0.05
            mass_transfer = big.mass * transfer_rate
            
            # PERFECT ENERGY CONSERVATION:
            # If mass moves from Big to Small, a proportional amount of energy MUST move too.
            energy_transfer = big.energy * (mass_transfer / big.mass)
            
            # Transfer mass and energy
            big.mass -= mass_transfer
            big.energy -= energy_transfer
            
            small.mass += mass_transfer
            small.energy += energy_transfer
            
            # Simple physical bounce
            self.vx, other.vx = other.vx, self.vx
            self.vy, other.vy = other.vy, self.vy
            
            # Push them apart slightly to prevent them from getting stuck inside each other
            overlap = (r1 + r2) - dist
            if dist > 0:
                self.x += (dx / dist) * (overlap / 2)
                self.y += (dy / dist) * (overlap / 2)

            # Trigger the breakout check upon collision for both pixels
            self.check_breakout()
            other.check_breakout()

    def check_breakout(self):
        # 3. Breakout if not stable (Target is now PI)
        # We calculate stability as the ratio between mass and speed
        ratio = self.mass / max(0.1, self.speed)
        instability = abs(PI - ratio)
        
        # The closer the ratio is to PI, the less likely it is to break
        break_chance = instability * 0.001 
        
        if random.random() < break_chance and self.mass > 2.0:
            self.to_delete = True
            
            # Create two smaller pixels (Energy is divided equally to conserve global energy)
            half_mass = self.mass / 2
            
            # When calling the Pixel constructor, it calculates: Energy = 0.5 * half_mass * self.speed^2
            # 0.5*(m/2)*v^2 + 0.5*(m/2)*v^2 = 0.5*m*v^2. Perfect conservation.
            p1 = Pixel(self.x - half_mass, self.y, half_mass, self.speed)
            p2 = Pixel(self.x + half_mass, self.y, half_mass, self.speed)
            
            # Shoot them out in opposite directions
            p1.vx, p1.vy = self.vx * -1, self.vy 
            p2.vx, p2.vy = self.vx, self.vy * -1
            
            self.new_pixels.extend([p1, p2])

    def draw(self, screen, zoom, camera_x, camera_y):
        # Calculate new position based on world coordinates, camera offset, and zoom scale
        draw_x = int((self.x * zoom) + camera_x)
        draw_y = int((self.y * zoom) + camera_y)
        
        # Calculate size to scale ONLY with mass (1 mass = 1 size) multiplied by base setting
        size = max(1, int(self.mass * PIXEL_SIZE * zoom))
        
        if size == 1:
            screen.set_at((draw_x, draw_y), self.color)
        else:
            pygame.draw.rect(screen, self.color, (draw_x, draw_y, size, size))