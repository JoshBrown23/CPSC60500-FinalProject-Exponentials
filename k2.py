import pygame

def update_k2_initial_sim(current_stack, current_block, box, placed_blocks, last_move_time, move_delay, current_time, play_flag):
    if current_stack <= 10 and play_flag == 1:

        if current_block == 0:
            # Move to next stack position
            box.x = 50 + current_stack * 15
            box.y = 455

            current_block = 1

        else:
            # Save current block
            placed_blocks.append(
                pygame.Rect(box.x, box.y, box.width, box.height)
            )

            # Move upward for next block
            box.y -= 5
            current_block += 1

            # Finished current stack?
            if current_block > current_stack:
                current_stack += 1
                current_block = 0

    last_move_time = current_time
    return current_stack, current_block, placed_blocks, last_move_time

def draw_k2_initial_display(screen, box, placed_blocks):
    screen.fill((255, 255, 255))

    floor = pygame.Rect(0, 460, 640, 5)
    wall = pygame.Rect(40, 0, 5, 480)

    pygame.draw.rect(screen, (0, 0, 0), floor)
    pygame.draw.rect(screen, (0, 0, 0), wall)
    display_stack_height(screen)
    display_stack_numbers(screen)

    for block in placed_blocks:
        pygame.draw.rect(screen, (255, 0, 0), block)

    pygame.display.flip()

def reset_k2_initial_sim(current_stack, current_block, box, placed_blocks):
    current_stack = 1
    current_block = 0
    box.x = 65
    box.y = 455
    placed_blocks.clear()
    return current_stack, current_block, box, placed_blocks

def display_stack_numbers(screen):
    font = pygame.font.Font(None, 15)
    for i in range(1, 11):
        text = font.render(str(i), True, (0, 0, 0))
        screen.blit(text, (50 + (i * 15), 470)) 
    return True

def display_stack_height(screen):
    font = pygame.font.Font(None, 15)
    for i in range(1, 5):
        text = font.render(str(i * 5), True, (0,0,0,))
        screen.blit(text, (30, 430 - (i * 65))) 
    return True