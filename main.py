import sys
import pygame
import pygame_widgets

from k2 import update_k2_initial_sim, draw_k2_initial_display, reset_k2_initial_sim
from audio import engine, question_1, question_2, question_3
from visual import draw_main_menu, Button

def main():
    pygame.init()

    screen = pygame.display.set_mode((800, 640))
    font = pygame.font.Font(None, 36)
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

    k2_button = Button("Grades K-2", 200, 75, 50, 30, font)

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

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_k:
                    print("K-2 selected!")
                    application_state = 1
            
            if k2_button.is_pressed():
                print("Button pressed")
                application_state = 1
            
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_m:
                    print("Main Menu")
                    application_state = 0

        current_time = pygame.time.get_ticks()

        # ----- MAIN MENU CODE START -----
        if application_state == 0:
            draw_main_menu(screen, font)
            k2_button.draw(screen)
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