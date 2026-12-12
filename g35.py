import math
import random
import pygame
from visual import BACKGROUND, LINE_COLOR, FUNCTION_COLORS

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
MIN_Y_MAX = 10   # y-axis never goes below 0-10, matching the fixed 1-10 x-axis

# Line graph (second 3-5 screen)
LINE_X_MAX = 10
LINE_SAMPLES = 200      # points per curve; more = smoother
LINE_WIDTH = 3
PREVIEW_STRENGTH = 0.35 # how strong the faint preview line is (0 = invisible, 1 = full color)

GRAPH_AREA = pygame.Rect(GRAPH_LEFT, GRAPH_TOP, GRAPH_RIGHT - GRAPH_LEFT, GRAPH_BOTTOM - GRAPH_TOP)
# Final 3-5 screen: graph shifted toward the center, leaving a right column for New Question + feedback
QUIZ_GRAPH_AREA = pygame.Rect(170, 50, 350, GRAPH_BOTTOM - GRAPH_TOP)

CORRECT_COLOR = (77, 204, 77)
INCORRECT_COLOR = (255, 77, 77)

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
    "new_question": ("New", "Question"),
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

def get_y_axis_for_value(value):
    """Return (y_max, step) so `value` fills roughly 70-80% of the graph height, with a 0-10 minimum."""
    target = MIN_Y_MAX if value is None else max(MIN_Y_MAX, Y_HEADROOM * value)
    for step in Y_STEPS:
        if math.ceil(target / step) <= MAX_GRIDLINES:
            break
    return math.ceil(target / step) * step, step

# Compute the y-axis scale for a function evaluated at the given x
def get_y_axis(function_name, x):
    return get_y_axis_for_value(None if x is None else G35_FUNCTIONS[function_name](x))

def draw_g35_axes(screen, y_max, step, area=GRAPH_AREA):
    """Draw horizontal gridlines, y labels, floor and wall inside `area`; return a value -> pixel y converter."""
    font = pygame.font.Font(None, 15)

    def value_to_y(value):
        return area.bottom - value / y_max * area.height

    # Gridlines and y labels at every step
    for value in range(0, y_max + 1, step):
        y = value_to_y(value)
        if value > 0:
            pygame.draw.line(screen, GRID_COLOR, (area.left, y), (area.right, y), 1)
        label = font.render(str(value), True, LINE_COLOR)
        screen.blit(label, label.get_rect(midright=(area.left - 6, y)))

    # Floor and wall
    pygame.draw.rect(screen, LINE_COLOR, pygame.Rect(area.left, area.bottom, area.width, 4))
    pygame.draw.rect(screen, LINE_COLOR, pygame.Rect(area.left - 4, area.top, 4, area.height + 4))
    return value_to_y

def draw_g35_graph(screen, function_name, x, highlight=None):
    """Draw axes, gridlines, labels and the block stacks for 1..x.

    The stack at `highlight` is drawn orange with its y value above it.
    """
    font = pygame.font.Font(None, 15)
    y_max, step = get_y_axis(function_name, x)
    graph_height = GRAPH_BOTTOM - GRAPH_TOP
    value_to_y = draw_g35_axes(screen, y_max, step)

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

# Convert an x value (0-10) to a pixel position inside the graph area
def line_x_to_px(x, area=GRAPH_AREA):
    return area.left + x / LINE_X_MAX * area.width

# Return a dimmed version of the color, used for the preview line and point
def fade_color(color, strength):
    # Blend toward the background so the color looks faint
    return tuple(round(c * strength + b * (1 - strength)) for c, b in zip(color, BACKGROUND))

def draw_g35_line_axes(screen, y_max, step, area=GRAPH_AREA):
    """Axes for a line graph: horizontal + faint vertical gridlines, x labels 0-10 on the ticks."""
    font = pygame.font.Font(None, 15)
    value_to_y = draw_g35_axes(screen, y_max, step, area)
    for n in range(LINE_X_MAX + 1):
        px = line_x_to_px(n, area)
        if n > 0:
            pygame.draw.line(screen, GRID_COLOR, (px, area.top), (px, area.bottom - 1), 1)
        label = font.render(str(n), True, LINE_COLOR)
        screen.blit(label, label.get_rect(midtop=(px, area.bottom + 8)))
    return value_to_y

def draw_g35_curves(screen, curves, y_max, value_to_y, area=GRAPH_AREA):
    """Draw (function name, color, width) curves across 0-10, clipped to `area`."""
    cap = y_max * 1.1  # values above the top are flattened just off-screen, then clipped
    previous_clip = screen.get_clip()
    screen.set_clip(area)
    for name, color, width in curves:
        f = G35_FUNCTIONS[name]
        points = [
            (line_x_to_px(t, area), value_to_y(min(f(t), cap)))
            for t in (i * LINE_X_MAX / LINE_SAMPLES for i in range(LINE_SAMPLES + 1))
        ]
        pygame.draw.lines(screen, color, False, points, width)
    screen.set_clip(previous_clip)

def draw_g35_line_graph(screen, plotted, preview_function=None, preview_x=None):
    """Draw the second 3-5 screen's line graph.

    `plotted` maps function name -> the x chosen when it was plotted. Each line runs across
    the whole 0-10 range, with a coordinate point at its chosen x. The y-axis fits the highest
    point, so steep lines continue past the top and are clipped. `preview_function` is drawn
    faint if it isn't plotted yet, and `preview_x` adds a faint point showing what Plot would add.
    """
    # (name, x, is_preview) for every coordinate point; the preview point is skipped if it's already plotted
    points = [(name, x, False) for name, x in plotted.items()]
    if preview_function and preview_x is not None and plotted.get(preview_function) != preview_x:
        points.append((preview_function, preview_x, True))

    highest_point = max((G35_FUNCTIONS[name](x) for name, x, _ in points), default=None)
    y_max, step = get_y_axis_for_value(highest_point)
    value_to_y = draw_g35_line_axes(screen, y_max, step)

    curves = []
    if preview_function and preview_function not in plotted:
        curves.append((preview_function, fade_color(FUNCTION_COLORS[preview_function], PREVIEW_STRENGTH), 2))
    curves += [(name, FUNCTION_COLORS[name], LINE_WIDTH) for name in plotted]
    draw_g35_curves(screen, curves, y_max, value_to_y)

    # Coordinate points with "(x, y)" labels; labels that would overlap get moved up
    point_font = pygame.font.Font(None, 20)
    placed_labels = []
    for name, x, is_preview in points:
        color = fade_color(FUNCTION_COLORS[name], PREVIEW_STRENGTH) if is_preview else FUNCTION_COLORS[name]
        y = G35_FUNCTIONS[name](x)
        center = (round(line_x_to_px(x)), round(value_to_y(y)))
        pygame.draw.circle(screen, BACKGROUND, center, 7)
        pygame.draw.circle(screen, color, center, 5)

        label = point_font.render(f"({x}, {y})", True, color)
        rect = label.get_rect(midbottom=(center[0], center[1] - 8))
        rect.right = min(rect.right, GRAPH_RIGHT)
        while any(rect.colliderect(other) for other in placed_labels):
            rect.y -= rect.height
        placed_labels.append(rect)
        # Background box so lines passing behind the label don't cut through the text
        pygame.draw.rect(screen, BACKGROUND, rect.inflate(6, 2), border_radius=3)
        screen.blit(label, rect)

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

# ----- FINAL 3-5 SCREEN: QUESTIONS -----

# First point where each pair crosses after x = 0 (pairs can cross more than once; only the first is asked)
FIRST_MEETINGS = {
    frozenset(("linear", "quadratic")): (2, 4),
    frozenset(("linear", "exponential")): (1, 2),
    frozenset(("quadratic", "exponential")): (2, 4),
}
# For x > 5 exponential grows fastest, then quadratic, then linear
GROWTH_RANK = {"linear": 1, "quadratic": 2, "exponential": 3}

# Phrase for referring to a function inside question text
def line_name(name):
    return f"the {name} line"

# Phrase for referring to a function as an answer choice
def answer_line_name(name):
    return f"{name.capitalize()} line"

def pick_wrong_answers(correct, candidates, count=3):
    """Pick `count` distinct candidates that aren't the correct answer."""
    wrong = []
    for candidate in candidates:
        if candidate != correct and candidate not in wrong:
            wrong.append(candidate)
    random.shuffle(wrong)
    return wrong[:count]

# Each question takes the two functions on the graph and returns
# (question text, correct answer, wrong answers, y value the graph must fit to show the answer)
def question_first_meeting(a, b):
    x, y = FIRST_MEETINGS[frozenset((a, b))]
    candidates = [f"({n}, {G35_FUNCTIONS[f](n)})" for f in (a, b) for n in range(1, 6)]
    correct = f"({x}, {y})"
    return f"Where do {line_name(a)} and {line_name(b)} first meet after x = 0?", correct, pick_wrong_answers(correct, candidates), 16

def question_higher_at(a, b):
    fa, fb = G35_FUNCTIONS[a], G35_FUNCTIONS[b]
    k = random.choice([n for n in range(1, 11) if fa(n) != fb(n)])
    higher, lower = (a, b) if fa(k) > fb(k) else (b, a)
    return f"Which line is higher at x = {k}?", answer_line_name(higher), [answer_line_name(lower), "They are equal"], max(fa(k), fb(k))

def question_y_at(a, b):
    name = random.choice((a, b))
    f = G35_FUNCTIONS[name]
    k = random.randint(1, 6)
    correct = f(k)
    candidates = [G35_FUNCTIONS[other](k) for other in G35_FUNCTIONS if other != name]
    candidates += [f(k - 1), f(k + 1), correct + 1, correct + 2, correct * 2]
    wrong = pick_wrong_answers(correct, [c for c in candidates if c > 0])
    return f"What is y on {line_name(name)} at x = {k}?", str(correct), [str(w) for w in wrong], correct

def question_grows_faster(a, b):
    faster, slower = sorted((a, b), key=GROWTH_RANK.get, reverse=True)
    view = max(G35_FUNCTIONS[a](10), G35_FUNCTIONS[b](10))
    return "Which line grows faster after x = 5?", answer_line_name(faster), [answer_line_name(slower), "They grow the same"], view

def question_reach_y(a, b):
    name = random.choice((a, b))
    k = random.randint(1, 6 if name == "exponential" else 10)
    y = G35_FUNCTIONS[name](k)
    correct = f"x = {k}"
    candidates = [f"x = {n}" for n in range(max(1, k - 3), min(10, k + 3) + 1)]
    return f"At what x does {line_name(name)} reach y = {y}?", correct, pick_wrong_answers(correct, candidates), y

G35_QUESTION_BANK = [question_first_meeting, question_higher_at, question_y_at, question_grows_faster, question_reach_y]

def generate_g35_question(previous=None):
    """Pick 2 random functions and a question type (not the same type as last time)."""
    a, b = random.sample(list(G35_FUNCTIONS), 2)
    types = [i for i in range(len(G35_QUESTION_BANK)) if previous is None or i != previous["type"]]
    question_type = random.choice(types)
    text, correct, wrong, view_value = G35_QUESTION_BANK[question_type](a, b)

    answers = [correct] + wrong
    random.shuffle(answers)
    answers += [""] * (4 - len(answers))  # fewer than 4 answers -> blank, unclickable rectangles
    return {
        "type": question_type,
        "functions": (a, b),
        "text": text,
        "answers": answers,
        "correct": answers.index(correct),
        "view_value": view_value,
        "selected": None,
    }

def set_answer_button_color(btn, color):
    # Answered buttons are disabled, so their color comes from the disabled background
    btn.colours["disabled_bg"] = pygame.Color(color)
    btn.rebuild()

def start_g35_question(answer_buttons, previous=None):
    """Generate a new question and reset the answer buttons for it."""
    quiz = generate_g35_question(previous)
    for answer, btn in zip(quiz["answers"], answer_buttons.values()):
        set_answer_button_color(btn, BACKGROUND)
        btn.enable() if answer else btn.disable()
    return quiz

def answer_g35_question(answer_buttons, quiz, index):
    """Lock in an answer: correct button green, chosen wrong button red, all buttons locked."""
    if quiz["selected"] is not None or not quiz["answers"][index]:
        return False
    quiz["selected"] = index
    for i, btn in enumerate(answer_buttons.values()):
        color = CORRECT_COLOR if i == quiz["correct"] else INCORRECT_COLOR if i == index else BACKGROUND
        set_answer_button_color(btn, color)
        btn.disable()
    return True

def wrap_text(text, font, width):
    # Keep "x = 5" style expressions together so they never break across lines
    words = []
    for word in text.split():
        if words and (word == "=" or words[-1].endswith("=")):
            words[-1] += " " + word
        else:
            words.append(word)

    lines, line = [], ""
    for word in words:
        candidate = f"{line} {word}".strip()
        if font.size(candidate)[0] <= width or not line:
            line = candidate
        else:
            lines.append(line)
            line = word
    return lines + [line] if line else lines

def draw_g35_quiz_graph(screen, quiz):
    """Draw the question's two functions as full lines, with a legend, and no points that give the answer away."""
    y_max, step = get_y_axis_for_value(quiz["view_value"])
    value_to_y = draw_g35_line_axes(screen, y_max, step, QUIZ_GRAPH_AREA)
    draw_g35_curves(screen, [(name, FUNCTION_COLORS[name], LINE_WIDTH) for name in quiz["functions"]], y_max, value_to_y, QUIZ_GRAPH_AREA)

    # Legend in the right column so the questions can use function names instead of colors
    font = pygame.font.Font(None, 24)
    for i, name in enumerate(quiz["functions"]):
        y = 70 + i * 28
        pygame.draw.line(screen, FUNCTION_COLORS[name], (548, y), (578, y), LINE_WIDTH)
        label = font.render(name, True, FUNCTION_COLORS[name])
        screen.blit(label, label.get_rect(midleft=(586, y)))

def draw_g35_quiz_text(screen, quiz, answer_buttons, new_question_button):
    """Question text, answer labels and the feedback message above New Question.

    Must be called after manager.draw_ui so the text sits on top of the buttons.
    """
    font = pygame.font.Font(None, 26)
    line_height = font.get_linesize()

    # Question on the left of the bottom box
    lines = ["Question:"] + wrap_text(quiz["text"], font, 275)
    for i, line in enumerate(lines):
        screen.blit(font.render(line, True, LINE_COLOR), (118, 448 + i * line_height))

    # Answer labels; colored (answered) buttons get dark text
    answer_font = pygame.font.Font(None, 24)
    for i, (answer, btn) in enumerate(zip(quiz["answers"], answer_buttons.values())):
        if not answer:
            continue
        colored = quiz["selected"] is not None and i in (quiz["correct"], quiz["selected"])
        color = BACKGROUND if colored else LINE_COLOR
        answer_lines = wrap_text(answer, answer_font, btn.rect.width - 12)
        top = btn.rect.centery - answer_font.get_linesize() * len(answer_lines) / 2
        for j, line in enumerate(answer_lines):
            surface = answer_font.render(line, True, color)
            screen.blit(surface, surface.get_rect(midtop=(btn.rect.centerx, round(top + j * answer_font.get_linesize()))))

    # Feedback above the New Question button
    if quiz["selected"] is not None:
        correct = quiz["selected"] == quiz["correct"]
        feedback = ("Correct,", "good job!") if correct else ("Incorrect,", "try again", "next time")
        color = CORRECT_COLOR if correct else INCORRECT_COLOR
        bottom = new_question_button.rect.top - 10
        for i, line in enumerate(reversed(feedback)):
            surface = font.render(line, True, color)
            screen.blit(surface, surface.get_rect(midbottom=(new_question_button.rect.centerx, bottom - i * line_height)))
