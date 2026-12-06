#importing necessary libraries to the program
import pygame
pygame.init()
pygame.mixer.init()
import random

#creating the dictionary of colors

COLORS = {
    "background": (230, 240, 220),
    "head": (0, 0, 0),
    "body": (30, 100, 40),
    "apple": (255, 0, 0),
    "trunk": (120, 75, 40),
    "text": (0, 0, 0),
    "button": (60, 130, 70),
    "button_text": (255, 255, 255),
    "canopy": (75, 150, 70),
}
#creating load_high_core function to load the score file
def load_high_score():
    try:
        with open("high_score.txt",'r') as file:
            return int(file.readline().strip()) 
    except (FileNotFoundError, ValueError):
        return 0

#creating save_high_score procedure to save the highest score from each game 
def save_high_score(high_score):
    with open("high_score.txt", 'w') as file:
        file.write(high_score)

class Button:
    def __init__(self, x, y, width, height, text):
        self.rect = pygame.Rect(x, y, width, height)
        self.text = text

    def draw(self, screen, font):
        pygame.draw.rect(screen, COLORS["button"], self.rect)

        text_image = font.render(self.text, True, COLORS["button_text"])
        text_rect = text_image.get_rect(center=self.rect.center)

        screen.blit(text_image, text_rect)

    def is_clicked(self, mouse_position):
        return self.rect.collidepoint(mouse_position)

#creating reset procedure that will simply reset all the required varaibles to initial state to  start the next game
def reset_game():
    global SNAKE_HEAD, APPLE, body
    global score, direction, next_direction
    global move_interval, last_move, game_state

    SNAKE_HEAD = pygame.Rect(100, 100, 30, 30)
    APPLE = pygame.Rect(250, 250, 10, 10)
    body = [pygame.Rect(70, 100, 30, 30)]

    score = 0
    direction = (1, 0)
    next_direction = direction
    move_interval = 200
    last_move = pygame.time.get_ticks()
    game_state = "playing"

#creating new_apple function to grow new apple as the snake eat it

def new_apple(apple, snake_head, body, trunk):
    while True:
        apple.x = random.randint(20, 750)
        apple.y = random.randint(20, 750)

        body_hits = False
        for segment in body:
            if apple.colliderect(segment):
                body_hits = True
                break

        head_hits = apple.colliderect(snake_head)
        trunk_hits = apple.colliderect(trunk)

        if not (body_hits or head_hits or trunk_hits):
            return
        
#creating a 800 * 800 game window
screen = pygame.display.set_mode((800, 800))

#setting title of the game
pygame.display.set_caption("Newton's Apple")
clock = pygame.time.Clock()

#creating snake's initial appearance
SNAKE_HEAD = pygame.Rect(100, 100, 30, 30) # x_position, y_position, height and width resp as parameters

#creating apple's initial appearence
APPLE_SIZE = 30
APPLE = pygame.Rect(250, 250, APPLE_SIZE, APPLE_SIZE) # x_position, y_position, height and width resp as parameters

apple_image = pygame.image.load("assets/image/apple.png").convert_alpha()
# Argument: relative path to the transparent apple PNG; convert_alpha keeps transparency.

apple_image = pygame.transform.smoothscale(apple_image, (APPLE_SIZE, APPLE_SIZE))
# Arguments: loaded apple image; APPLE.size makes the picture match the apple collision rectangle.

#creating tree trunck in the middle of the game screen
TRUNCK = pygame.Rect(350, 420, 100, 150)

#creating body segment to be added 
body_segment = pygame.Rect(70, 100, 30, 30) 

# creating the list of body segments
body = [body_segment]

#initilisations
speed = 30
direction = (1, 0)
next_direction = direction
running = True
score = 0

#time in miliseconds for a step
move_interval = 200

last_move = pygame.time.get_ticks()

#initialising pygame font
score_font = pygame.font.Font(None, 32) 
title_font = pygame.font.Font(None, 72)
message_font = pygame.font.Font(None, 32)

#getting high_score from the file 
high_score = load_high_score()

#making game states
game_state = "start"

#restart button
restart_button = Button(275, 450, 250, 60, "Restart")

apple_eat_sound = pygame.mixer.Sound("assets/sound/apple_eat.ogg")

button_click_sound = pygame.mixer.Sound("assets/sound/click.ogg")

collide_sound = pygame.mixer.Sound("assets/sound/collide.ogg")

while running:
    
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
            
        #detecting if the event came from the user is of type keyboard input or not
        elif event.type == pygame.KEYDOWN:
            #confirming if the key pressed by the user is enter/return key when the game state is start
            if (event.key == pygame.K_RETURN and game_state == "start"):
                button_click_sound.play()
                game_state = "playing"
                
            elif (game_state == "playing"):
                if event.key == pygame.K_RIGHT:
                    next_direction = (1, 0)
                elif event.key == pygame.K_LEFT:
                    next_direction = (-1, 0)
                elif event.key == pygame.K_UP:
                    next_direction = (0, -1)
                elif event.key == pygame.K_DOWN:
                    next_direction = (0, 1)
        elif event.type == pygame.MOUSEBUTTONDOWN:
            if game_state == "game_over" and event.button == 1 and restart_button.is_clicked(event.pos):
                button_click_sound.play()
                reset_game()
        
    if game_state == "playing":
        #updating sanke's position
        now = pygame.time.get_ticks()
        
        if now - last_move >= move_interval:
            
            # making copy of the snake head and placing it in the correct position of the list
            old_snake_head = SNAKE_HEAD.copy()
            body.insert(0, old_snake_head)
            
            #controlling instant turning of the snake --> when moving left, instant right turning is blocked
            opposite = (-direction[0], -direction[1])
            if next_direction != opposite:
                direction = next_direction
                
            # snake's movement
            SNAKE_HEAD.x += direction[0] * speed
            SNAKE_HEAD.y += direction[1] * speed
            
            # list element handling if there is no collision between snake and the apple
            if not SNAKE_HEAD.colliderect(APPLE):
                body.pop()
                
            last_move = now
            
        #detecting whether the snake has hit the walls
        if SNAKE_HEAD.left <= 0 or SNAKE_HEAD.right >= 800 or SNAKE_HEAD.top <= 0 or SNAKE_HEAD.bottom >= 800:
            print("The snake hits the wall. Game over!")
            game_state = "game_over"
            collide_sound.play()
            
        #detecting collision between snake and apple, and changing apple's position once it is eaten by sanke
        if SNAKE_HEAD.colliderect(APPLE):
            score += 1
            apple_eat_sound.play()
            print("Apple is eaten!")
            
            #apple does not appear beneath snake or trunck right after being eaten
            new_apple(APPLE, SNAKE_HEAD, body, TRUNCK)

        #detecting the collision between the snake's head and the body itself
        #detecting the collision between the trunck and the snake
        for segment in body:
            if SNAKE_HEAD.colliderect(segment) or SNAKE_HEAD.colliderect(TRUNCK) or segment.colliderect(TRUNCK):
                game_state = "game_over"
                collide_sound.play()
                break
              
    #background of the screen                
    screen.fill(COLORS['background'])
    
    #creating screen start messages
    if game_state == "start":
        title_text = title_font.render("Newton's Apple", True, (60, 100, 50))
        start_text = message_font.render("Press Enter to Start", True, (0, 0, 0))
        screen.blit(title_text, (220, 280))
        screen.blit(start_text, (260, 380))
        controls_text = message_font.render("Use Arrow Keys to Move", True, COLORS["text"])
        screen.blit(controls_text, (255, 430))

    elif game_state == "playing":
        
        pygame.draw.circle(screen, COLORS["canopy"], (400, 300), 130)

        pygame.draw.circle(screen, COLORS["canopy"], (250, 360), 100)

        pygame.draw.circle(screen, COLORS["canopy"], (550, 360), 100)
     
        #drawing snake using SNAKE_HEAD with color code 0, 0, 0
        pygame.draw.rect(screen, COLORS['head'], SNAKE_HEAD)
        
        #drawing apple using APPLE with color code 255, 0 , 0
        #pygame.draw.rect(screen, COLORS['apple'], APPLE)
        screen.blit(apple_image, APPLE)
# Arguments: apple image; APPLE gives the on-screen position.
        
        #drawing body segment using body_segment with color code 255, 0 , 0
        for segment in body:
            pygame.draw.rect(screen, COLORS['body'], segment)
        
        #drawing tree trunck in the middle of the display
        pygame.draw.rect(screen, COLORS['trunk'], TRUNCK)
            
        #rendering the score of the player
        score_text = score_font.render(f"Score: {score}", True, (0, 0, 0))
        
        #positioning the score_text in the screen
        screen.blit(score_text, (15, 15))
        
        #rendering the highscore from text file
        high_score_text = score_font.render(f"High Score: {high_score}", True, (0, 0, 0))

        #positioning the high score text in the screen
        screen.blit(high_score_text, (15, 50))
        
    
    elif game_state == "game_over":
        game_over_text = title_font.render("Game Over", True, COLORS['text'])
       
        score_text = message_font.render(f"Your Score: {score}", True, COLORS['text'])

        screen.blit(game_over_text, (250, 260))

        screen.blit(score_text, (320, 370))
        
        restart_button.draw(screen, message_font)

    pygame.display.flip()
    clock.tick(60)

    #checking whether the current score is greater than previous high_socore
    high_score = load_high_score()
    if score > high_score and game_state == "game_over":
        high_score = score
        save_high_score(str(score))
    
pygame.quit()