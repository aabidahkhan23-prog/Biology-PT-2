# Biology-PT-2

## The Great Biology Key Quest

Think of one of 22 animals in the field guide without clicking its name, then
answer the yes/no clues to identify it with a dichotomous key. The browser and
Pygame versions use the same animal roster and identification key.

The browser version is configured to publish at
[The Great Biology Key Quest](https://aabidahkhan23-prog.github.io/Biology-PT-2/)
and works on desktop and mobile browsers with no installation needed. To
activate the link, open the repository's
[Pages settings](https://github.com/aabidahkhan23-prog/Biology-PT-2/settings/pages)
and select **GitHub Actions** as the build and deployment source. Then rerun
the **Deploy biology key quest** workflow from the Actions tab if it does not
start automatically.
The browser game has a compact **Enable music** button above the game. Click it
to load the YouTube soundtrack starting at 1:43; internet access is required.
Some browsers may still require pressing **Play** in the embedded player.

The project also includes a Pygame version in `biology_key_quest.py`.

### Run the Pygame version

1. Make sure Python 3 is installed.
2. Install Pygame:

   ```bash
   python3 -m pip install pygame
   ```

   If Pygame does not support your Python version, install the compatible
   Community Edition instead:

   ```bash
   python3 -m pip install pygame-ce
   ```

3. Start the game from this folder:

   ```bash
   python3 biology_key_quest.py
   ```

On Windows, use `py -m pip install pygame` and `py biology_key_quest.py`.
The game plays an original built-in background loop by default. To use your own
track instead, place `funky_music.ogg`, `funky_music.mp3`, or `funky_music.wav`
next to the Python file.
