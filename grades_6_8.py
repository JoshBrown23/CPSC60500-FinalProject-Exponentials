import pygame
import math

BACKGROUND = (20, 20, 20)
WHITE = (230, 230, 230)
BLUE = (60, 130, 230)
GREEN = (40, 170, 100)
RED = (210, 65, 65)
GRAY = (110, 110, 110)

WIDTH = 800
HEIGHT = 640

GROWTH_RATE = 1.0
UNRESTRICTED_RATE = 0.25
MAX_EXPERIMENTS = 4

MODEL_SCREEN = 0
EXPERIMENT_SCREEN = 1
FINAL_SCREEN = 2


class Grades68:

    # Set up the 6-8 simulation state, fonts, and clickable button/input rectangles
    def __init__(self):

        pygame.font.init()

        self.screen_state = MODEL_SCREEN
        self.growth_type = None

        self.initial_population = ""
        self.duration = ""
        self.capacity = "1000"

        self.active_input = None

        self.experiments = []
        self.current_experiment = None

        self.question_number = 0
        self.question_result = ""
        self.question_answered = False

        self.font = pygame.font.Font(None, 25)
        self.small_font = pygame.font.Font(None, 19)
        self.title_font = pygame.font.Font(None, 38)

        self.buttons = {
            "unrestricted": pygame.Rect(100, 180, 270, 65),
            "restricted": pygame.Rect(430, 180, 270, 65),

            "initial": pygame.Rect(350, 110, 250, 40),
            "duration": pygame.Rect(350, 165, 250, 40),
            "capacity": pygame.Rect(350, 220, 250, 40),

            "plot": pygame.Rect(300, 275, 180, 45),
            "new": pygame.Rect(510, 275, 180, 45),

            "continue": pygame.Rect(650, 20, 120, 45),
            "home": pygame.Rect(30, 20, 120, 45),

            "next_question": pygame.Rect(570, 575, 180, 40)
        }

    # math models
    # Exponential growth model: population grows without any limit
    def unrestricted_growth(self, p0, t):
        population = p0 * math.exp(UNRESTRICTED_RATE * t)
        return population

    # Logistic growth model: population levels off at the carrying capacity
    def restricted_growth(self, p0, t, capacity):
        population = capacity / (
            1 + ((capacity - p0) / p0) * math.exp(-GROWTH_RATE * t)
        )
        return population

    # draw helpers
    # Draw text at a top-left position
    def draw_text(self, screen, text, x, y, font=None, color=WHITE):
        if font is None:
            font = self.font

        text_image = font.render(str(text), True, color)
        screen.blit(text_image, (x, y))

    # Draw text horizontally centered on the screen
    def draw_centered(self, screen, text, y, font=None, color=WHITE):
        if font is None:
            font = self.font

        text_image = font.render(str(text), True, color)
        text_position = text_image.get_rect(
            center=(WIDTH // 2, y)
        )
        screen.blit(text_image, text_position)

    # Draw a rounded button with centered text
    def draw_button(self, screen, rect, text, color=BLUE, font=None):
        if font is None:
            font = self.font

        pygame.draw.rect(screen, color, rect, border_radius=10)
        pygame.draw.rect(screen, WHITE, rect, 2, border_radius=10)
        text_image = font.render(str(text), True, WHITE)
        text_position = text_image.get_rect(center=rect.center)
        screen.blit(text_image, text_position)

    # Draw a text input box, highlighted in blue while it is the active input
    def draw_input(self, screen, rect, text, active=False):
        pygame.draw.rect(screen, BACKGROUND, rect, border_radius=6)
        if active:
            color = BLUE
        else:
            color = WHITE

        pygame.draw.rect(screen, color, rect, 2, border_radius=6)
        self.draw_text(screen, text, rect.x + 10, rect.y + 10)

    # main function drawer
    # Clear the screen and draw whichever screen is currently active
    def draw(self, screen):
        screen.fill(BACKGROUND)
        if self.screen_state == MODEL_SCREEN:

            self.draw_model_screen(screen)
        elif self.screen_state == EXPERIMENT_SCREEN:

            self.draw_experiment_screen(screen)
        elif self.screen_state == FINAL_SCREEN:
            self.draw_final_screen(screen)

    # model select
    # Draw the model selection screen (unrestricted vs restricted growth)
    def draw_model_screen(self, screen):
        self.draw_centered(
            screen,
            "Grades 6-8: Population Growth",
            65,
            self.title_font
        )
        self.draw_centered(
            screen,
            "Choose a population growth model",
            120
        )
        self.draw_button(
            screen,
            self.buttons["unrestricted"],
            "Unrestricted Growth",
            BLUE
        )
        self.draw_button(
            screen,
            self.buttons["restricted"],
            "Restricted Growth",
            GREEN
        )
        self.draw_text(
            screen,
            "Exponential Growth:",
            150,
            290
        )
        self.draw_text(
            screen,
            "P(t) = P0 * e^(rt)",
            150,
            325
        )
        self.draw_text(
            screen,
            "Logistic Growth:",
            450,
            290
        )
        self.draw_text(
            screen,
            "P(t) = K / (1 + ((K-P0)/P0)*e^(-rt))",
            400,
            325,
            self.small_font
        )
        self.draw_centered(
            screen,
            "Select a model to begin your experiment.",
            410
        )
        self.draw_button(
            screen,
            self.buttons["home"],
            "Home",
            GRAY
        )
        self.draw_button(
            screen,
            self.buttons["continue"],
            "Continue",
            GRAY
        )

    # experiment screen
    # Draw the experiment screen: inputs, graph, and stored experiments table
    def draw_experiment_screen(self, screen):
        self.draw_centered(
            screen,
            "Population Growth Experiment",
            30,
            self.title_font
        )
        if self.growth_type == "unrestricted":

            model_name = "Unrestricted Growth"
        else:
            model_name = "Restricted Growth"

        self.draw_centered(screen, model_name, 70)
        self.draw_text(
            screen,
            "Initial Population:",
            125,
            120
        )
        self.draw_text(
            screen,
            "Duration (maximum 100 years):",
            65,
            175
        )
        if self.growth_type == "restricted":
            self.draw_text(
                screen,
                "Carrying Capacity:",
                125,
                230
            )
            self.draw_input(
                screen,
                self.buttons["capacity"],
                self.capacity,
                self.active_input == "capacity"
            )
        self.draw_input(
            screen,
            self.buttons["initial"],
            self.initial_population,
            self.active_input == "initial"
        )
        self.draw_input(
            screen,
            self.buttons["duration"],
            self.duration,
            self.active_input == "duration"
        )
        self.draw_button(
            screen,
            self.buttons["plot"],
            "Plot Graph",
            GREEN
        )
        self.draw_button(
            screen,
            self.buttons["new"],
            "New Experiment",
            BLUE,
            self.small_font
        )
        if self.current_experiment is not None:

            self.draw_graph(
                screen,
                pygame.Rect(45, 365, 420, 190),
                self.current_experiment["points"],
                self.current_experiment["type"]
            )
        else:
            graph_rect = pygame.Rect(45, 365, 420, 190)
            pygame.draw.rect(screen, WHITE, graph_rect, 2)

        self.draw_experiment_table(screen)

        if len(self.experiments) >= MAX_EXPERIMENTS:
            self.draw_text(
                screen,
                "Maximum of 4 experiments reached.",
                490,
                610,
                self.small_font,
                RED
            )
        self.draw_button(
            screen,
            self.buttons["home"],
            "Home",
            GRAY
        )
        self.draw_button(
            screen,
            self.buttons["continue"],
            "Continue",
            GRAY
        )

    # Draw a single experiment's growth curve with labeled axes inside `rect`
    def draw_graph(self, screen, rect, points, growth_type):
        pygame.draw.rect(screen, WHITE, rect)
        if len(points) < 2:
            return
        max_population = 1
        for point in points:
            if point[1] > max_population:
                max_population = point[1]
        max_time = 1
        for point in points:
            if point[0] > max_time:
                max_time = point[0]

        left = rect.x + 50
        right = rect.right - 15
        top = rect.y + 25
        bottom = rect.bottom - 40

        # draw y-axis
        pygame.draw.line(
            screen,
            BACKGROUND,
            (left, top),
            (left, bottom),
            2
        )

        # draw x-axis
        pygame.draw.line(
            screen,
            BACKGROUND,
            (left, bottom),
            (right, bottom),
            2
        )

        # draw x-axis labels
        for year in range(0, max_time + 1):
            if year % max(1, max_time // 5) == 0:
                x_position = left + (
                        year / max_time
                ) * (right - left)
                pygame.draw.line(
                    screen,
                    BACKGROUND ,
                    (int(x_position), bottom),
                    (int(x_position), bottom + 5),
                    2
                )
                label = self.small_font.render(
                    str(year),
                    True,
                    BACKGROUND
                )
                label_position = label.get_rect(
                    center=(int(x_position), bottom + 17)
                )
                screen.blit(label, label_position)

        # draw y-axis labels
        for i in range(6):
            population = max_population * i / 5
            y_position = bottom - (
                    i / 5
            ) * (bottom - top)
            label = self.small_font.render(
                f"{population:,.0f}",
                True,
                BACKGROUND
            )
            label_position = label.get_rect(
                midright=(left - 8, int(y_position))
            )
            screen.blit(label, label_position)

        # get graph points
        graph_points = []
        for t, population in points:
            px = left + (
                    t / max_time
            ) * (right - left)

            py = bottom - (
                    population / max_population
            ) * (bottom - top)
            graph_points.append((int(px), int(py)))

        if growth_type == "unrestricted":
            color = BLUE
        else:
            color = GREEN
        pygame.draw.lines(
            screen,
            color,
            False,
            graph_points,
            3
        )

        # axis titles
        self.draw_text(
            screen,
            "Population",
            rect.x + 5,
            rect.y - 18,
            self.small_font
        )
        self.draw_text(
            screen,
            "Time (Years)",
            rect.centerx - 35,
            rect.bottom - 20,
            self.small_font
        )
        pygame.draw.rect(screen, WHITE, rect, 2)

    # experiment table
    # List all stored experiments with their settings and final population
    def draw_experiment_table(self, screen):
        x = 490
        y = 350
        self.draw_text(
            screen,
            "Stored Experiments:",
            x,
            y
        )
        y = y + 28

        for index, experiment in enumerate(self.experiments):
            if experiment["type"] == "unrestricted":
                model = "Unrestricted"
            else:
                model = "Restricted"
            self.draw_text(
                screen,
                f"{index + 1}. {model}",
                x,
                y,
                self.small_font
            )
            y = y + 19
            self.draw_text(
                screen,
                f"P0: {experiment['initial']} Years: {experiment['duration']}",
                x + 10,
                y,
                self.small_font
            )
            y = y + 19
            self.draw_text(
                screen,
                f"Final: {experiment['final_population']:,.1f}",
                x + 10,
                y,
                self.small_font,
                GREEN
            )
            y = y + 22

    # comparison graph
    # Draw both growth models on the same axes so they can be compared
    def draw_comparison_graph(self, screen):
        rect = pygame.Rect(100, 65, 600, 260)
        pygame.draw.rect(screen, WHITE, rect)
        pygame.draw.rect(screen, WHITE, rect, 2)

        # population settings
        p0 = 10
        capacity = 100
        years = 12
        unrestricted = []
        restricted = []

        # calculate both growth models
        for t in range(years + 1):
            unrestricted_population = self.unrestricted_growth(p0, t)
            restricted_population = self.restricted_growth(
                p0,
                t,
                capacity
            )
            unrestricted.append(unrestricted_population)
            restricted.append(restricted_population)

        # set graph scale
        maximum = capacity * 1.15
        left = rect.x + 45
        right = rect.right - 20
        top = rect.y + 30
        bottom = rect.bottom - 35

        # draw both axis
        pygame.draw.line(
            screen,
            BACKGROUND,
            (left, top),
            (left, bottom),
            2
        )
        pygame.draw.line(
            screen,
            BACKGROUND,
            (left, bottom),
            (right, bottom),
            2
        )

        # y-axis label
        self.draw_text(
            screen,
            "Population",
            rect.x - 5,
            rect.y + 115,
            self.small_font,
            BACKGROUND
        )

        # x-axis label
        self.draw_text(
            screen,
            "Years",
            rect.centerx - 15,
            rect.bottom - 20,
            self.small_font,
            BACKGROUND
        )

        # draw year numbers
        for year in range(0, years + 1, 5):
            x_position = left + (
                    year / years
            ) * (right - left)
            pygame.draw.line(
                screen,
                BACKGROUND,
                (int(x_position), bottom),
                (int(x_position), bottom + 6),
                2
            )
            year_label = self.small_font.render(
                str(year),
                True,
                BACKGROUND
            )
            year_position = year_label.get_rect(
                center=(int(x_position), bottom + 16)
            )
            screen.blit(year_label, year_position)

        # convert population values into graph positions
        def convert(values):
            result = []
            for t in range(len(values)):
                value = values[t]

                px = left + (t / years) * (right - left)
                py = bottom - (value / maximum) * (bottom - top)

                result.append((int(px), int(py)))

            return result

        # restrict drawing to the inside of the graph box
        old_clip = screen.get_clip()
        screen.set_clip(
            pygame.Rect(
                left,
                top,
                right - left,
                bottom - top
            )
        )

        # draw unrestricted growth
        pygame.draw.lines(
            screen,
            BLUE,
            False,
            convert(unrestricted),
            3
        )

        # draw restricted growth
        pygame.draw.lines(
            screen,
            GREEN,
            False,
            convert(restricted),
            3
        )

        # Restore normal drawing area
        screen.set_clip(old_clip)

        # draw legend
        self.draw_text(
            screen,
            "Unrestricted Growth",
            rect.x + 50,
            rect.y + 5,
            self.small_font,
            BLUE
        )
        self.draw_text(
            screen,
            "Restricted Growth",
            rect.x + 300,
            rect.y + 5,
            self.small_font,
            GREEN
        )

    # final question screen
    # Draw the comparison graph, the current quiz question, and answer buttons
    def draw_final_screen(self, screen):
        self.draw_centered(
            screen,
            "Population Growth Comparison",
            30,
            self.title_font
        )
        self.draw_comparison_graph(screen)
        questions = [
            "Which population grows faster at first?",
            "When does population begin to slow?",
            "How does changing capacity affect the result?"
        ]
        self.draw_centered(
            screen,
            questions[self.question_number],
            355
        )
        if self.question_number == 0:
            options = [
                "Restricted Growth",
                "Unrestricted Growth"
            ]
        elif self.question_number == 1:
            options = [
                "0 years",
                "5 years",
                "10 years",
                "15 years"
            ]
        else:
            options = [
                "The speed of growth and final size of population is affected",
                "The population is not affected by capacity"
            ]
        positions = self.get_question_positions(len(options))
        for index in range(len(options)):
            self.draw_button(
                screen,
                positions[index],
                options[index],
                BLUE,
                self.small_font
            )
        if self.question_result != "":

            if self.question_result == "Correct!":
                color = GREEN
            else:
                color = RED
            self.draw_centered(
                screen,
                self.question_result,
                410,
                self.title_font,
                color
            )
        if self.question_answered == True:
            self.draw_button(
                screen,
                self.buttons["next_question"],
                "Next",
                GREEN
            )
        self.draw_button(
            screen,
            self.buttons["home"],
            "Home",
            GRAY
        )

    # question button locations
    # Return the on-screen rectangles for 2 or 4 answer options
    def get_question_positions(self, count):
        if count == 2:
            positions = [
                pygame.Rect(100, 445, 600, 48),
                pygame.Rect(100, 505, 600, 48)
            ]
            return positions
        elif count == 4:
            positions = [
                pygame.Rect(160, 425, 480, 38),
                pygame.Rect(160, 468, 480, 38),
                pygame.Rect(160, 511, 480, 38),
                pygame.Rect(160, 554, 480, 38)
            ]
            return positions
        else:
            return []

    # creates and stores experiments
    # Validate inputs, compute the growth curve point by point, and store the run
    def plot_experiment(self):
        try:
            p0 = int(self.initial_population)
            duration = int(self.duration)
            capacity = int(self.capacity)

            # check initial population
            if p0 <= 0:
                print("Initial population must be positive.")
                return

            # check experiment duration
            if duration < 1 or duration > 100:
                print("Duration must be between 1 and 100.")
                return

            # check carrying capacity
            if capacity <= p0:
                print("Capacity must exceed initial population.")
                return

            # check number of experiments
            if len(self.experiments) >= MAX_EXPERIMENTS:
                print("Maximum of four experiments reached.")
                return
            points = []

            # calculate population for each year
            for t in range(duration + 1):
                if self.growth_type == "unrestricted":
                    population = self.unrestricted_growth(p0, t)
                else:
                    population = self.restricted_growth(
                        p0,
                        t,
                        capacity
                    )
                points.append((t, population))

            # save experiment information
            experiment = {
                "type": self.growth_type,
                "initial": p0,
                "duration": duration,
                "capacity": capacity,
                "growth_rate": GROWTH_RATE,
                "final_population": points[-1][1],
                "points": points
            }
            self.experiments.append(experiment)
            self.current_experiment = experiment
            print("Experiment saved!")

        except (ValueError, OverflowError):
            print("Please enter valid numerical values.")

    # clear current experiment
    # Reset the input fields and current graph (saved experiments are kept)
    def clear_experiment(self):
        self.initial_population = ""
        self.duration = ""
        self.capacity = "1000"
        self.current_experiment = None
        self.active_input = None

        # previous experiments are saved now

    # quiz question answers
    # Check whether the chosen option index is correct and record the result
    def check_answer(self, answer):
        correct_answers = {
            0: 0,
            1: 1,
            2: 0
        }
        if answer == correct_answers[self.question_number]:
            self.question_result = "Correct!"
            self.question_answered = True
        else:
            self.question_result = "Incorrect!"
            self.question_answered = False

    # next question
    # Advance to the next quiz question, or finish and return "home" after the last one
    def next_question(self):
        if self.question_answered == False:
            return None
        if self.question_number < 2:
            self.question_number = self.question_number + 1
            self.question_result = ""
            self.question_answered = False
        else:
            self.reset_all()
            return "home"
        return None

    # reset everything
    # Restore the whole 6-8 module to its initial state
    def reset_all(self):
        self.screen_state = MODEL_SCREEN
        self.growth_type = None
        self.initial_population = ""
        self.duration = ""
        self.capacity = "1000"
        self.active_input = None
        self.experiments.clear()
        self.current_experiment = None
        self.question_number = 0
        self.question_result = ""
        self.question_answered = False

 # event handling
    # Route mouse clicks and key presses based on which screen is showing; returns "home" to exit
    def handle_event(self, event):

       # mouse inputs
        if event.type == pygame.MOUSEBUTTONDOWN:
            mouse = event.pos

            # model selection screens
            if self.screen_state == MODEL_SCREEN:

                if self.buttons["unrestricted"].collidepoint(mouse):
                    self.growth_type = "unrestricted"
                    self.screen_state = EXPERIMENT_SCREEN

                elif self.buttons["restricted"].collidepoint(mouse):
                    self.growth_type = "restricted"
                    self.screen_state = EXPERIMENT_SCREEN

                elif self.buttons["continue"].collidepoint(mouse):
                    self.screen_state = FINAL_SCREEN
                    self.question_number = 0
                    self.question_result = ""
                    self.question_answered = False

                elif self.buttons["home"].collidepoint(mouse):
                    return "home"

            # experiment screen
            elif self.screen_state == EXPERIMENT_SCREEN:

                if self.buttons["home"].collidepoint(mouse):
                    return "home"

                elif self.buttons["continue"].collidepoint(mouse):
                    self.screen_state = FINAL_SCREEN
                    self.question_number = 0
                    self.question_result = ""
                    self.question_answered = False

                elif self.buttons["initial"].collidepoint(mouse):
                    self.active_input = "initial"

                elif self.buttons["duration"].collidepoint(mouse):
                    self.active_input = "duration"

                elif self.growth_type == "restricted" and self.buttons["capacity"].collidepoint(mouse):
                    self.active_input = "capacity"

                elif self.buttons["plot"].collidepoint(mouse):
                    self.active_input = None
                    self.plot_experiment()

                elif self.buttons["new"].collidepoint(mouse):
                    self.clear_experiment()
                    if len(self.experiments) < MAX_EXPERIMENTS:
                        self.screen_state = MODEL_SCREEN

            # final screen
            elif self.screen_state == FINAL_SCREEN:
                if self.buttons["home"].collidepoint(mouse):
                    return "home"

                if self.question_answered == True:
                    if self.buttons["next_question"].collidepoint(mouse):
                        return self.next_question()

                else:
                    if self.question_number == 0:
                        positions = self.get_question_positions(2)
                    elif self.question_number == 1:
                        positions = self.get_question_positions(4)
                    else:
                        positions = self.get_question_positions(2)
                    for index in range(len(positions)):
                        if positions[index].collidepoint(mouse):
                            self.check_answer(index)
                            break

        # keyboard inputs
        elif event.type == pygame.KEYDOWN:
            if self.screen_state == EXPERIMENT_SCREEN:
                if self.active_input is not None:
                    if self.active_input == "initial":
                        current = self.initial_population
                    elif self.active_input == "duration":
                        current = self.duration
                    else:
                        current = self.capacity

                    # deletes the last number
                    if event.key == pygame.K_BACKSPACE:
                        current = current[:-1]

                    # finish entering information
                    elif event.key == pygame.K_RETURN:
                        self.active_input = None

                    # only allow numbers
                    elif event.unicode.isdigit():
                        if len(current) < 12:
                            current = current + event.unicode

                    # save the new input
                    if self.active_input == "initial":
                        self.initial_population = current
                    elif self.active_input == "duration":
                        self.duration = current
                    elif self.active_input == "capacity":
                        self.capacity = current
        return None


# main.py functions
grades68_simulation = Grades68()

# Called by main.py when the user enters the 6-8 module; resets it to a fresh state
def start_grades_68():
    grades68_simulation.reset_all()

# Forward an event from main.py into the simulation; returns "home" to leave the module
def handle_grades_68_event(event):
    return grades68_simulation.handle_event(event)

# Forward the draw call from the main loop
def draw_grades_68(screen):
    grades68_simulation.draw(screen)


