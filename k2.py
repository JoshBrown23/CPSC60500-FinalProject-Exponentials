import pygame

LINE_COLOR = (230, 230, 230)

def update_k2_initial_sim(current_stack, current_block, box, placed_blocks, last_move_time, move_delay, current_time, play_flag):
    if current_stack <= 10 and play_flag == 1:

        if current_block == 0:
            # Move to next stack position
            box.x = 125 + current_stack * 15
            box.y = 390

            current_block = 1

        else:
            # Save current block
            placed_blocks.append(
                pygame.Rect(box.x, box.y, box.width, box.height)
            )

            # Move upward for next block
            box.y -= 4
            current_block += 1

            # Finished current stack?
            if current_block > current_stack:
                current_stack += 1
                current_block = 0

    last_move_time = current_time
    return current_stack, current_block, placed_blocks, last_move_time

def update_k2_linear_sim(current_stack, current_block, box, placed_blocks, last_move_time, move_delay, current_time, play_flag, k):
    if current_stack <= 10 and play_flag == 1:
        if current_block == 0:
            # Move to next stack position
            box.x = 125 + current_stack * 15
            box.y = 390

            current_block = 1

        else:
            # Save current block
            placed_blocks.append(
                pygame.Rect(box.x, box.y, box.width, box.height)
            )

            # Move upward for next block
            box.y -= 4
            current_block += 1

            # Finished current stack?
            if current_stack * k < current_block:
                current_stack += 1
                current_block = 0
        
    last_move_time = current_time
    return current_stack, current_block, placed_blocks, last_move_time

def draw_k2_display(screen, box, placed_blocks):

    floor = pygame.Rect(125, 400, 165, 5)
    wall = pygame.Rect(125, 30, 5, 370)

    pygame.draw.rect(screen, LINE_COLOR, floor)
    pygame.draw.rect(screen, LINE_COLOR, wall)
    display_stack_height(screen)
    display_stack_numbers(screen)

    for block in placed_blocks:
        pygame.draw.rect(screen, (255, 0, 0), block)

    pygame.display.flip()

def reset_k2_sim(current_stack, current_block, box, placed_blocks):
    current_stack = 1
    current_block = 0
    box.x = 125
    box.y = 390
    placed_blocks.clear()
    return current_stack, current_block, box, placed_blocks

def display_stack_numbers(screen):
    font = pygame.font.Font(None, 15)
    for i in range(1, 11):
        text = font.render(str(i), True, LINE_COLOR)
        screen.blit(text, (125 + (i * 15), 410)) 
    return True

def display_stack_height(screen):
    font = pygame.font.Font(None, 15)
    for i in range(1, 19):
        text = font.render(str(i * 5), True, LINE_COLOR)
        screen.blit(text, (110, 390 - (i * 20)))
    return True