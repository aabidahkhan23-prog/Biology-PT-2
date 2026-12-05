"""The Great Biology Key Quest: a playful dichotomous-key game."""

import math
import random
from array import array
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

# Players choose an animal silently; each answer follows one branch of this key.
KEY = {
    "feathers": {
        "question": "Does it have feathers?",
        "yes": "flight",
        "no": "wings_no_feathers",
    },
    "flight": {
        "question": "Can it fly?",
        "yes": "facial_disk",
        "no": "penguin",
    },
    "facial_disk": {
        "question": "Does it have a round facial disk around its eyes?",
        "yes": "owl",
        "no": "eagle",
    },
    "wings_no_feathers": {
        "question": "Does it have wings?",
        "yes": "six_legs",
        "no": "fins_and_gills",
    },
    "six_legs": {
        "question": "Does it have six legs?",
        "yes": "butterfly",
        "no": "bat",
    },
    "fins_and_gills": {
        "question": "Does it have fins and gills?",
        "yes": "open_gill_slits",
        "no": "eight_arms",
    },
    "open_gill_slits": {
        "question": "Does it have open gill slits instead of gill covers?",
        "yes": "shark",
        "no": "tube_snout",
    },
    "tube_snout": {
        "question": "Does it have a long, tube-shaped snout?",
        "yes": "seahorse",
        "no": "round_spiny_body",
    },
    "round_spiny_body": {
        "question": "Can it puff up into a round, spiny body?",
        "yes": "pufferfish",
        "no": "striped_body",
    },
    "striped_body": {
        "question": "Does it have orange-and-white stripes?",
        "yes": "clownfish",
        "no": "deep_body",
    },
    "deep_body": {
        "question": "Does it have a short, deep body and long tail fins?",
        "yes": "goldfish",
        "no": "salmon",
    },
    "eight_arms": {
        "question": "Does it have eight arms?",
        "yes": "octopus",
        "no": "blowhole",
    },
    "blowhole": {
        "question": "Does it breathe through a blowhole?",
        "yes": "dolphin",
        "no": "moist_skin",
    },
    "moist_skin": {
        "question": "Does it have moist skin?",
        "yes": "no_legs",
        "no": "hard_shell",
    },
    "no_legs": {
        "question": "Does it have no legs and a long, worm-like body?",
        "yes": "caecilian",
        "no": "external_gills",
    },
    "external_gills": {
        "question": "Does it keep feathery external gills as an adult?",
        "yes": "axolotl",
        "no": "warty_skin",
    },
    "warty_skin": {
        "question": "Does it have dry-looking, warty skin?",
        "yes": "toad",
        "no": "long_hind_legs",
    },
    "long_hind_legs": {
        "question": "Does it have long, powerful hind legs for jumping?",
        "yes": "frog",
        "no": "yellow_markings",
    },
    "yellow_markings": {
        "question": "Does it have black skin with bright yellow markings?",
        "yes": "fire_salamander",
        "no": "newt",
    },
    "hard_shell": {
        "question": "Does it have a hard shell?",
        "yes": "turtle",
        "no": "four_legs",
    },
    "four_legs": {
        "question": "Does it have four legs?",
        "yes": "crocodile",
        "no": "snake",
    },
}

ANIMAL_NOTES = {
    "eagle": "Eagles are powerful birds of prey with hooked beaks, strong talons, and excellent eyesight. Many soar high while searching for food.",
    "owl": "Owls have forward-facing eyes and a facial disk that helps direct sound toward their ears. Special feathers help many owls fly quietly.",
    "penguin": "Penguins are flightless seabirds whose wings work like flippers underwater. Dense feathers and a layer of fat help keep them warm.",
    "butterfly": "Butterflies are insects with six legs and large wings covered in tiny scales. They change from caterpillar to adult through metamorphosis.",
    "bat": "Bats are the only mammals capable of sustained powered flight. Many species use echolocation, listening for echoes to find insects in the dark.",
    "shark": "A shark's skeleton is made mostly of cartilage rather than bone. Sharks breathe through gills, and many continually replace worn teeth.",
    "seahorse": "Seahorses are upright-swimming fish with bony plates and curled tails. In many species, the male carries developing young in a pouch.",
    "pufferfish": "Some pufferfish take in water or air to swell when threatened. Certain species contain powerful toxins, so they are not safe to eat.",
    "clownfish": "Clownfish live among the stinging tentacles of sea anemones, protected by a special mucus coating. Their bright bands make them easy to spot.",
    "goldfish": "Goldfish are domesticated freshwater fish related to carp. They use gills to take oxygen from water and can learn to recognize feeding routines.",
    "salmon": "Many salmon migrate between the ocean and freshwater rivers. Some return to the region where they hatched to spawn.",
    "octopus": "An octopus has eight arms lined with suckers and a soft body with no internal skeleton. It can change color and texture to camouflage.",
    "frog": "Frogs are amphibians with moist, permeable skin and powerful hind legs for jumping. Many lay eggs in water, where tadpoles later transform into adults.",
    "toad": "Toads are a group of frogs often recognized by drier-looking, bumpy skin and shorter legs. Many lay their eggs in long strings in water.",
    "axolotl": "The axolotl is a salamander that usually keeps its feathery external gills as an adult. It can regrow some body parts and is native to Mexico.",
    "newt": "Newts are salamanders that often spend part of their lives in water and part on land. Their long tails help them swim.",
    "fire_salamander": "The fire salamander's bold black-and-yellow markings warn predators that its skin secretions can be irritating or toxic.",
    "caecilian": "Caecilians are limbless amphibians adapted for life underground or in water. Their ringed bodies and small sensory tentacles can resemble a worm.",
    "turtle": "A turtle's shell is connected to its skeleton and protects its body. Turtles breathe air with lungs, even when they spend much of life in water.",
    "dolphin": "Dolphins are air-breathing mammals that surface through a blowhole. They use sound, including echolocation, to navigate and find prey underwater.",
    "crocodile": "Crocodiles are large semiaquatic reptiles with powerful jaws. Their eyes and nostrils sit high on the head, helping them watch from the water.",
    "snake": "Snakes are limbless reptiles that use their forked tongues to collect scent particles. They shed their skin as they grow.",
}

ANIMAL_GROUPS = {
    "Birds": ("eagle", "owl", "penguin"),
    "Mammals": ("bat", "dolphin"),
    "Reptiles": ("turtle", "crocodile", "snake"),
    "Amphibians": ("frog", "toad", "axolotl", "newt", "fire_salamander", "caecilian"),
    "Fish": ("shark", "seahorse", "pufferfish", "clownfish", "goldfish", "salmon"),
    "Invertebrates": ("butterfly", "octopus"),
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
        self.roster_name_font = pygame.font.Font(None, 18)
        self.button_font = pygame.font.Font(None, 32)
        self.big_button_font = pygame.font.Font(None, 38)

        self.screen_name = "home"
        self.node = "wings"
        self.animal = None
        self.questions_asked = 0
        self.dragging = None
        self.drag_offset = (0, 0)
        self.answer_rects = {}
        self.confetti = make_confetti()
        self.load_music()
        self.reset_answer_blocks()

    def load_music(self):
        """Start local music when available, otherwise play an original built-in loop."""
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
        try:
            if pygame.mixer.get_init() is None:
                pygame.mixer.init(frequency=22050, size=-16, channels=2)
            mixer_settings = pygame.mixer.get_init()
            if mixer_settings is None:
                raise pygame.error("The audio mixer did not initialize.")
            sample_rate, sample_size, channels = mixer_settings
            if sample_size != -16:
                pygame.mixer.quit()
                pygame.mixer.init(frequency=22050, size=-16, channels=2)
                mixer_settings = pygame.mixer.get_init()
                if mixer_settings is None:
                    raise pygame.error("The audio mixer did not initialize.")
                sample_rate, sample_size, channels = mixer_settings

            melody = (
                84, None, 88, None, 91, None, 88, 86,
                83, None, 86, None, 90, None, 86, 83,
                81, None, 84, None, 88, None, 91, 88,
                86, None, 84, None, 81, None, 79, None,
            )
            chords = (
                (48, 52, 55, 59, 62),
                (43, 47, 50, 54, 57),
                (45, 48, 52, 55, 59),
                (41, 45, 48, 52, 55),
            )
            arpeggio = (0, 2, 4, 2, 1, 3, 2, 4)
            tempo = 96
            step_duration = 60 / tempo / 2
            samples_per_step = int(sample_rate * step_duration)
            audio = array("h")

            for step, note in enumerate(melody):
                bar = step // 8
                chord = chords[bar]
                pad_frequencies = [440 * 2 ** ((tone - 69) / 12) for tone in chord]
                bass_frequency = 440 * 2 ** ((chord[0] - 12 - 69) / 12)
                arpeggio_frequency = 440 * 2 ** ((chord[arpeggio[step % 8]] + 12 - 69) / 12)
                melody_frequency = 440 * 2 ** ((note - 69) / 12) if note is not None else None
                bar_offset = (step % 8) * step_duration
                for sample in range(samples_per_step):
                    time = sample / sample_rate
                    bar_time = bar_offset + time
                    value = 0.0
                    bar_envelope = min(
                        1.0,
                        bar_time / 0.05,
                        (8 * step_duration - bar_time) / 0.05,
                    )
                    pad = sum(math.sin(2 * math.pi * frequency * bar_time) for frequency in pad_frequencies)
                    value += 0.026 * bar_envelope * pad
                    value += 0.055 * bar_envelope * math.sin(2 * math.pi * bass_frequency * bar_time)

                    if melody_frequency is not None:
                        envelope = min(1.0, time / 0.02) * math.exp(-2.5 * time / step_duration)
                        phase = 2 * math.pi * melody_frequency * time
                        bell = math.sin(phase) + 0.22 * math.sin(2 * phase)
                        value += 0.19 * envelope * bell / 1.22

                    arpeggio_envelope = min(1.0, time / 0.015) * math.exp(-5 * time / step_duration)
                    value += 0.045 * arpeggio_envelope * math.sin(2 * math.pi * arpeggio_frequency * time)

                    if step % 8 == 6 and time < 0.22:
                        bubble_phase = 2 * math.pi * (520 * time + 909 * time * time)
                        value += 0.035 * math.exp(-time / 0.1) * math.sin(bubble_phase)

                    value = max(-1.0, min(1.0, value))
                    for _ in range(channels):
                        audio.append(int(value * 32767))

            sound = pygame.mixer.Sound(buffer=audio.tobytes())
            sound.set_volume(0.5)
            self._background_sound = sound
            self._background_channel = sound.play(loops=-1)
            return True
        except pygame.error as error:
            print(f"Built-in background music could not be played: {error}")
            return False

    def start_game(self):
        self.node = "feathers"
        self.animal = None
        self.questions_asked = 0
        self.dragging = None
        self.reset_answer_blocks()
        self.screen_name = "game"

    def show_animal_list(self):
        self.screen_name = "choose"

    def reset_answer_blocks(self):
        self.answer_rects = {
            "yes": pygame.Rect(245, 565, 190, 78),
            "no": pygame.Rect(565, 565, 190, 78),
            "drop": pygame.Rect(345, 438, 310, 95),
        }

    def answer(self, choice):
        destination = KEY[self.node][choice]
        if destination in ANIMAL_NOTES:
            self.animal = destination
            self.screen_name = "won"
            self.confetti = make_confetti()
            return
        self.node = destination
        self.questions_asked += 1

    def check_answer(self, choice):
        """Follow the chosen yes/no branch to identify the animal in mind."""
        self.answer(choice)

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
            "Choose an animal in your head, then follow the clues!",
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
            "Choose an animal from the roster and keep it secret. Do not click its name.",
            "Drag YES or NO into the answer box to follow the clue.",
            "Answer for your chosen animal to reveal it at the end.",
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

    def draw_animal_list(self, mouse_position):
        self.draw_background()
        panel = pygame.Rect(80, 70, 840, 560)
        pygame.draw.rect(self.screen, WHITE, panel, border_radius=32)
        pygame.draw.rect(self.screen, GREEN, panel, width=5, border_radius=32)
        draw_text(
            self.screen,
            "PICK ONE IN YOUR HEAD",
            self.heading_font,
            PURPLE,
            (WIDTH // 2, 128),
            center=True,
        )
        draw_text(
            self.screen,
            "Choose one of 22 names, but don't click it. Keep your choice secret!",
            self.body_font,
            INK,
            (WIDTH // 2, 180),
            center=True,
        )

        for index, (category, names) in enumerate(ANIMAL_GROUPS.items()):
            column, row = index % 3, index // 3
            x = 112 + column * 260
            y = 220 + row * 145
            card = pygame.Rect(x, y, 235, 132)
            pygame.draw.rect(self.screen, PALE_BLUE, card, border_radius=18)
            draw_text(self.screen, category, self.small_font, PURPLE, (x + 16, y + 12))
            for name_index, name in enumerate(names):
                label = name.replace("_", " ").title()
                name_font = (
                    self.small_font
                    if self.small_font.size(label)[0] <= 108
                    else self.roster_name_font
                )
                name_x = x + 14 + (name_index % 2) * 108
                name_y = y + 43 + (name_index // 2) * 23
                draw_text(
                    self.screen,
                    label,
                    name_font,
                    INK,
                    (name_x, name_y),
                )

        start_rect = pygame.Rect(300, 520, 400, 58)
        home_rect = pygame.Rect(20, 20, 115, 46)
        draw_button(self.screen, start_rect, "START THE GAME", self.button_font, GREEN, mouse_position)
        draw_button(self.screen, home_rect, "HOME", self.small_font, BLUE, mouse_position)
        self.choose_buttons = {"start": start_rect, "home": home_rect}

    def draw_animal_list(self, mouse_position):
        self.draw_background()
        panel = pygame.Rect(80, 70, 840, 560)
        pygame.draw.rect(self.screen, WHITE, panel, border_radius=32)
        pygame.draw.rect(self.screen, GREEN, panel, width=5, border_radius=32)
        draw_text(
            self.screen,
            "PICK ONE IN YOUR HEAD",
            self.heading_font,
            PURPLE,
            (WIDTH // 2, 128),
            center=True,
        )
        draw_text(
            self.screen,
            "Choose a name, but don't click it. Keep your animal secret!",
            self.body_font,
            INK,
            (WIDTH // 2, 180),
            center=True,
        )

        names = list(ANIMAL_NOTES)
        for index, name in enumerate(names):
            column, row = divmod(index, 4)
            x = 170 + column * 235
            y = 250 + row * 53
            pygame.draw.circle(self.screen, YELLOW, (x, y + 11), 9)
            draw_text(self.screen, name.title(), self.body_font, INK, (x + 20, y))

        start_rect = pygame.Rect(300, 505, 400, 68)
        home_rect = pygame.Rect(20, 20, 115, 46)
        draw_button(self.screen, start_rect, "I HAVE ONE - START!", self.button_font, GREEN, mouse_position)
        draw_button(self.screen, home_rect, "HOME", self.small_font, BLUE, mouse_position)
        self.choose_buttons = {"start": start_rect, "home": home_rect}

    def draw_game(self, mouse_position):
        self.draw_background()
        draw_text(self.screen, "BIOLOGY KEY QUEST", self.heading_font, PURPLE, (50, 37))
        home_rect = pygame.Rect(842, 35, 115, 48)
        draw_button(self.screen, home_rect, "HOME", self.small_font, BLUE, mouse_position)
        self.game_home_rect = home_rect

        card = pygame.Rect(105, 125, 790, 282)
        pygame.draw.rect(self.screen, WHITE, card, border_radius=30)
        pygame.draw.rect(self.screen, PURPLE, card, width=5, border_radius=30)
        draw_text(
            self.screen,
            "ANSWER FOR YOUR CHOSEN ANIMAL",
            self.small_font,
            PURPLE,
            (WIDTH // 2, 174),
            center=True,
        )
        draw_text(
            self.screen,
            f"CLUE {self.questions_asked + 1}",
            self.small_font,
            PURPLE,
            (150, 203),
        )
        question = KEY[self.node]["question"]
        draw_wrapped_text(
            self.screen,
            question,
            self.heading_font,
            INK,
            pygame.Rect(150, 242, 700, 100),
            line_gap=6,
        )
        draw_text(
            self.screen,
            "Answer honestly to discover the animal you picked.",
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
        draw_text(self.screen, "You identified your animal!", self.heading_font, PURPLE, (WIDTH // 2, 232), center=True)
        animal_name = self.animal.replace("_", " ").upper()
        draw_text(self.screen, animal_name, self.title_font, PURPLE, (WIDTH // 2, 328), center=True)
        draw_wrapped_text(
            self.screen,
            ANIMAL_NOTES[self.animal],
            self.small_font,
            INK,
            pygame.Rect(210, 365, 580, 100),
        )
        play_rect = pygame.Rect(255, 490, 220, 66)
        home_rect = pygame.Rect(525, 490, 220, 66)
        draw_button(self.screen, play_rect, "CHOOSE ANIMAL", self.button_font, GREEN, mouse_position)
        draw_button(self.screen, home_rect, "HOME", self.button_font, BLUE, mouse_position)
        self.won_buttons = {"play": play_rect, "home": home_rect}

    def handle_event(self, event):
        if event.type == pygame.QUIT:
            return False

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            position = event.pos
            if self.screen_name == "home":
                if self.home_buttons["start"].collidepoint(position):
                    self.show_animal_list()
                elif self.home_buttons["how"].collidepoint(position):
                    self.screen_name = "how"
            elif self.screen_name == "how":
                if self.how_buttons["home"].collidepoint(position):
                    self.screen_name = "home"
            elif self.screen_name == "choose":
                if self.choose_buttons["start"].collidepoint(position):
                    self.start_game()
                elif self.choose_buttons["home"].collidepoint(position):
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
                    self.show_animal_list()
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
            elif self.screen_name == "choose":
                self.draw_animal_list(mouse_position)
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
