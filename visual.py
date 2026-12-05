import pygame

def draw_main_menu(screen, font):
    screen.fill((255, 255, 255))
    title_text = font.render("Exploring Exponentials with Eddy", True, (0, 0, 0))

    screen.blit(title_text, (200, 50))
    
    pygame.display.flip()
    
class Button:
    def __init__(self, text, x, y, w, h, font, scale = 1.0):
        self.text_surface = font.render(text, True, (0,0,0))
        self.rect = pygame.Rect(x, y, w, h)
        self.text_rect = self.text_surface.get_rect(center=self.rect.center)

        self.pressed = False
    
    def draw(self, screen, color):
        pygame.draw.rect(screen, color, self.rect)
        screen.blit(self.text_surface, self.text_rect)

    def is_pressed(self):
        mouse_pos = pygame.mouse.get_pos()
        mouse_pressed = pygame.mouse.get_pressed()[0]

        if self.rect.collidepoint(mouse_pos):
            if mouse_pressed and not self.pressed:
                self.pressed = True
                return True
        
        if not mouse_pressed:
            self.pressed = False
        
        return False

def k2_State_set(application_state):
    application_state = 1
    return application_state

def say_hello(): print("Button pressed")