"""The Great Biology Key Quest: a playful dichotomous-key game."""

import random
from pathlib import Path

import pygame


WIDTH, HEIGHT = 1000, 700
FPS = 60

CREAM = (255, 249, 232)
INK = (38, 48, 77)
PURPLE = (113, 82, 190)
PURPLE_DARK = (82, 56, 151)
PINK = (246, 112, 145)
BLUE = (83, 171, 224)
YELLOW = (255, 205, 87)
GREEN = (83, 181, 132)
WHITE = (255, 255, 255)
PALE_BLUE = (226, 242, 255)
PALE_PINK = (255, 232, 237)
PALE_GREEN = (224, 248, 232)
PALE_YELLOW = (255, 244, 204)

# Each answer either identifies an animal or points to the next clue.
KEY = {
    "feathers": {
        "question": "Does it have feathers?",
        "yes": "flight",
        "no": "fur_and_wings",
    },
    "flight": {
        "question": "Can it fly?",
        "yes": "eagle",
        "no": "penguin",
    },
    "fur_and_wings": {
        "question": "Does it have fur and wings?",
        "yes": "bat",
        "no": "moist_skin",
    },
    "moist_skin": {
        "question": "Does it have moist skin and live both on land and in water?",
        "yes": "frog",
        "no": "dolphin",
    },
}

ANIMAL_NOTES = {
    "eagle": "An eagle is a feathered bird that can fly.",
    "penguin": "A penguin is a feathered bird that cannot fly.",
    "bat": "A bat is a furry mammal with wings that can fly.",
    "dolphin": "A dolphin is a smooth-skinned mammal that swims in water.",
    "frog": "A frog has moist skin and can live on land and in water.",
}


def draw_text(surface, text, font, color, position, center=False):
    """Draw text at a top-left position, or centered on the given position."""
    image = font.render(text, True, color)
    rect = image.get_rect()
    if center:
        rect.center = position
    else:
        rect.topleft = position
    surface.blit(image, rect)
    return rect


def draw_wrapped_text(surface, text, font, color, rect, line_gap=8):
    """Word-wrap text into a rectangle and return the next available y position."""
    words = text.split()
    lines = []
    current_line = ""
    for word in words:
        candidate = f"{current_line} {word}".strip()
        if current_line and font.size(candidate)[0] > rect.width:
            lines.append(current_line)
            current_line = word
        else:
            current_line = candidate
    if current_line:
        lines.append(current_line)

    y = rect.top
    for line in lines:
        draw_text(surface, line, font, color, (rect.left, y))
        y += font.get_linesize() + line_gap
    return y


def draw_button(surface, rect, label, font, color, mouse_position):
    """Draw a rounded button with a small hover highlight."""
    hovered = rect.collidepoint(mouse_position)
    fill = tuple(min(channel + 14, 255) for channel in color) if hovered else color
    pygame.draw.rect(surface, fill, rect, border_radius=18)
    pygame.draw.rect(surface, WHITE, rect, width=3, border_radius=18)
    draw_text(surface, label, font, WHITE, rect.center, center=True)


def make_confetti():
    colors = [PINK, BLUE, YELLOW, GREEN, PURPLE, (255, 153, 66)]
    return [
        [
            random.randrange(WIDTH),
            random.randrange(-HEIGHT, HEIGHT),
            random.uniform(1.5, 4.0),
            random.choice(colors),
            random.randrange(6, 12),
        ]
        for _ in range(110)
    ]


class BiologyKeyQuest:
    """Own the game screens, mystery target, and drag-and-drop interaction."""

    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption("The Great Biology Key Quest")
        self.clock = pygame.time.Clock()

        self.title_font = pygame.font.Font(None, 64)
        self.heading_font = pygame.font.Font(None, 46)
        self.body_font = pygame.font.Font(None, 31)
        self.small_font = pygame.font.Font(None, 24)
        self.button_font = pygame.font.Font(None, 32)
        self.big_button_font = pygame.font.Font(None, 38)

        self.screen_name = "home"
        self.node = "feathers"
        self.animal = None
        self.feedback = ""
        self.feedback_until = 0
        self.dragging = None
        self.drag_offset = (0, 0)
        self.answer_rects = {}
        self.confetti = make_confetti()
        self.load_music()
        self.reset_answer_blocks()

    @staticmethod
    def load_music():
        """Start a local optional soundtrack, leaving the game playable without one."""
        for filename in ("funky_music.ogg", "funky_music.mp3", "funky_music.wav"):
            path = Path(__file__).resolve().parent / filename
            if not path.is_file():
                continue
            try:
                pygame.mixer.init()
                pygame.mixer.music.load(str(path))
                pygame.mixer.music.set_volume(0.35)
                pygame.mixer.music.play(-1)
                return True
            except pygame.error as error:
                print(f"Optional music could not be played: {error}")
                return False
        return False

    def start_game(self):
        self.node = "feathers"
        self.animal = random.choice(tuple(ANIMAL_NOTES))
        self.feedback = ""
        self.dragging = None
        self.reset_answer_blocks()
        self.screen_name = "game"

    def reset_answer_blocks(self):
        self.answer_rects = {
            "yes": pygame.Rect(245, 565, 190, 78),
            "no": pygame.Rect(565, 565, 190, 78),
            "drop": pygame.Rect(345, 438, 310, 95),
        }

    def answer(self, choice):
        destination = KEY[self.node][choice]
        if destination in ANIMAL_NOTES:
            self.feedback = ""
            self.screen_name = "won"
            self.confetti = make_confetti()
            return
        self.node = destination
        self.feedback = ""

    @staticmethod
    def subtree_contains(node, animal):
        for choice in ("yes", "no"):
            destination = KEY[node][choice]
            if destination == animal:
                return True
            if destination in KEY and BiologyKeyQuest.subtree_contains(destination, animal):
                return True
        return False

    def check_answer(self, choice):
        """Advance on a correct answer or keep the current clue available to retry."""
        correct_choice = next(
            route
            for route in ("yes", "no")
            if KEY[self.node][route] == self.animal
            or (
                KEY[self.node][route] in KEY
                and self.subtree_contains(KEY[self.node][route], self.animal)
            )
        )
        if choice == correct_choice:
            self.answer(choice)
        else:
            self.feedback = "Try again!"
            self.feedback_until = pygame.time.get_ticks() + 1800

    def draw_background(self):
        self.screen.fill(CREAM)
        pygame.draw.circle(self.screen, PALE_YELLOW, (80, 85), 38)
        pygame.draw.circle(self.screen, PALE_BLUE, (930, 110), 52)
        pygame.draw.circle(self.screen, PALE_PINK, (925, 625), 42)
        pygame.draw.circle(self.screen, PALE_GREEN, (64, 620), 28)

    def draw_home(self, mouse_position):
        self.draw_background()
        pygame.draw.rect(self.screen, WHITE, (95, 92, 810, 516), border_radius=35)
        pygame.draw.rect(self.screen, PURPLE, (95, 92, 810, 516), width=5, border_radius=35)
        draw_text(self.screen, "THE GREAT", self.heading_font, PURPLE, (WIDTH // 2, 180), center=True)
        draw_text(
            self.screen,
            "BIOLOGY KEY QUEST",
            self.title_font,
            INK,
            (WIDTH // 2, 242),
            center=True,
        )
        draw_text(
            self.screen,
            "Follow the clues. Meet the animals!",
            self.body_font,
            INK,
            (WIDTH // 2, 304),
            center=True,
        )

        start_rect = pygame.Rect(300, 382, 400, 72)
        how_rect = pygame.Rect(300, 474, 400, 72)
        draw_button(self.screen, start_rect, "START", self.big_button_font, GREEN, mouse_position)
        draw_button(self.screen, how_rect, "HOW TO PLAY", self.button_font, BLUE, mouse_position)
        self.home_buttons = {"start": start_rect, "how": how_rect}

    def draw_how_to_play(self, mouse_position):
        self.draw_background()
        panel = pygame.Rect(115, 82, 770, 536)
        pygame.draw.rect(self.screen, WHITE, panel, border_radius=32)
        pygame.draw.rect(self.screen, BLUE, panel, width=5, border_radius=32)
        draw_text(self.screen, "HOW TO PLAY", self.heading_font, PURPLE, (WIDTH // 2, 145), center=True)

        instructions = [
            "A dichotomous key uses two-choice questions to identify living things.",
            "Read each clue and decide whether the answer is YES or NO.",
            "Drag YES or NO into the answer box to follow the clue.",
            "If your answer is wrong, you will see “Try again!” and can retry.",
            "Keep following the key to reveal which animal you found!",
        ]
        y = 215
        for number, instruction in enumerate(instructions, start=1):
            pygame.draw.circle(self.screen, YELLOW, (166, y + 13), 17)
            draw_text(self.screen, str(number), self.small_font, INK, (166, y + 13), center=True)
            y = draw_wrapped_text(
                self.screen,
                instruction,
                self.body_font,
                INK,
                pygame.Rect(198, y - 2, 625, 72),
                line_gap=4,
            ) + 15

        back_rect = pygame.Rect(350, 538, 300, 58)
        draw_button(self.screen, back_rect, "BACK HOME", self.button_font, PURPLE, mouse_position)
        self.how_buttons = {"home": back_rect}

    def draw_mystery_animal(self, center):
        """Draw a small, name-free picture with the features used by the key."""
        x, y = center
        if self.animal == "eagle":
            pygame.draw.polygon(self.screen, (133, 86, 54), [(x - 12, y - 5), (x - 94, y - 49), (x - 62, y + 6), (x - 32, y + 20)])
            pygame.draw.polygon(self.screen, (133, 86, 54), [(x + 8, y - 9), (x + 86, y - 47), (x + 56, y + 9), (x + 26, y + 20)])
            pygame.draw.ellipse(self.screen, (133, 86, 54), (x - 39, y - 23, 78, 55))
            pygame.draw.circle(self.screen, (245, 231, 199), (x + 27, y - 22), 24)
            pygame.draw.polygon(self.screen, YELLOW, [(x + 43, y - 23), (x + 70, y - 14), (x + 44, y - 7)])
            pygame.draw.line(self.screen, YELLOW, (x - 10, y + 27), (x - 10, y + 45), 5)
            pygame.draw.line(self.screen, YELLOW, (x + 10, y + 27), (x + 10, y + 45), 5)
        elif self.animal == "penguin":
            pygame.draw.ellipse(self.screen, INK, (x - 40, y - 55, 80, 112))
            pygame.draw.ellipse(self.screen, WHITE, (x - 27, y - 13, 54, 65))
            pygame.draw.ellipse(self.screen, INK, (x - 26, y - 76, 52, 48))
            pygame.draw.polygon(self.screen, YELLOW, [(x + 5, y - 52), (x + 33, y - 44), (x + 5, y - 37)])
            pygame.draw.ellipse(self.screen, YELLOW, (x - 38, y + 45, 37, 13))
            pygame.draw.ellipse(self.screen, YELLOW, (x + 1, y + 45, 37, 13))
            pygame.draw.ellipse(self.screen, INK, (x - 60, y - 12, 30, 66))
            pygame.draw.ellipse(self.screen, INK, (x + 30, y - 12, 30, 66))
        elif self.animal == "bat":
            wing = (106, 75, 160)
            pygame.draw.polygon(self.screen, wing, [(x - 15, y - 5), (x - 100, y - 52), (x - 77, y + 27), (x - 48, y + 6), (x - 32, y + 37), (x - 11, y + 18)])
            pygame.draw.polygon(self.screen, wing, [(x + 15, y - 5), (x + 100, y - 52), (x + 77, y + 27), (x + 48, y + 6), (x + 32, y + 37), (x + 11, y + 18)])
            pygame.draw.ellipse(self.screen, INK, (x - 25, y - 31, 50, 67))
            pygame.draw.polygon(self.screen, INK, [(x - 20, y - 20), (x - 28, y - 64), (x - 2, y - 31)])
            pygame.draw.polygon(self.screen, INK, [(x + 20, y - 20), (x + 28, y - 64), (x + 2, y - 31)])
            pygame.draw.circle(self.screen, PINK, (x - 10, y - 8), 3)
            pygame.draw.circle(self.screen, PINK, (x + 10, y - 8), 3)
        elif self.animal == "dolphin":
            blue = (70, 155, 207)
            pygame.draw.polygon(self.screen, blue, [(x - 93, y + 6), (x - 56, y - 25), (x + 37, y - 23), (x + 79, y - 4), (x + 48, y + 23), (x - 43, y + 31)])
            pygame.draw.polygon(self.screen, blue, [(x + 66, y - 3), (x + 99, y - 30), (x + 91, y + 1), (x + 105, y + 22), (x + 70, y + 15)])
            pygame.draw.polygon(self.screen, (47, 126, 177), [(x - 9, y - 17), (x + 13, y - 51), (x + 28, y - 14)])
            pygame.draw.polygon(self.screen, (47, 126, 177), [(x - 9, y + 21), (x + 8, y + 51), (x + 25, y + 22)])
            pygame.draw.circle(self.screen, INK, (x - 52, y - 8), 4)
        else:
            green = (91, 177, 105)
            pygame.draw.ellipse(self.screen, green, (x - 48, y - 19, 96, 72))
            pygame.draw.circle(self.screen, green, (x - 28, y - 28), 21)
            pygame.draw.circle(self.screen, green, (x + 28, y - 28), 21)
            pygame.draw.circle(self.screen, WHITE, (x - 28, y - 32), 10)
            pygame.draw.circle(self.screen, WHITE, (x + 28, y - 32), 10)
            pygame.draw.circle(self.screen, INK, (x - 28, y - 32), 4)
            pygame.draw.circle(self.screen, INK, (x + 28, y - 32), 4)
            pygame.draw.arc(self.screen, INK, (x - 19, y - 1, 38, 22), 3.4, 6.0, 3)
            pygame.draw.line(self.screen, green, (x - 30, y + 32), (x - 68, y + 55), 12)
            pygame.draw.line(self.screen, green, (x + 30, y + 32), (x + 68, y + 55), 12)
            pygame.draw.line(self.screen, green, (x - 29, y + 3), (x - 66, y - 2), 11)
            pygame.draw.line(self.screen, green, (x + 29, y + 3), (x + 66, y - 2), 11)

    def draw_game(self, mouse_position):
        self.draw_background()
        draw_text(self.screen, "BIOLOGY KEY QUEST", self.heading_font, PURPLE, (50, 37))
        home_rect = pygame.Rect(842, 35, 115, 48)
        draw_button(self.screen, home_rect, "HOME", self.small_font, BLUE, mouse_position)
        self.game_home_rect = home_rect

        card = pygame.Rect(105, 125, 790, 282)
        pygame.draw.rect(self.screen, WHITE, card, border_radius=30)
        pygame.draw.rect(self.screen, PURPLE, card, width=5, border_radius=30)
        portrait = pygame.Rect(137, 157, 230, 215)
        pygame.draw.rect(self.screen, PALE_BLUE, portrait, border_radius=22)
        pygame.draw.circle(self.screen, WHITE, (portrait.centerx, portrait.centery - 5), 86)
        self.draw_mystery_animal((portrait.centerx, portrait.centery + 2))
        draw_text(
            self.screen,
            "MYSTERY ANIMAL",
            self.small_font,
            PURPLE,
            (portrait.centerx, portrait.bottom + 8),
            center=True,
        )
        draw_text(self.screen, "YOUR CLUE", self.small_font, PURPLE, (400, 164))
        question = KEY[self.node]["question"]
        draw_wrapped_text(
            self.screen,
            question,
            self.heading_font,
            INK,
            pygame.Rect(400, 210, 445, 142),
            line_gap=6,
        )
        draw_text(
            self.screen,
            "The animal's name stays hidden until the end!",
            self.small_font,
            PURPLE_DARK,
            (WIDTH // 2, 365),
            center=True,
        )

        drop_rect = self.answer_rects["drop"]
        pygame.draw.rect(self.screen, PALE_YELLOW, drop_rect, border_radius=20)
        pygame.draw.rect(self.screen, YELLOW, drop_rect, width=4, border_radius=20)
        draw_text(self.screen, "DROP YOUR ANSWER HERE", self.small_font, INK, drop_rect.center, center=True)

        for choice, rect, color in (
            ("yes", self.answer_rects["yes"], GREEN),
            ("no", self.answer_rects["no"], PINK),
        ):
            draw_button(self.screen, rect, choice.upper(), self.big_button_font, color, mouse_position)

        if self.dragging:
            rect = self.answer_rects[self.dragging]
            draw_button(self.screen, rect, self.dragging.upper(), self.big_button_font,
                        GREEN if self.dragging == "yes" else PINK, mouse_position)

        if self.feedback and pygame.time.get_ticks() < self.feedback_until:
            draw_text(
                self.screen,
                self.feedback,
                self.heading_font,
                PINK,
                (WIDTH // 2, 520),
                center=True,
            )
        elif self.feedback:
            self.feedback = ""

    def draw_won(self, mouse_position):
        self.draw_background()
        for piece in self.confetti:
            pygame.draw.rect(
                self.screen,
                piece[3],
                pygame.Rect(int(piece[0]), int(piece[1]), piece[4], piece[4] + 4),
                border_radius=2,
            )
            piece[1] += piece[2]
            piece[0] += math_sway(piece[1])
            if piece[1] > HEIGHT + 15:
                piece[0] = random.randrange(WIDTH)
                piece[1] = random.randrange(-100, -10)

        panel = pygame.Rect(130, 90, 740, 520)
        pygame.draw.rect(self.screen, WHITE, panel, border_radius=34)
        pygame.draw.rect(self.screen, GREEN, panel, width=5, border_radius=34)
        draw_text(self.screen, "WOHHOOO!", self.title_font, PINK, (WIDTH // 2, 168), center=True)
        draw_text(self.screen, "You followed the key!", self.heading_font, PURPLE, (WIDTH // 2, 232), center=True)
        animal_name = self.animal.upper()
        animal_color = {"eagle": PURPLE, "penguin": BLUE, "bat": INK, "dolphin": BLUE, "frog": GREEN}[self.animal]
        draw_text(self.screen, animal_name, self.title_font, animal_color, (WIDTH // 2, 328), center=True)
        draw_wrapped_text(
            self.screen,
            ANIMAL_NOTES[self.animal],
            self.body_font,
            INK,
            pygame.Rect(240, 373, 520, 55),
        )
        play_rect = pygame.Rect(255, 475, 220, 66)
        home_rect = pygame.Rect(525, 475, 220, 66)
        draw_button(self.screen, play_rect, "PLAY AGAIN", self.button_font, GREEN, mouse_position)
        draw_button(self.screen, home_rect, "HOME", self.button_font, BLUE, mouse_position)
        self.won_buttons = {"play": play_rect, "home": home_rect}

    def handle_event(self, event):
        if event.type == pygame.QUIT:
            return False

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            position = event.pos
            if self.screen_name == "home":
                if self.home_buttons["start"].collidepoint(position):
                    self.start_game()
                elif self.home_buttons["how"].collidepoint(position):
                    self.screen_name = "how"
            elif self.screen_name == "how":
                if self.how_buttons["home"].collidepoint(position):
                    self.screen_name = "home"
            elif self.screen_name == "game":
                if self.game_home_rect.collidepoint(position):
                    self.screen_name = "home"
                    self.dragging = None
                else:
                    for choice in ("yes", "no"):
                        rect = self.answer_rects[choice]
                        if rect.collidepoint(position):
                            self.dragging = choice
                            self.drag_offset = (position[0] - rect.x, position[1] - rect.y)
                            break
            elif self.screen_name == "won":
                if self.won_buttons["play"].collidepoint(position):
                    self.start_game()
                elif self.won_buttons["home"].collidepoint(position):
                    self.screen_name = "home"
            return True

        if event.type == pygame.MOUSEMOTION and self.screen_name == "game" and self.dragging:
            rect = self.answer_rects[self.dragging]
            rect.x = event.pos[0] - self.drag_offset[0]
            rect.y = event.pos[1] - self.drag_offset[1]
            return True

        if event.type == pygame.MOUSEBUTTONUP and event.button == 1 and self.screen_name == "game":
            if self.dragging:
                choice = self.dragging
                if self.answer_rects["drop"].colliderect(self.answer_rects[choice]):
                    self.check_answer(choice)
                self.dragging = None
                self.reset_answer_blocks()
            return True

        return True

    def run(self):
        running = True
        while running:
            self.clock.tick(FPS)
            mouse_position = pygame.mouse.get_pos()
            for event in pygame.event.get():
                if not self.handle_event(event):
                    running = False
                    break

            if self.screen_name == "home":
                self.draw_home(mouse_position)
            elif self.screen_name == "how":
                self.draw_how_to_play(mouse_position)
            elif self.screen_name == "game":
                self.draw_game(mouse_position)
            else:
                self.draw_won(mouse_position)
            pygame.display.flip()

        pygame.quit()


def math_sway(y_position):
    """Give falling confetti a slight sideways drift without extra state."""
    return random.uniform(-0.7, 0.7) if int(y_position) % 3 == 0 else 0


if __name__ == "__main__":
    BiologyKeyQuest().run()
