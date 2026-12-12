import os, sys
import pygame
import pygame_gui
import pygame_widgets
import threading
import random

from k2 import update_k2_initial_sim, update_k2_linear_sim, draw_k2_display, reset_k2_sim, display_k2_question, read_k2_question, get_k2_question_answers
from g35 import start_g35_question, answer_g35_question, draw_g35_quiz_graph, draw_g35_quiz_text
from g35 import draw_g35_graph, draw_g35_line_graph, draw_g35_function_labels, draw_g35_numpad_labels, draw_g35_stack_labels, draw_g35_io_labels, select_g35_button
from visual import FUNCTION_COLORS, draw_main_menu, create_main_menu_buttons, draw_grade_template, create_grade_template_buttons, create_sim_control_buttons, create_k_selector_buttons, create_question_answer_buttons, create_function_selector_buttons, create_g35_numpad_buttons, create_stack_nav_buttons, create_plot_control_buttons, create_g35_answer_buttons, create_new_question_button, update_question_answer_text, lock_question_answer_buttons, reset_question_answer_buttons, MAIN_MENU_THEME
from grades_6_8 import start_grades_68, handle_grades_68_event, draw_grades_68

# Entry point: set up the window and buttons, then run the event/render loop
def main():
    pygame.init()

    screen = pygame.display.set_mode((800, 640))
    title_font = pygame.font.Font(None, 36)
    clock = pygame.time.Clock()

    manager = pygame_gui.UIManager((800, 640), MAIN_MENU_THEME)

    # Simulation state
    current_stack = 1
    current_block = 0
    question_number = 0
    k = 1
    g35_function = "linear"
    g35_x = None # None until a numpad button is pressed
    g35_highlight = None # stack highlighted orange by Previous/Next Stack, None when off
    g35_plot_function = "linear" # selected function on the second 3-5 screen
    g35_plot_x = None # x pressed on the second 3-5 screen, None until a numpad button is pressed
    g35_plotted = {} # function name -> x it was plotted at (one line per function)
    g35_quiz = None # current question on the final 3-5 screen, generated on first visit

    box = pygame.Rect(0, 0, 3, 3)

    def resource_path(relative_path):
        if getattr(sys, "frozen", False) and hasattr(sys, "_MEIPASS"):
            base_path = sys._MEIPASS
        else:
            base_path = os.path.abspath(".")
        return os.path.join(base_path, relative_path)

    robot = pygame.image.load(resource_path("robot.png")).convert_alpha()


    placed_blocks = []
    answers = []

    running = True
    correct_answer = True

    last_move_time = 0
    move_delay = 100  # milliseconds

    play_flag = 1  # 1 for play, 0 for pause
    answer_selected_flag = 0 # 1 if answer has been selected, 0 if answer has not been selected
    question_needs_reading = False

    application_state = 0 # 0 = Main Menu, 1 = Grades K-2, 2 = Grades 3-5, 3 = Grades 6-8
    application_substate = 0 # 0 = first window, 1 = second window, 2 = third window

    # ----- BUTTONS -----
    main_menu_buttons = create_main_menu_buttons(manager)
    grade_template_buttons = create_grade_template_buttons(manager)
    sim_control_buttons = create_sim_control_buttons(manager)
    k_selector_buttons = create_k_selector_buttons(manager)
    question_answer_buttons = create_question_answer_buttons(manager)
    function_selector_buttons = create_function_selector_buttons(manager)
    g35_numpad_buttons = create_g35_numpad_buttons(manager)
    stack_nav_buttons = create_stack_nav_buttons(manager)
    plot_function_buttons = create_function_selector_buttons(manager, color_coded=True)
    plot_numpad_buttons = create_g35_numpad_buttons(manager)
    plot_control_buttons = create_plot_control_buttons(manager)
    g35_answer_buttons = create_g35_answer_buttons(manager)
    new_question_button = create_new_question_button(manager)
    select_g35_button(function_selector_buttons, g35_function)
    select_g35_button(plot_function_buttons, g35_plot_function)

    # HIDE NON-MENU BUTTONS ON START-UP
    for btn in grade_template_buttons.values():
        btn.hide()
    
    for btn in sim_control_buttons.values():
        btn.hide()
    
    for btn in k_selector_buttons.values():
        btn.hide()

    for btn in question_answer_buttons.values():
        btn.hide()

    for btn in function_selector_buttons.values():
        btn.hide()

    for btn in g35_numpad_buttons.values():
        btn.hide()

    for btn in stack_nav_buttons.values():
        btn.hide()

    for btn in plot_function_buttons.values():
        btn.hide()

    for btn in plot_numpad_buttons.values():
        btn.hide()

    for btn in plot_control_buttons.values():
        btn.hide()

    for btn in g35_answer_buttons.values():
        btn.hide()

    for btn in new_question_button.values():
        btn.hide()

    # HIDE/SHOW BUTTONS DEPENDING ON CURRENT STATE/SUBSTATE
    # Hide every button, then show only the ones needed by the new screen
    def enter_state(state, substate):
        # HIDE EVERYTHING FIRST FOR CLEAN SLATE
        for btn in main_menu_buttons.values():
            btn.hide()

        for btn in grade_template_buttons.values():
            btn.hide()

        for btn in sim_control_buttons.values():
            btn.hide()

        for btn in k_selector_buttons.values():
            btn.hide()

        for btn in question_answer_buttons.values():
            btn.hide()

        for btn in function_selector_buttons.values():
            btn.hide()

        for btn in g35_numpad_buttons.values():
            btn.hide()

        for btn in stack_nav_buttons.values():
            btn.hide()

        for btn in plot_function_buttons.values():
            btn.hide()

        for btn in plot_numpad_buttons.values():
            btn.hide()

        for btn in plot_control_buttons.values():
            btn.hide()

        for btn in g35_answer_buttons.values():
            btn.hide()

        for btn in new_question_button.values():
            btn.hide()

        # IF MOVING TO MAIN-MENU:
        if state == 0:
            for btn in main_menu_buttons.values():
                btn.show()
        
        # IF MOVING TO K-2:
        elif state == 1:
            if substate == 1:
                for btn in grade_template_buttons.values():
                    btn.show()
            
                for btn in sim_control_buttons.values():
                    btn.show()

            if substate == 2:
                for btn in grade_template_buttons.values():
                    btn.show()

                for btn in sim_control_buttons.values():
                    btn.show()

                for btn in k_selector_buttons.values():
                    btn.show()
            
            if substate == 3:

                for btn in grade_template_buttons.values():
                    btn.show()

                for btn in sim_control_buttons.values():
                    btn.show()

                for btn in question_answer_buttons.values():
                    btn.show()

                grade_template_buttons["next"].hide()

        # IF MOVING TO 3-5:
        elif state == 2:
            if substate == 1:
                for btn in grade_template_buttons.values():
                    btn.show()

                for btn in function_selector_buttons.values():
                    btn.show()

                for btn in g35_numpad_buttons.values():
                    btn.show()

                for btn in stack_nav_buttons.values():
                    btn.show()

            if substate == 2:
                for btn in grade_template_buttons.values():
                    btn.show()

                for btn in plot_function_buttons.values():
                    btn.show()

                for btn in plot_numpad_buttons.values():
                    btn.show()

                for btn in plot_control_buttons.values():
                    btn.show()

            # Final 3-5 screen (questions); no Next since there's nothing after it
            if substate == 3:
                for btn in grade_template_buttons.values():
                    btn.show()

                for btn in g35_answer_buttons.values():
                    btn.show()

                for btn in new_question_button.values():
                    btn.show()

                grade_template_buttons["next"].hide()

        # IF MOVING TO 6-8:
        elif state == 3:
            for btn in grade_template_buttons.values():
                btn.show()
                pass


    while running:
        time_delta = clock.tick(60) / 1000.0

        # Handle events
        events = pygame.event.get()
        for event in events:
            manager.process_events(event)

            if event.type == pygame.QUIT:
                running = False
                pygame.quit()
                sys.exit()

            # GRADES 6-8 EVENT HANDLING (after QUIT so the window can still be closed from 6-8)
            if application_state == 3:

                result = handle_grades_68_event(event)

                if result == "home":
                    application_state = 0
                    application_substate = 0
                    enter_state(application_state, application_substate)

                continue

            if event.type == pygame_gui.UI_BUTTON_PRESSED:
                # ----- MAIN MENU BUTTONS -----
                if event.ui_element == main_menu_buttons["k2"]:
                    print("Grades K-2 Selected!")
                    application_state = 1
                    application_substate = 1
                    enter_state(application_state, application_substate)
                elif event.ui_element == main_menu_buttons["g35"]:
                    print("Grades 3-5 Selected!")
                    application_state = 2
                    application_substate = 1
                    enter_state(application_state, application_substate)
                elif event.ui_element == main_menu_buttons["g68"]:
                    print("Grades 6-8 Selected!")
                    application_state = 3
                    application_substate = 0
                    start_grades_68()
                    enter_state(application_state, application_substate)
                elif event.ui_element == main_menu_buttons["exit"]:
                    print("Exiting...")
                    pygame.quit()
                    sys.exit()
                
                # ----- NAVIGATION BUTTONS -----
                elif event.ui_element == grade_template_buttons["home"]:
                    print("Main Menu")
                    application_state = 0
                    application_substate = 0
                    enter_state(application_state, application_substate)

                elif event.ui_element == grade_template_buttons["next"]:
                    application_substate += 1
                    print(application_substate)
                    enter_state(application_state, application_substate)

                    # First visit to the final 3-5 screen generates its first question
                    if application_state == 2 and application_substate == 3 and g35_quiz is None:
                        g35_quiz = start_g35_question(g35_answer_buttons)

                    if application_state == 1:
                        current_stack, current_block, box, placed_blocks = reset_k2_sim(
                            current_stack, current_block, box, placed_blocks
                        )
                        if application_substate == 3:
                            k = random.randint(1,9)
                            question_number = random.randint(0,2)
                            answers = get_k2_question_answers(question_number, k)
                            update_question_answer_text(question_answer_buttons, answers)
                            question_needs_reading = True
                
                elif event.ui_element == grade_template_buttons["back"]:
                    application_substate -= 1
                    print(application_substate)
                    if application_substate <= 0:
                        application_state = 0
                        application_substate = 0
                        enter_state(application_state, application_substate)
                    else:
                        enter_state(application_state, application_substate)

                # ----- SIMULATION CONTROL BUTTONS -----
                elif event.ui_element == sim_control_buttons["play_pause"]:
                    play_flag = 1 - play_flag
                    if play_flag == 1:
                        print("Simulation unpaused!")
                    else:
                        print("Simulation paused!")
                
                elif event.ui_element == sim_control_buttons["reset"]:
                    print("Simulation reset!")
                    current_stack, current_block, box, placed_blocks = reset_k2_sim(
                        current_stack, current_block, box, placed_blocks
                    )
                    play_flag = 1  # Resume simulation after reset
                    correct_answer = True
                    answer_selected_flag = 0

                    if application_state == 1 and application_substate == 3:
                        k = random.randint(1,9)
                        question_number = random.randint(0,2)
                        answers = get_k2_question_answers(question_number, k)
                        reset_question_answer_buttons(question_answer_buttons)
                        update_question_answer_text(question_answer_buttons, answers)
                        question_needs_reading = True
                
                # ----- K SELECTOR BUTTONS -----
                elif event.ui_element == k_selector_buttons["1"]:
                    print("K = 1")
                    current_stack, current_block, box, placed_blocks = reset_k2_sim(
                        current_stack, current_block, box, placed_blocks
                    )
                    k = 1
                
                elif event.ui_element == k_selector_buttons["2"]:
                    print("K = 2")
                    current_stack, current_block, box, placed_blocks = reset_k2_sim(
                        current_stack, current_block, box, placed_blocks
                    )
                    k = 2

                elif event.ui_element == k_selector_buttons["3"]:
                    print("K = 3")
                    current_stack, current_block, box, placed_blocks = reset_k2_sim(
                        current_stack, current_block, box, placed_blocks
                    )
                    k = 3

                elif event.ui_element == k_selector_buttons["4"]:
                    print("K = 4")
                    current_stack, current_block, box, placed_blocks = reset_k2_sim(
                        current_stack, current_block, box, placed_blocks
                    )
                    k = 4

                elif event.ui_element == k_selector_buttons["5"]:
                    print("K = 5")
                    current_stack, current_block, box, placed_blocks = reset_k2_sim(
                        current_stack, current_block, box, placed_blocks
                    )
                    k = 5

                elif event.ui_element == k_selector_buttons["6"]:
                    print("K = 6")
                    current_stack, current_block, box, placed_blocks = reset_k2_sim(
                        current_stack, current_block, box, placed_blocks
                    )
                    k = 6

                elif event.ui_element == k_selector_buttons["7"]:
                    print("K = 7")
                    current_stack, current_block, box, placed_blocks = reset_k2_sim(
                        current_stack, current_block, box, placed_blocks
                    )
                    k = 7

                elif event.ui_element == k_selector_buttons["8"]:
                    print("K = 8")
                    current_stack, current_block, box, placed_blocks = reset_k2_sim(
                        current_stack, current_block, box, placed_blocks
                    )
                    k = 8

                elif event.ui_element == k_selector_buttons["9"]:
                    print("K = 9")
                    current_stack, current_block, box, placed_blocks = reset_k2_sim(
                        current_stack, current_block, box, placed_blocks
                    )
                    k = 9
                
                # ----- 3-5 FUNCTION SELECTOR BUTTONS -----
                elif event.ui_element in function_selector_buttons.values():
                    for name, btn in function_selector_buttons.items():
                        if event.ui_element == btn:
                            g35_function = name
                    print(f"Function = {g35_function}")
                    select_g35_button(function_selector_buttons, g35_function)

                # ----- 3-5 COLOR-CODED FUNCTION BUTTONS (SECOND SCREEN) -----
                elif event.ui_element in plot_function_buttons.values():
                    for name, btn in plot_function_buttons.items():
                        if event.ui_element == btn:
                            g35_plot_function = name
                    print(f"Plot function = {g35_plot_function}")
                    select_g35_button(plot_function_buttons, g35_plot_function)

                # ----- 3-5 NUMPAD BUTTONS (SECOND SCREEN) -----
                elif event.ui_element in plot_numpad_buttons.values():
                    for name, btn in plot_numpad_buttons.items():
                        if event.ui_element == btn:
                            g35_plot_x = int(name)
                            print(f"Plot input x = {name}")
                    select_g35_button(plot_numpad_buttons, g35_plot_x)

                # ----- 3-5 QUESTION BUTTONS (FINAL SCREEN) -----
                elif event.ui_element in g35_answer_buttons.values():
                    index = list(g35_answer_buttons.values()).index(event.ui_element)
                    if answer_g35_question(g35_answer_buttons, g35_quiz, index):
                        result = "Correct" if index == g35_quiz["correct"] else "Incorrect"
                        print(f"Answer: {g35_quiz['answers'][index]} -> {result}")

                elif event.ui_element == new_question_button["new_question"]:
                    g35_quiz = start_g35_question(g35_answer_buttons, g35_quiz)
                    print(f"New question: {g35_quiz['text']}")

                # ----- 3-5 PLOT CONTROL BUTTONS (SECOND SCREEN) -----
                # One line per function: plotting again replaces that function's x, so at most 3 lines exist
                elif event.ui_element == plot_control_buttons["plot"]:
                    if g35_plot_x is None:
                        print("Plot Function: pick an x first")
                    else:
                        g35_plotted[g35_plot_function] = g35_plot_x
                        print(f"Plot Function: {g35_plot_function} at x = {g35_plot_x}")

                # Only removes the selected function's plotted line; a preview-only line has nothing to clear
                elif event.ui_element == plot_control_buttons["clear"]:
                    if g35_plotted.pop(g35_plot_function, None) is None:
                        print(f"Clear Function Plot: no {g35_plot_function} line plotted")
                    else:
                        print(f"Clear Function Plot: cleared {g35_plot_function}")

                # ----- 3-5 NUMPAD BUTTONS -----
                elif event.ui_element in g35_numpad_buttons.values():
                    for name, btn in g35_numpad_buttons.items():
                        if event.ui_element == btn:
                            g35_x = int(name)
                            print(f"Input x = {name}")
                    g35_highlight = None
                    select_g35_button(g35_numpad_buttons, g35_x)

                # ----- 3-5 STACK NAVIGATION BUTTONS -----
                # First press highlights stack x; later presses move the highlight across stacks 1..x
                elif event.ui_element in stack_nav_buttons.values() and g35_x is not None:
                    if g35_highlight is None:
                        g35_highlight = g35_x
                    elif event.ui_element == stack_nav_buttons["previous"]:
                        g35_highlight = max(1, g35_highlight - 1)
                    else:
                        g35_highlight = min(g35_x, g35_highlight + 1)
                    print(f"Highlighted stack x = {g35_highlight}")
                    select_g35_button(g35_numpad_buttons, g35_highlight)

                # ----- QUESTION/ANSWER BUTTONS -----
                elif event.ui_element == question_answer_buttons["answer1"]:
                    print("Answer 1 selected!")
                    print("Wrong answer...")
                    answer_selected_flag = 1
                    correct_answer = False
                    lock_question_answer_buttons(question_answer_buttons)

                elif event.ui_element == question_answer_buttons["answer2"]:
                    print("Answer 2 selected!")
                    print("Wrong answer...")
                    answer_selected_flag = 1
                    correct_answer = False
                    lock_question_answer_buttons(question_answer_buttons)

                elif event.ui_element == question_answer_buttons["answer3"]:
                    print("Answer 3 selected!")
                    print("Correct!")
                    answer_selected_flag = 1
                    correct_answer = True
                    lock_question_answer_buttons(question_answer_buttons)

                elif event.ui_element == question_answer_buttons["answer4"]:
                    print("Answer 4 selected!")
                    if question_answer_buttons["answer4"].text == "":
                        print("No answer selected...")
                    else:
                        print("Wrong answer...")
                        answer_selected_flag = 1
                        correct_answer = False
                        lock_question_answer_buttons(question_answer_buttons)

        manager.update(time_delta)

        current_time = pygame.time.get_ticks()

        # ----- MAIN MENU CODE START -----
        if application_state == 0:
            draw_main_menu(screen, title_font, robot)
            manager.draw_ui(screen)
        # ----- MAIN MENU CODE END -----

        # ----- K-2 CODE START-----
        elif application_state == 1:
            draw_grade_template(screen, title_font)
            
            if application_substate == 1:
                #Advance simulation every 100ms
                if current_time - last_move_time >= move_delay:
                    current_stack, current_block, placed_blocks, last_move_time = update_k2_initial_sim(
                        current_stack, current_block, box, placed_blocks, last_move_time, move_delay, current_time, play_flag
                        )
            elif application_substate == 2:
                #Advance simulation every 100ms
                if current_time - last_move_time >= move_delay:
                    current_stack, current_block, placed_blocks, last_move_time = update_k2_linear_sim(
                        current_stack, current_block, box, placed_blocks, last_move_time, move_delay, current_time, play_flag, k
                        )
            
            elif application_substate == 3:
                if question_needs_reading:
                    question_needs_reading = False
                    threading.Thread(target=read_k2_question, args=(question_number,), daemon=True).start()

                #Advance simulation every 100ms
                if current_time - last_move_time >= move_delay:
                    current_stack, current_block, placed_blocks, last_move_time = update_k2_linear_sim(
                        current_stack, current_block, box, placed_blocks, last_move_time, move_delay, current_time, play_flag, k
                        )

            # DRAW
            draw_k2_display(screen, box, robot, placed_blocks, application_substate, question_number, answer_selected_flag, correct_answer, current_stack)
            manager.draw_ui(screen)
        # -------------------------


        # ----- 3-5 CODE -----
        elif application_state == 2:
            draw_grade_template(screen, title_font)

            if application_substate == 1:
                draw_g35_graph(screen, g35_function, g35_x, g35_highlight)
                manager.draw_ui(screen)
                draw_g35_function_labels(screen, function_selector_buttons)
                draw_g35_numpad_labels(screen, g35_numpad_buttons)
                draw_g35_stack_labels(screen, stack_nav_buttons)
                draw_g35_io_labels(screen, g35_numpad_buttons, g35_function, g35_highlight or g35_x)

            elif application_substate == 2:
                draw_g35_line_graph(screen, g35_plotted, g35_plot_function, g35_plot_x)
                manager.draw_ui(screen)
                draw_g35_function_labels(screen, plot_function_buttons, FUNCTION_COLORS)
                draw_g35_numpad_labels(screen, plot_numpad_buttons)
                draw_g35_stack_labels(screen, plot_control_buttons)
                draw_g35_io_labels(screen, plot_numpad_buttons, g35_plot_function, g35_plot_x)

            elif application_substate == 3:
                draw_g35_quiz_graph(screen, g35_quiz)
                manager.draw_ui(screen)
                draw_g35_stack_labels(screen, new_question_button)
                draw_g35_quiz_text(screen, g35_quiz, g35_answer_buttons, new_question_button["new_question"])
        # --------------------


        # ----- 6-8 CODE START -----
        elif application_state == 3:
            draw_grades_68(screen)
        # --------------------------

        pygame_widgets.update(events)
        pygame.display.flip()

    pygame.quit()

if __name__ == "__main__":
    main()
