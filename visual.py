import pygame
import pygame_gui

BACKGROUND = (20, 20, 20)
LINE_COLOR = (230, 230, 230)

MAIN_MENU_THEME = {
    "button": {
        "colours": {
            "normal_bg": "#141414",
            "hovered_bg": "#2e2e2e",
            "active_bg": "#3c3c3c",
            "normal_border": "#e6e6e6",
            "hovered_border": "#ffffff",
            "active_border": "#ffffff",
            "normal_text": "#e6e6e6",
            "hovered_text": "#ffffff",
            "active_text": "#ffffff",
            "disabled_text": "#000000",
            "disabled_border": "#ffffff",
            "selected_bg": "#e6e6e6",
            "selected_border": "#ffffff",
            "selected_text": "#141414",
        },
        "misc": {
            "shape": "rounded_rectangle",
            "shape_corner_radius": "18",
            "border_width": "2",
        },
        "font": {
            "name": "noto_sans",
            "size": 26,
        },
    }
}

FUNCTION_COLORS = {
    "linear": (255, 77, 77),
    "quadratic": (77, 166, 255),
    "exponential": (77, 204, 77),
}

# Per-function button themes: same as the base button, but border in the function's color
# and a filled background in that color when selected
for _name, _rgb in FUNCTION_COLORS.items():
    _hex = "#{:02x}{:02x}{:02x}".format(*_rgb)
    MAIN_MENU_THEME[f"#{_name}_function"] = {
        "colours": {
            **MAIN_MENU_THEME["button"]["colours"],
            "normal_border": _hex,
            "hovered_border": _hex,
            "active_border": _hex,
            "selected_bg": _hex,
            "selected_border": _hex,
        },
        "misc": MAIN_MENU_THEME["button"]["misc"],
        "font": MAIN_MENU_THEME["button"]["font"],
    }

# Draw the main menu background, title, credit line, and Eddy the robot
def draw_main_menu(screen, font, robot):
    screen.fill(BACKGROUND)

    w, h = screen.get_size()
    title_text = font.render("Exploring Exponentials with Eddy", True, LINE_COLOR)
    screen.blit(title_text, title_text.get_rect(center=(w // 2, 60)))

    credit_font = pygame.font.Font(None, 24)
    credit_text = credit_font.render("Made by: Josh, Mohammed, Zach", True, LINE_COLOR)
    screen.blit(credit_text, credit_text.get_rect(bottomleft=(60, h - 40)))

    draw_eddy(screen, robot)

def draw_eddy(screen, robot):
    """Draw Eddy the Robot"""
    scaled_robot = pygame.transform.scale(robot, (200, 200))
    screen.blit(scaled_robot, (300, 100))

def create_main_menu_buttons(manager):
    """Create the main menu buttons, positioned by anchors.

    Grade buttons form a centered row; Exit is pinned to the
    bottom-right corner with a margin.
    """
    return {
        "k2": pygame_gui.elements.UIButton(
            relative_rect=pygame.Rect((-240, 55), (200, 100)),
            text="K-2",
            manager=manager,
            anchors={"centerx": "centerx", "centery": "centery"},
        ),
        "g35": pygame_gui.elements.UIButton(
            relative_rect=pygame.Rect((0, 55), (200, 100)),
            text="3-5",
            manager=manager,
            anchors={"centerx": "centerx", "centery": "centery"},
        ),
        "g68": pygame_gui.elements.UIButton(
            relative_rect=pygame.Rect((240, 55), (200, 100)),
            text="6-8",
            manager=manager,
            anchors={"centerx": "centerx", "centery": "centery"},
        ),
        "exit": pygame_gui.elements.UIButton(
            relative_rect=pygame.Rect((-95, -90), (75, 70)),
            text="Exit",
            manager=manager,
            anchors={"right": "right", "bottom": "bottom"},
        ),
    }

# Draw the shared grade-screen layout: a graph box on top and a question box below
def draw_grade_template(screen, font):
    screen.fill(BACKGROUND)
    lw = 3
    c = LINE_COLOR

    w, h = screen.get_size()
    graph_section = pygame.Rect(100, 25, 600, 400)
    pygame.draw.rect(screen, c, graph_section, lw, border_radius=8)
    question_section = pygame.Rect(100, 430, 600, 200)
    pygame.draw.rect(screen, c, question_section, lw, border_radius=8)



# Create the Home / Next / Back navigation buttons shared by all grade screens
def create_grade_template_buttons(manager):
    return {
        "home": pygame_gui.elements.UIButton(
            relative_rect=pygame.Rect((-75, 580), (60, 50)),
            text="Home",
            manager=manager,
            anchors={"right": "right", "top": "top"}
        ),
        "next": pygame_gui.elements.UIButton(
            relative_rect=pygame.Rect((-75, 100), (60, 50)),
            text="Next",
            manager=manager,
            anchors={"right": "right", "top": "top"}
        ),
        "back": pygame_gui.elements.UIButton(
            relative_rect=pygame.Rect((25, 100), (60, 50)),
            text="Back",
            manager=manager,
            anchors={"left": "left", "top": "top"}
        )
    }

# Create the linear / quadratic / exponential selector buttons along the bottom
def create_function_selector_buttons(manager, color_coded=False):
    # Text is left empty: UIButton can't render two lines, so the labels are drawn by draw_g35_function_labels
    # color_coded=True styles each button with its FUNCTION_COLORS theme entry
    buttons = {}
    for name, left in (("linear", 122), ("quadratic", 315), ("exponential", 508)):
        buttons[name] = pygame_gui.elements.UIButton(
            relative_rect=pygame.Rect((left, 485), (170, 90)),
            text="",
            manager=manager,
            anchors={"left": "left", "top": "top"},
            object_id=f"#{name}_function" if color_coded else None
        )
    return buttons

# Create the on-screen number pad (1-9 grid with 10 below) used to enter x values
def create_g35_numpad_buttons(manager):
    # 3x3 grid for 1-9 with 10 centered underneath; text drawn by draw_g35_numpad_labels
    size, gap = 48, 4
    left, top = 530, 80
    buttons = {}
    for n in range(1, 11):
        row, col = (3, 1) if n == 10 else divmod(n - 1, 3)
        buttons[str(n)] = pygame_gui.elements.UIButton(
            relative_rect=pygame.Rect((left + col * (size + gap), top + row * (size + gap)), (size, size)),
            text="",
            manager=manager,
            anchors={"left": "left", "top": "top"}
        )
    return buttons

# Create the Previous Stack / Next Stack buttons for the 3-5 block graph
def create_stack_nav_buttons(manager):
    # Text left empty: two-line labels are drawn by draw_g35_stack_labels
    return {
        "previous": pygame_gui.elements.UIButton(
            relative_rect=pygame.Rect((455, 320), (110, 75)),
            text="",
            manager=manager,
            anchors={"left": "left", "top": "top"}
        ),
        "next": pygame_gui.elements.UIButton(
            relative_rect=pygame.Rect((575, 320), (110, 75)),
            text="",
            manager=manager,
            anchors={"left": "left", "top": "top"}
        )
    }

# Create the 2x2 grid of answer buttons for the final 3-5 quiz screen
def create_g35_answer_buttons(manager):
    # 2x2 answer grid on the right of the bottom box; text drawn by draw_g35_quiz_text
    width, height, gap = 135, 75, 6
    left, top = 410, 452
    buttons = {}
    for i in range(4):
        row, col = divmod(i, 2)
        buttons[f"answer{i + 1}"] = pygame_gui.elements.UIButton(
            relative_rect=pygame.Rect((left + col * (width + gap), top + row * (height + gap)), (width, height)),
            text="",
            manager=manager,
            anchors={"left": "left", "top": "top"}
        )
    return buttons

# Create the New Question button on the final 3-5 quiz screen
def create_new_question_button(manager):
    # Right of the final 3-5 graph; feedback message is drawn above it
    return {
        "new_question": pygame_gui.elements.UIButton(
            relative_rect=pygame.Rect((555, 240), (120, 75)),
            text="",
            manager=manager,
            anchors={"left": "left", "top": "top"}
        )
    }

# Create the Plot Function / Clear Function Plot buttons for the line graph screen
def create_plot_control_buttons(manager):
    # Same spot as the stack buttons on the first 3-5 screen; labels drawn by draw_g35_stack_labels
    return {
        "plot": pygame_gui.elements.UIButton(
            relative_rect=pygame.Rect((455, 320), (110, 75)),
            text="",
            manager=manager,
            anchors={"left": "left", "top": "top"}
        ),
        "clear": pygame_gui.elements.UIButton(
            relative_rect=pygame.Rect((575, 320), (110, 75)),
            text="",
            manager=manager,
            anchors={"left": "left", "top": "top"}
        )
    }

# Create the Reset and Play/Pause simulation control buttons
def create_sim_control_buttons(manager):
    return {
        "reset": pygame_gui.elements.UIButton(
            relative_rect=pygame.Rect((400, 350), (100, 60)),
            text="Reset",
            manager=manager,
            anchors={"left": "left", "top": "top"}
        ),
        "play_pause": pygame_gui.elements.UIButton(
            relative_rect=pygame.Rect((550, 350), (100, 60)),
            text="Play/Pause",
            manager=manager,
            anchors={"left": "left", "top": "top"}
        )
    }

# Create the 3x3 grid of k-value selector buttons (k = 1 through 9)
def create_k_selector_buttons(manager):
    return {
        "1": pygame_gui.elements.UIButton(
            relative_rect=pygame.Rect((450, 150),(50, 50)),
            text="1",
            manager=manager,
            anchors={"left": "left", "top": "top"}
        ),
        "2": pygame_gui.elements.UIButton(
            relative_rect=pygame.Rect((500, 150),(50, 50)),
            text="2",
            manager=manager,
            anchors={"left": "left", "top": "top"}
        ),
        "3": pygame_gui.elements.UIButton(
            relative_rect=pygame.Rect((550, 150),(50, 50)),
            text="3",
            manager=manager,
            anchors={"left": "left", "top": "top"}
        ),
        "4": pygame_gui.elements.UIButton(
            relative_rect=pygame.Rect((450, 200),(50, 50)),
            text="4",
            manager=manager,
            anchors={"left": "left", "top": "top"}
        ),
        "5": pygame_gui.elements.UIButton(
            relative_rect=pygame.Rect((500, 200),(50, 50)),
            text="5",
            manager=manager,
            anchors={"left": "left", "top": "top"}
        ),
        "6": pygame_gui.elements.UIButton(
            relative_rect=pygame.Rect((550, 200),(50, 50)),
            text="6",
            manager=manager,
            anchors={"left": "left", "top": "top"}
        ),
        "7": pygame_gui.elements.UIButton(
            relative_rect=pygame.Rect((450, 250),(50, 50)),
            text="7",
            manager=manager,
            anchors={"left": "left", "top": "top"}
        ),
        "8": pygame_gui.elements.UIButton(
            relative_rect=pygame.Rect((500, 250),(50, 50)),
            text="8",
            manager=manager,
            anchors={"left": "left", "top": "top"}
        ),
        "9": pygame_gui.elements.UIButton(
            relative_rect=pygame.Rect((550, 250),(50, 50)),
            text="9",
            manager=manager,
            anchors={"left": "left", "top": "top"}
        )
    }

# Create the four answer buttons for the K-2 quiz questions
def create_question_answer_buttons(manager):
    return {
        "answer1": pygame_gui.elements.UIButton(
            relative_rect=pygame.Rect((400, 450),(100, 60)),
            text="",
            manager=manager,
            anchors={"left": "left", "top": "top"}
        ),
        "answer2": pygame_gui.elements.UIButton(
            relative_rect=pygame.Rect((550, 450),(100, 60)),
            text="",
            manager=manager,
            anchors={"left": "left", "top": "top"}
        ),
        "answer3": pygame_gui.elements.UIButton(
            relative_rect=pygame.Rect((400, 550),(100, 60)),
            text="",
            manager=manager,
            anchors={"left": "left", "top": "top"}
        ),
        "answer4": pygame_gui.elements.UIButton(
            relative_rect=pygame.Rect((550, 550),(100, 60)),
            text="",
            manager=manager,
            anchors={"left": "left", "top": "top"}
        ),
    }

# Write the four answer choices onto the K-2 answer buttons
def update_question_answer_text(question_answer_buttons, answers):
    question_answer_buttons["answer1"].set_text(str(answers[0]))
    question_answer_buttons["answer2"].set_text(str(answers[1]))
    question_answer_buttons["answer3"].set_text(str(answers[2]))
    question_answer_buttons["answer4"].set_text(str(answers[3]))

# Color answer 3 green and the rest red, then disable all four K-2 answer buttons
def lock_question_answer_buttons(question_answer_buttons):
    question_answer_buttons["answer1"].colours["disabled_bg"]=pygame.Color("#ff0000")
    question_answer_buttons["answer2"].colours["disabled_bg"]=pygame.Color("#ff0000")
    question_answer_buttons["answer3"].colours["disabled_bg"]=pygame.Color("#008000")
    question_answer_buttons["answer4"].colours["disabled_bg"]=pygame.Color("#ff0000")

    question_answer_buttons["answer1"].rebuild()
    question_answer_buttons["answer2"].rebuild()
    question_answer_buttons["answer3"].rebuild()
    question_answer_buttons["answer4"].rebuild()

    # Disable buttons so user can't select a second answer
    for btn in question_answer_buttons.values():
        btn.disable()

# Re-enable the K-2 answer buttons so a new question can be answered
def reset_question_answer_buttons(question_answer_buttons):
    # Enable buttons so user can select an answer
    for btn in question_answer_buttons.values():
        btn.enable()