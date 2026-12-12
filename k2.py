import pygame
from audio import get_audio_question, create_speech_engine
from visual import BACKGROUND, LINE_COLOR
import threading

# Advance the intro simulation one step: build stacks of 1, 2, 3, ... blocks (k = 1)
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

# Advance the simulation one step using the chosen k (each stack holds k * stack_number blocks)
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

# Draw the whole K-2 scene: axes, labels, robot, placed blocks, and the current substate's extras
def draw_k2_display(screen, box, robot, placed_blocks, application_substate, question_number, selected_answer_flag, correct_answer, current_stack):

    floor = pygame.Rect(125, 400, 165, 5)
    wall = pygame.Rect(125, 30, 5, 370)

    pygame.draw.rect(screen, LINE_COLOR, floor)
    pygame.draw.rect(screen, LINE_COLOR, wall)
    display_stack_height(screen)
    display_stack_numbers(screen)
    display_robot_eddy(screen, robot, current_stack)
    display_k2_title(screen, application_substate)
    display_k2_instructions(screen, application_substate)

    for block in placed_blocks:
        pygame.draw.rect(screen, (255, 0, 0), block)

    if application_substate == 2:
        display_k_selector_label(screen)
    
    elif application_substate == 3:
        display_k2_question(screen, question_number)
        display_linear_growth_equation(screen)

        if selected_answer_flag == 1:
            display_k2_answer_response(screen, correct_answer)

    

# Reset the simulation back to stack 1 with no blocks placed
def reset_k2_sim(current_stack, current_block, box, placed_blocks):
    current_stack = 1
    current_block = 0
    box.x = 125
    box.y = 390
    placed_blocks.clear()
    return current_stack, current_block, box, placed_blocks

# Draw the stack numbers 1-10 along the bottom (x-axis)
def display_stack_numbers(screen):
    font = pygame.font.Font(None, 15)
    for i in range(1, 11):
        text = font.render(str(i), True, LINE_COLOR)
        screen.blit(text, (125 + (i * 15), 410)) 
    return True

# Draw the block-count labels (5, 10, 15, ...) along the left wall (y-axis)
def display_stack_height(screen):
    font = pygame.font.Font(None, 15)
    for i in range(1, 19):
        text = font.render(str(i * 5), True, LINE_COLOR)
        screen.blit(text, (110, 390 - (i * 20)))
    return True

# Draw the current quiz question text in the question box
def display_k2_question(screen, question_number):
    font = pygame.font.Font(None, 20)
    question = get_audio_question(question_number)
    text_surface = font.render(str(question), True, LINE_COLOR)
    rect = pygame.Rect(125, 455, 250, 150)
    text_rect = text_surface.get_rect(center=rect.center)
    pygame.draw.rect(screen, BACKGROUND, rect)
    screen.blit(text_surface, text_rect)

# Speak the current question out loud (runs on a background thread)
def read_k2_question(question_number):
    engine = create_speech_engine()
    question = get_audio_question(question_number)
    engine.say(question)
    engine.runAndWait()

# Return the four answer choices for the given question; answer 3 is always correct
def get_k2_question_answers(question_number, k):
    # i = 2 will always have the correct answer (answer 3)
    answers = []
    if question_number == 0:
        answers =["Same", "No", "Yes", ""]
        return answers
    
    elif question_number == 1:
        nums = [(k*11)-1, (k*11)+2 , k * 11, (k*11)+3]
        for x in nums:
            answers.append(str(x))
        return answers

    elif question_number == 2:
        answers = ["Smaller", "Same", "Bigger", ""]
        return answers

# Show "Correct" or "try again" feedback after an answer is picked
def display_k2_answer_response(screen, correct_answer):
    font = pygame.font.Font(None, 15)
    
    if correct_answer:
        text_surface = font.render("Correct, great work!", True, LINE_COLOR)
    
    else:
        text_surface = font.render("Not quite, try again", True, LINE_COLOR)

    rect = pygame.Rect(125, 550, 250, 50)
    text_rect = text_surface.get_rect(center=rect.center)
    pygame.draw.rect(screen, BACKGROUND, rect)
    screen.blit(text_surface, text_rect)

# Draw Eddy the robot next to the stack currently being built
def display_robot_eddy(screen, robot, current_stack):
    scaled_robot = pygame.transform.scale(robot, (50, 50))
    robot_x = 123 + current_stack * 15
    robot_y = 350
    screen.blit(scaled_robot, (robot_x, robot_y))

# Draw the screen title matching the current K-2 substate
def display_k2_title(screen, application_substate):
    font = pygame.font.Font(None, 25)

    if application_substate == 1:
        text_surface = font.render("K-2: Introduction to Linear Growth", True, LINE_COLOR)

    if application_substate == 2:
        text_surface = font.render("K-2: Experimenting with Linear Growth", True, LINE_COLOR)
    
    if application_substate == 3:
        text_surface = font.render("K-2: Linear Growth Quiz", True, LINE_COLOR)

    rect = pygame.Rect(400, 50, 250, 50)
    text_rect = text_surface.get_rect(center=rect.center)
    pygame.draw.rect(screen, BACKGROUND, rect)
    screen.blit(text_surface, text_rect)

# Draw the "K =" label next to the k selector buttons
def display_k_selector_label(screen):
    font = pygame.font.Font(None, 15)
    text_surface = font.render("K =", True, LINE_COLOR)
    rect = pygame.Rect(400, 200, 50, 50)
    text_rect = text_surface.get_rect(center=rect.center)
    pygame.draw.rect(screen, BACKGROUND, rect)
    screen.blit(text_surface, text_rect)

# Draw the instruction text for the current K-2 substate
def display_k2_instructions(screen, application_substate):
    font = pygame.font.Font(None, 20)

    if application_substate == 1:
        text_surface = font.render("The equation y = k * x is a representation of linear growth!\nIn this simulation, k = 1, while x increases by 1 for each stack.\nNotice how each stack of blocks only grows by 1 each time.", True, LINE_COLOR)
    
    elif application_substate == 2:
        text_surface = font.render("As you may have noticed from the previous simulation,\nlinear growth means the number of blocks increases at a constant rate.\nTry changing the value of k to see how the number of blocks in each stack grows!", True, LINE_COLOR)
    
    else:
        text_surface = font.render("", True, LINE_COLOR)

    rect = pygame.Rect(374, 510, 50, 50)
    pygame.draw.rect(screen, BACKGROUND, rect)
    text_rect = text_surface.get_rect(center=rect.center)
    screen.blit(text_surface, text_rect)

# Draw the y = k * x reminder shown on the quiz screen
def display_linear_growth_equation(screen):
    font = pygame.font.Font(None, 20)
    text_surface = font.render("Remember that linear growth is:\ny = k * x", True, LINE_COLOR)
    rect = pygame.Rect(500, 200, 50, 50)
    pygame.draw.rect(screen, BACKGROUND, rect)
    text_rect = text_surface.get_rect(center=rect.center)
    screen.blit(text_surface, text_rect)