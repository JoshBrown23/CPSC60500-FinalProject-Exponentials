import sys
import pygame
import pygame_gui
import pygame_widgets

from k2 import update_k2_initial_sim, update_k2_linear_sim, draw_k2_display, reset_k2_sim
from audio import engine, question_1, question_2, question_3
from visual import draw_main_menu, create_main_menu_buttons, draw_grade_template, create_grade_template_buttons, create_sim_control_buttons, create_k_selector_buttons, MAIN_MENU_THEME

def main():
    pygame.init()

    screen = pygame.display.set_mode((800, 640))
    title_font = pygame.font.Font(None, 36)
    clock = pygame.time.Clock()

    manager = pygame_gui.UIManager((800, 640), MAIN_MENU_THEME)

    # Simulation state
    current_stack = 1
    current_block = 0
    k = 1

    box = pygame.Rect(0, 0, 3, 3)

    placed_blocks = []

    running = True

    last_move_time = 0
    move_delay = 100  # milliseconds
    play_flag = 1  # 1 for play, 0 for pause

    application_state = 0 # 0 = Main Menu, 1 = Grades K-2, 2 = Grades 3-5, 3 = Grades 6-8
    application_substate = 0 # 0 = first window, 1 = second window, 2 = third window

    # ----- BUTTONS -----
    main_menu_buttons = create_main_menu_buttons(manager)
    grade_template_buttons = create_grade_template_buttons(manager)
    sim_control_buttons = create_sim_control_buttons(manager)
    k_selector_buttons = create_k_selector_buttons(manager)

    for btn in grade_template_buttons.values():
        btn.hide()
    
    for btn in sim_control_buttons.values():
        btn.hide()
    
    for btn in k_selector_buttons.values():
        btn.hide()

    def enter_state(state, substate):
        if state == 0:
            for btn in grade_template_buttons.values():
                btn.hide()

            for btn in sim_control_buttons.values():
                btn.hide()
            
            for btn in k_selector_buttons.values():
                btn.hide()

            for btn in main_menu_buttons.values():
                btn.show()
        
        elif state == 1:
            for btn in main_menu_buttons.values():
                btn.hide()

            for btn in grade_template_buttons.values():
                btn.show()
            
            for btn in sim_control_buttons.values():
                btn.show()
            if substate == 2:
                grade_template_buttons["next"].hide()
                for btn in k_selector_buttons.values():
                    btn.show()
            else:
                for btn in k_selector_buttons.values():
                    btn.hide()

        elif state == 2:
            for btn in main_menu_buttons.values():
                btn.hide()

            for btn in grade_template_buttons.values():
                btn.show()

        elif state == 3:
            for btn in main_menu_buttons.values():
                btn.hide()

            for btn in grade_template_buttons.values():
                btn.show()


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
                    enter_state(application_state, application_substate)
                elif event.ui_element == main_menu_buttons["g68"]:
                    print("Grades 6-8 Selected!")
                    application_state = 3
                    enter_state(application_state, application_substate)
                elif event.ui_element == main_menu_buttons["exit"]:
                    pygame.quit()
                    sys.exit()
                
                # ----- NAVIGATION BUTTONS -----
                elif event.ui_element == grade_template_buttons["home"]:
                    application_state = 0
                    application_substate = 0
                    enter_state(application_state, application_substate)

                elif event.ui_element == grade_template_buttons["next"]:
                    application_substate += 1
                    print(application_substate)
                    enter_state(application_state, application_substate)
                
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

        manager.update(time_delta)

        current_time = pygame.time.get_ticks()

        # ----- MAIN MENU CODE START -----
        if application_state == 0:
            draw_main_menu(screen, title_font)
            manager.draw_ui(screen)
        # ----- MAIN MENU CODE END -----

        # ----- K-2 CODE START-----
        elif application_state == 1:
            draw_grade_template(screen, title_font)
            manager.draw_ui(screen)
            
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

            # DRAW
            draw_k2_display(screen, box, placed_blocks)
        # -------------------------


        # ----- 3-5 CODE -----
        elif application_state == 2:
            draw_grade_template(screen, title_font)
            manager.draw_ui(screen)
        # --------------------


        # ----- 6-8 CODE START -----
        elif application_state == 3:
            draw_grade_template(screen, title_font)
            manager.draw_ui(screen)
        # --------------------------

        pygame_widgets.update(events)
        pygame.display.flip()

    pygame.quit()

if __name__ == "__main__":
    main()
