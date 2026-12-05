import sys
import pygame
import pygame_widgets

from k2 import update_k2_initial_sim, draw_k2_initial_display, reset_k2_initial_sim
from audio import engine, question_1, question_2, question_3
from visual import draw_main_menu, Button

def main():
    pygame.init()

    screen = pygame.display.set_mode((800, 640))
    title_font = pygame.font.Font(None, 36)
    button_font = pygame.font.Font(None, 18)
    clock = pygame.time.Clock()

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
    gk2_button = Button("Grades K-2", 250, 200, 75, 55, button_font)
    g35_button = Button("Grades 3-5", 350, 200, 75, 55, button_font)
    g68_button = Button("Grades 6-8", 450, 200, 75, 55, button_font)
    exit_button = Button("Exit", 675, 575, 75, 55, button_font)

    while running:

        # Handle events
        events = pygame.event.get()
        for event in events:
            if event.type == pygame.QUIT:
                running = False
                pygame.quit()
                sys.exit()
            
            # SIMULATION PAUSE/PLAY
            if event.type == pygame.MOUSEBUTTONDOWN:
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
            
            if gk2_button.is_pressed():
                print("Grades K-2 Selected!")
                application_state = 1

            if g35_button.is_pressed():
                print("Grades 3-5 Selected!")
                application_state = 2

            if g68_button.is_pressed():
                print("Grades 6-8 Selected!")
                application_state = 3

            if exit_button.is_pressed():
                pygame.quit()
                sys.exit()
            
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_m:
                    print("Main Menu")
                    application_state = 0

        current_time = pygame.time.get_ticks()

        # ----- MAIN MENU CODE START -----
        if application_state == 0:
            draw_main_menu(screen, title_font)
            gk2_button.draw(screen, (255, 0, 0))
            g35_button.draw(screen, (0, 255, 0))
            g68_button.draw(screen, (0, 0, 255))
            exit_button.draw(screen, (255, 255, 255))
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
        pygame.display.update()
        clock.tick(60)

    pygame.quit()

if __name__ == "__main__":
    main()