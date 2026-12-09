import pygame
from visual import LINE_COLOR

G35_FUNCTION_LABELS = {
    "linear": ("linear", "(y=2x)"),
    "quadratic": ("quadratic", "(y=x^2)"),
    "exponential": ("exponential", "(y=2^x)"),
}

def draw_g35_function_labels(screen, function_selector_buttons):
    # Must be called after manager.draw_ui so the text sits on top of the buttons
    font = pygame.font.Font(None, 30)
    for name, btn in function_selector_buttons.items():
        top_line, bottom_line = G35_FUNCTION_LABELS[name]
        top_surface = font.render(top_line, True, LINE_COLOR)
        bottom_surface = font.render(bottom_line, True, LINE_COLOR)
        screen.blit(top_surface, top_surface.get_rect(midbottom=(btn.rect.centerx, btn.rect.centery - 2)))
        screen.blit(bottom_surface, bottom_surface.get_rect(midtop=(btn.rect.centerx, btn.rect.centery + 2)))
