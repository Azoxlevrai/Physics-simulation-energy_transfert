import pygame
from settings import DATA_BUTTON_RECT, WIDTH, HEIGHT, PI

# Initialize fonts
pygame.font.init()
FONT = pygame.font.SysFont(None, 24)
TITLE_FONT = pygame.font.SysFont(None, 36)

def draw_data_button(screen, is_paused):
    """Draws the toggle button for the statistics overlay."""
    color = (200, 50, 50) if is_paused else (50, 200, 50)
    pygame.draw.rect(screen, color, DATA_BUTTON_RECT)
    
    text_str = "RESUME" if is_paused else "DATA"
    text = FONT.render(text_str, True, (255, 255, 255))
    
    text_rect = text.get_rect(center=(DATA_BUTTON_RECT[0] + DATA_BUTTON_RECT[2]//2, DATA_BUTTON_RECT[1] + DATA_BUTTON_RECT[3]//2))
    screen.blit(text, text_rect)

def draw_overlay(screen, pixels, frames_passed):
    """Draws the paused statistics overlay with data and graphs."""
    # Semi-transparent background
    overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    overlay.fill((30, 30, 30, 230))
    screen.blit(overlay, (0, 0))
    
    total_pixels = len(pixels)
    total_energy = sum(p.energy for p in pixels)
    total_mass = sum(p.mass for p in pixels)
    
    # 1. Basic Information
    stats_texts = [
        f"Frames Passed: {frames_passed}",
        f"Total Pixels Count: {total_pixels}",
        f"Total System Energy: {total_energy:.2f}",
        f"Total System Mass: {total_mass:.2f}"
    ]
    
    for i, text_str in enumerate(stats_texts):
        text = TITLE_FONT.render(text_str, True, (220, 220, 220))
        screen.blit(text, (50, 50 + i * 40))
        
    if total_pixels == 0:
        return
        
    # Gather data for graphs
    masses = [p.mass for p in pixels]
    speeds = [p.speed for p in pixels]
    
    # Stability: How likely they are to break (abs(PI - ratio))
    stabilities = [abs(PI - (p.mass / max(0.1, p.speed))) * 0.001 for p in pixels]
    
    # 2. Draw Histograms (Repartition)
    draw_histogram(screen, masses, 50, 280, 400, 200, "Mass Repartition", (100, 150, 250))
    draw_histogram(screen, speeds, 500, 280, 400, 200, "Speed Repartition", (250, 150, 100))
    draw_histogram(screen, stabilities, 950, 280, 400, 200, "Likelihood to Break (Stability distribution)", (150, 250, 100))
    
    # 3. Draw Stability Curve (Scatter Plot: Mass vs Speed)
    draw_scatter_stability(screen, pixels, 50, 580, 600, 350, "Stability Curve (Mass vs Speed)")

def draw_histogram(screen, data, x, y, w, h, title, color):
    """Draws a simple bar chart / histogram."""
    pygame.draw.rect(screen, (50, 50, 50), (x, y, w, h))
    title_text = FONT.render(title, True, (255, 255, 255))
    screen.blit(title_text, (x, y - 25))
    
    if not data: return
    
    min_val, max_val = min(data), max(data)
    bins = 20
    bin_width = w / bins
    counts = [0] * bins
    
    for val in data:
        if max_val == min_val:
            idx = 0
        else:
            idx = int((val - min_val) / (max_val - min_val) * (bins - 1))
        counts[idx] += 1
        
    max_count = max(counts) if max(counts) > 0 else 1
    
    for i, count in enumerate(counts):
        bar_h = (count / max_count) * h
        pygame.draw.rect(screen, color, (x + i * bin_width, y + h - bar_h, bin_width - 1, bar_h))

def draw_scatter_stability(screen, pixels, x, y, w, h, title):
    """Draws a scatter plot of Mass vs Speed. Color indicates stability."""
    pygame.draw.rect(screen, (50, 50, 50), (x, y, w, h))
    title_text = TITLE_FONT.render(title, True, (255, 255, 255))
    screen.blit(title_text, (x, y - 30))
    
    if not pixels: return
    
    max_mass = max(p.mass for p in pixels)
    max_speed = max(p.speed for p in pixels)
    
    for p in pixels:
        # Normalize coordinates to fit in the box
        px = x + (p.mass / max_mass * w) if max_mass > 0 else x
        py = y + h - (p.speed / max_speed * h) if max_speed > 0 else y + h
        
        # Color based on stability (Green = Very stable near PI, Red = Highly unstable)
        instability = abs(PI - (p.mass / max(0.1, p.speed)))
        
        # Cap instability value for color calculation
        red = min(255, int(instability * 40))
        green = max(0, 255 - red)
        
        pygame.draw.circle(screen, (red, green, 50), (int(px), int(py)), 3)
        
    # Axis Labels
    screen.blit(FONT.render(f"Mass (Max: {max_mass:.1f})", True, (200, 200, 200)), (x + w / 2 - 50, y + h + 10))
    
    # Rotate Y-axis label
    speed_text = FONT.render(f"Speed (Max: {max_speed:.1f})", True, (200, 200, 200))
    speed_text = pygame.transform.rotate(speed_text, 90)
    screen.blit(speed_text, (x - 30, y + h / 2 - 50))