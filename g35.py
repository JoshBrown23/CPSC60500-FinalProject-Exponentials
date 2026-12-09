import pygame
from visual import BACKGROUND, LINE_COLOR

G35_FUNCTIONS = {
    "linear": lambda x: 2 * x,
    "quadratic": lambda x: x ** 2,
    "exponential": lambda x: 2 ** x,
}

# Bottom line is a list of (text, is_superscript) segments so exponents render raised
G35_FUNCTION_LABELS = {
    "linear": ("linear", [("(y=2x)", False)]),
    "quadratic": ("quadratic", [("(y=x", False), ("2", True), (")", False)]),
    "exponential": ("exponential", [("(y=2", False), ("x", True), (")", False)]),
}

G35_STACK_LABELS = {
    "previous": ("Previous", "Stack"),
    "next": ("Next", "Stack"),
}

def render_math_text(segments, font, superscript_font, color):
    """Render text segments into one surface, raising superscript segments."""
    rendered = [
        (superscript_font if is_sup else font).render(text, True, color)
        for text, is_sup in segments
    ]
    raise_by = font.get_height() // 3
    width = sum(surf.get_width() for surf in rendered)
    height = font.get_height() + raise_by
    surface = pygame.Surface((width, height), pygame.SRCALPHA)

    x = 0
    for (text, is_sup), surf in zip(segments, rendered):
        y = 0 if is_sup else raise_by
        surface.blit(surf, (x, y))
        x += surf.get_width()
    return surface

def draw_g35_function_labels(screen, function_selector_buttons):
    # Must be called after manager.draw_ui so the text sits on top of the buttons
    font = pygame.font.Font(None, 30)
    superscript_font = pygame.font.Font(None, 24)
    for name, btn in function_selector_buttons.items():
        top_line, bottom_segments = G35_FUNCTION_LABELS[name]
        top_surface = font.render(top_line, True, LINE_COLOR)
        bottom_surface = render_math_text(bottom_segments, font, superscript_font, LINE_COLOR)
        screen.blit(top_surface, top_surface.get_rect(midbottom=(btn.rect.centerx, btn.rect.centery - 2)))
        screen.blit(bottom_surface, bottom_surface.get_rect(midtop=(btn.rect.centerx, btn.rect.centery - 6)))

def draw_g35_numpad_labels(screen, numpad_buttons):
    # Must be called after manager.draw_ui so the text sits on top of the buttons
    font = pygame.font.Font(None, 30)
    for name, btn in numpad_buttons.items():
        # Selected button has a light background, so its number is drawn dark
        color = BACKGROUND if btn.is_selected else LINE_COLOR
        text_surface = font.render(name, True, color)
        screen.blit(text_surface, text_surface.get_rect(center=btn.rect.center))

def select_g35_numpad_button(numpad_buttons, x):
    # Highlight only the last pressed x so the current input stays visible
    for name, btn in numpad_buttons.items():
        btn.select() if name == str(x) else btn.unselect()

def draw_g35_io_labels(screen, numpad_buttons, function_name, x):
    """Draw 'output y = f(x)' above the numpad and 'input x =' to its left."""
    font = pygame.font.Font(None, 32)
    grid_top = numpad_buttons["1"].rect.top
    grid_left = numpad_buttons["1"].rect.left
    grid_center_y = numpad_buttons["4"].rect.centery

    output_text = "output y =" if x is None else f"output y = {G35_FUNCTIONS[function_name](x)}"
    output_surface = font.render(output_text, True, LINE_COLOR)
    screen.blit(output_surface, output_surface.get_rect(bottomleft=(grid_left - 90, grid_top - 15)))

    input_surface = font.render("input x =", True, LINE_COLOR)
    screen.blit(input_surface, input_surface.get_rect(midright=(grid_left - 10, grid_center_y)))

def draw_g35_stack_labels(screen, stack_nav_buttons):
    # Must be called after manager.draw_ui so the text sits on top of the buttons
    font = pygame.font.Font(None, 26)
    for name, btn in stack_nav_buttons.items():
        top_line, bottom_line = G35_STACK_LABELS[name]
        top_surface = font.render(top_line, True, LINE_COLOR)
        bottom_surface = font.render(bottom_line, True, LINE_COLOR)
        screen.blit(top_surface, top_surface.get_rect(midbottom=(btn.rect.centerx, btn.rect.centery - 2)))
        screen.blit(bottom_surface, bottom_surface.get_rect(midtop=(btn.rect.centerx, btn.rect.centery + 2)))
