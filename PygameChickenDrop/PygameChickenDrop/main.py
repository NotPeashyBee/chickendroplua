import os
import sys
import random
import pygame
import traceback

pygame.init()

# --- Screen setup ---
width = 800
height = 600
size = (width, height)
black = (0, 0, 0)
screen = pygame.display.set_mode(size)
pygame.display.set_caption("Chicken Click Game")


# --- Safe image loading ---
def safe_load_image(path, fallback_size=(64, 64), color=(255, 255, 255)):
  try:
    if not os.path.isfile(path):
      raise FileNotFoundError(f"Missing {path}")
    img = pygame.image.load(path).convert_alpha()
    return img
  except:
    # fallback: draw a simple colored rectangle
    surf = pygame.Surface(fallback_size)
    surf.fill(color)
    return surf


chicken = safe_load_image("chicken.png", (64, 64), (255, 255, 0))
bomb = safe_load_image("bomb.png", (10, 10), (255, 0, 0))

# --- Game variables ---
iterator = 0
numofchickens = 5
startX = []
startY = []
speed = []

while iterator < numofchickens:
  startX.append(random.randint(0, width - chicken.get_width()))
  startY.append(0 - random.randint(chicken.get_height(),
                                   chicken.get_height() * 2))
  speed.append(0.5)
  iterator += 1

# Bomb setup
bombX = random.randint(50, width - 100)
bombY = random.randint(100, height - 150)
bomb_visible = True
bomb_timer = 0  # used for respawn

# Replay screen
replayscreen = False
bigfont = pygame.font.SysFont(None, 200)
playagaintext = bigfont.render("Play Again?", True, (0, 200, 0))
pax = width / 2 - playagaintext.get_rect().width / 2

smallfont = pygame.font.SysFont(None, 100)
yestext = smallfont.render("YES", True, (0, 200, 0))
yesx = width / 4 - yestext.get_rect().width / 2
notext = smallfont.render("NO", True, (0, 200, 0))
nox = width - width / 4 - yestext.get_rect().width / 2

gameover = False
clock = pygame.time.Clock()
FPS = 60

# --- Mouse click edge detection ---
mouse_was_down = False

try:
  while not gameover:
    for event in pygame.event.get():
      if event.type == pygame.QUIT:
        gameover = True

    mouse_is_down = pygame.mouse.get_pressed()[0]
    coords = pygame.mouse.get_pos()

    # --- Clicks ---
    if mouse_is_down and not mouse_was_down:
      if not replayscreen:
        # Click chickens
        iterator = 0
        while iterator < numofchickens:
          if (startX[iterator] <= coords[0] <=
              startX[iterator] + chicken.get_width() and startY[iterator] <=
              coords[1] <= startY[iterator] + chicken.get_height()):
            # reset chicken
            startX[iterator] = random.randint(0, width - chicken.get_width())
            startY[iterator] = 0 - random.randint(chicken.get_height(),
                                                  chicken.get_height() * 2)
            speed[iterator] = 0.5
            break
          iterator += 1

        # Click bomb
        if bomb_visible and (bombX <= coords[0] <= bombX + bomb.get_width() and
                             bombY <= coords[1] <= bombY + bomb.get_height()):
          # clear all chickens
          iterator = 0
          while iterator < numofchickens:
            startX[iterator] = random.randint(0, width - chicken.get_width())
            startY[iterator] = 0 - random.randint(chicken.get_height(),
                                                  chicken.get_height() * 2)
            speed[iterator] = 0.5
            iterator += 1
          bomb_visible = False
          bomb_timer = 0

      else:
        # Replay menu clicks
        if yesx < coords[0] < yesx + yestext.get_rect(
        ).width and 450 < coords[1] < 450 + yestext.get_rect().height:
          iterator = 0
          while iterator < numofchickens:
            startX[iterator] = random.randint(0, width - chicken.get_width())
            startY[iterator] = 0 - random.randint(chicken.get_height(),
                                                  chicken.get_height() * 2)
            speed[iterator] = 0.5
            iterator += 1
          replayscreen = False
          bomb_visible = True
          bombX = random.randint(50, width - 100)
          bombY = random.randint(100, height - 150)

        if nox < coords[0] < nox + notext.get_rect(
        ).width and 450 < coords[1] < 450 + notext.get_rect().height:
          gameover = True

    mouse_was_down = mouse_is_down

    # --- Update ---
    if not replayscreen:
      iterator = 0
      while iterator < numofchickens:
        if startY[iterator] + chicken.get_height() > height:
          replayscreen = True
          break
        startY[iterator] += speed[iterator]
        iterator += 1

      # Bomb respawn
      bomb_timer += 1
      if not bomb_visible and bomb_timer > 300:  # respawn ~5s
        bomb_visible = True
        bombX = random.randint(50, width - 100)
        bombY = random.randint(100, height - 150)
        bomb_timer = 0

    # --- Draw ---
    if not replayscreen:
      screen.fill(black)
      iterator = 0
      while iterator < numofchickens:
        screen.blit(chicken, (startX[iterator], startY[iterator]))
        iterator += 1
      if bomb_visible:
        screen.blit(bomb, (bombX, bombY))
    else:
      screen.fill((200, 0, 0))
      screen.blit(playagaintext, (pax, 150))
      screen.blit(yestext, (yesx, 450))
      screen.blit(notext, (nox, 450))

    pygame.display.flip()
    clock.tick(FPS)

except Exception:
  print("Unexpected error:")
  traceback.print_exc()
  pygame.time.delay(2000)

finally:
  pygame.quit()
  sys.exit()
