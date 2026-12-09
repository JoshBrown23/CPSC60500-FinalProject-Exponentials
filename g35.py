import math
import pygame
from visual import BACKGROUND, LINE_COLOR

GRID_COLOR = (70, 70, 70)
BLOCK_COLOR = (255, 0, 0)
HIGHLIGHT_COLOR = (255, 165, 0)

# Graph area inside the left part of the top box (right side holds the numpad)
GRAPH_LEFT = 145
GRAPH_RIGHT = 415
GRAPH_TOP = 50
GRAPH_BOTTOM = 395
COLUMN_SPACING = 26
COLUMN_WIDTH = 18
BLOCK_GAP = 1    # gap between blocks inside a gridline section
SECTION_GAP = 3  # larger gap where a block meets a gridline
MIN_BLOCK_PX = 4 # blocks smaller than this get merged so they stay countable (0 disables)

Y_HEADROOM = 1.25
Y_STEPS = [1, 5, 10, 50, 100]
MAX_GRIDLINES = 20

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
    "plot": ("Plot", "Function"),
    "clear": ("Clear", "Function", "Plot"),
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

def draw_g35_function_labels(screen, function_selector_buttons, colors=None):
    # Must be called after manager.draw_ui so the text sits on top of the buttons
    # colors maps function name -> text color; defaults to LINE_COLOR for every button
    font = pygame.font.Font(None, 30)
    superscript_font = pygame.font.Font(None, 24)
    for name, btn in function_selector_buttons.items():
        top_line, bottom_segments = G35_FUNCTION_LABELS[name]
        # Selected button has a filled background, so its text is drawn dark
        color = BACKGROUND if btn.is_selected else (colors[name] if colors else LINE_COLOR)
        top_surface = font.render(top_line, True, color)
        bottom_surface = render_math_text(bottom_segments, font, superscript_font, color)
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

def select_g35_button(buttons, selected_name):
    # Highlight only the chosen button in a group so the current choice stays visible
    for name, btn in buttons.items():
        btn.select() if name == str(selected_name) else btn.unselect()

def get_y_axis(function_name, x):
    """Return (y_max, step) so f(x) fills roughly 70-80% of the graph height."""
    if x is None:
        return 5, 1
    target = Y_HEADROOM * G35_FUNCTIONS[function_name](x)
    for step in Y_STEPS:
        if math.ceil(target / step) <= MAX_GRIDLINES:
            break
    return math.ceil(target / step) * step, step

def draw_g35_graph(screen, function_name, x, highlight=None):
    """Draw axes, gridlines, labels and the block stacks for 1..x.

    The stack at `highlight` is drawn orange with its y value above it.
    """
    font = pygame.font.Font(None, 15)
    y_max, step = get_y_axis(function_name, x)
    graph_height = GRAPH_BOTTOM - GRAPH_TOP

    def value_to_y(value):
        return GRAPH_BOTTOM - value / y_max * graph_height

    # Gridlines and y labels at every step
    for value in range(0, y_max + 1, step):
        y = value_to_y(value)
        if value > 0:
            pygame.draw.line(screen, GRID_COLOR, (GRAPH_LEFT, y), (GRAPH_RIGHT, y), 1)
        label = font.render(str(value), True, LINE_COLOR)
        screen.blit(label, label.get_rect(midright=(GRAPH_LEFT - 6, y)))

    # Floor and wall
    pygame.draw.rect(screen, LINE_COLOR, pygame.Rect(GRAPH_LEFT, GRAPH_BOTTOM, GRAPH_RIGHT - GRAPH_LEFT, 4))
    pygame.draw.rect(screen, LINE_COLOR, pygame.Rect(GRAPH_LEFT - 4, GRAPH_TOP, 4, graph_height + 4))

    # x labels 1-10 under each column
    for n in range(1, 11):
        center_x = GRAPH_LEFT + n * COLUMN_SPACING - COLUMN_SPACING // 2
        label = font.render(str(n), True, LINE_COLOR)
        screen.blit(label, label.get_rect(midtop=(center_x, GRAPH_BOTTOM + 8)))

    if x is None:
        return

    # Steps of 1, 5 and 10 -> each block is 1; steps of 50 -> 5; steps of 100 -> 10
    unit = max(1, step // 10)
    # If blocks would be too thin to see, use the next block size that divides the step evenly
    px_per_value = graph_height / y_max
    for candidate in range(unit, step + 1):
        if step % candidate == 0 and candidate * px_per_value >= MIN_BLOCK_PX:
            unit = candidate
            break
    for n in range(1, x + 1):
        center_x = GRAPH_LEFT + n * COLUMN_SPACING - COLUMN_SPACING // 2
        value = G35_FUNCTIONS[function_name](n)
        color = HIGHLIGHT_COLOR if n == highlight else BLOCK_COLOR
        block_bottom = 0
        while block_bottom < value:
            block_top = min(block_bottom + unit, value)
            top_px = round(value_to_y(block_top))
            bottom_px = round(value_to_y(block_bottom))
            # Bigger gap at gridlines so each section between labels is easy to count
            gap = SECTION_GAP if block_bottom % step == 0 else BLOCK_GAP
            block = pygame.Rect(center_x - COLUMN_WIDTH // 2, top_px, COLUMN_WIDTH, max(1, bottom_px - top_px - gap))
            pygame.draw.rect(screen, color, block)
            block_bottom = block_top

        if n == highlight:
            value_label = pygame.font.Font(None, 20).render(str(value), True, HIGHLIGHT_COLOR)
            screen.blit(value_label, value_label.get_rect(midbottom=(center_x, round(value_to_y(value)) - 4)))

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
    # Labels can have any number of lines; the block of lines is centered on the button
    font = pygame.font.Font(None, 26)
    line_height = font.get_linesize()
    for name, btn in stack_nav_buttons.items():
        lines = G35_STACK_LABELS[name]
        top = btn.rect.centery - line_height * len(lines) / 2
        for i, line in enumerate(lines):
            surface = font.render(line, True, LINE_COLOR)
            screen.blit(surface, surface.get_rect(midtop=(btn.rect.centerx, round(top + i * line_height))))
