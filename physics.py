import pygame
from settings import WIDTH, HEIGHT, FPS
import utility
import statistics

# ------------------- PYGAME SETUP -------------------

pygame.init()

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Pixel Object Simulation")

clock = pygame.time.Clock()

pixels = []
zoom = 1.0  # Initial zoom level
camera_x = 0.0  # Initial camera X position
camera_y = 0.0  # Initial camera Y position

# New tracking variables
is_paused = False
frames_passed = 0

# ------------------- GAME LOOP -------------------

running = True

while running:
    clock.tick(FPS)

    # Handle events (Quit, Zoom, Drag, Button Click) using utility
    running, zoom, camera_x, camera_y, is_paused = utility.handle_events(running, zoom, camera_x, camera_y, is_paused)

    if not is_paused:
        frames_passed += 1
        
        # Spawn random pixel objects using utility
        utility.spawn_pixels(pixels)

        # Physics, Collisions, and Lifecycle updates
        pixels = utility.update_pixels(pixels)

    # Clear screen
    screen.fill((0, 0, 0))

    # Draw all pixels
    for pixel in pixels:
        pixel.draw(screen, zoom, camera_x, camera_y)

    # Draw UI Elements
    statistics.draw_data_button(screen, is_paused)
    
    if is_paused:
        statistics.draw_overlay(screen, pixels, frames_passed)

    # Display update
    pygame.display.flip()

pygame.quit()