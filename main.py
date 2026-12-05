import sys
import pygame
import pygame_gui
import pygame_widgets

from k2 import update_k2_initial_sim, draw_k2_initial_display, reset_k2_initial_sim
from audio import engine, question_1, question_2, question_3
from visual import draw_main_menu, create_main_menu_buttons, MAIN_MENU_THEME

def main():
    pygame.init()

    screen = pygame.display.set_mode((800, 640))
    title_font = pygame.font.Font(None, 36)
    clock = pygame.time.Clock()

    manager = pygame_gui.UIManager((800, 640), MAIN_MENU_THEME)

    # Simulation state
    current_stack = 1
    current_block = 0

    box = pygame.Rect(65, 455, 3, 3)

    placed_blocks = []

    running = True

    last_move_time = 0
    move_delay = 100  # milliseconds
    play_flag = 1  # 1 for play, 0 for pause

    application_state = 0 # 0 = Main Menu, 1 = Grades K-2, 2 = Grades 3-5, 3 = Grades 6-8

    # ----- BUTTONS -----
    buttons = create_main_menu_buttons(manager)

    def enter_state(state):
        for btn in buttons.values():
            btn.show() if state == 0 else btn.hide()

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

            # MAIN MENU BUTTONS
            if event.type == pygame_gui.UI_BUTTON_PRESSED:
                if event.ui_element == buttons["k2"]:
                    print("Grades K-2 Selected!")
                    application_state = 1
                    enter_state(application_state)
                elif event.ui_element == buttons["g35"]:
                    print("Grades 3-5 Selected!")
                    application_state = 2
                    enter_state(application_state)
                elif event.ui_element == buttons["g68"]:
                    print("Grades 6-8 Selected!")
                    application_state = 3
                    enter_state(application_state)
                elif event.ui_element == buttons["exit"]:
                    pygame.quit()
                    sys.exit()

            # SIMULATION PAUSE/PLAY
            if event.type == pygame.MOUSEBUTTONDOWN and application_state == 1:
                play_flag = 1 - play_flag  # Toggle play/pause
                if play_flag == 1:
                    print("Simulation unpaused!")
                else:
                    print("Simulation paused!")

            # SIMULATION RESET
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE:
                    print("Simulation reset!")
                    current_stack, current_block, box, placed_blocks = reset_k2_initial_sim(
                        current_stack, current_block, box, placed_blocks
                    )
                    play_flag = 1  # Resume simulation after reset

                if event.key == pygame.K_m:
                    print("Main Menu")
                    application_state = 0
                    enter_state(application_state)

        manager.update(time_delta)

        current_time = pygame.time.get_ticks()

        # ----- MAIN MENU CODE START -----
        if application_state == 0:
            draw_main_menu(screen, title_font)
            manager.draw_ui(screen)
        # ----- MAIN MENU CODE END -----

        # ----- K-2 CODE START-----
        elif application_state == 1:

            # Advance simulation every 100ms
            if current_time - last_move_time >= move_delay:
                current_stack, current_block, placed_blocks, last_move_time = update_k2_initial_sim(
                    current_stack, current_block, box, placed_blocks, last_move_time, move_delay, current_time, play_flag
                    )

            # DRAW
            draw_k2_initial_display(screen, box, placed_blocks)

        # ----- K-2 CODE END -----

        pygame_widgets.update(events)
        pygame.display.flip()

    pygame.quit()

if __name__ == "__main__":
    main()
