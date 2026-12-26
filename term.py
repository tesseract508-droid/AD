import datetime
import math
import os
import random
import shutil
import subprocess
import sys
import textwrap
import time

# ================= CUSTOMIZE EVERYTHING HERE =================
ORCHESTRA_FILE = "orchestra.mp3"
LOVE_STORY_FILE = "love_story_clip.mp3"
VIDEO_FILE = "finale.mp4"  # Auto-detects any .mp4 in this folder if renamed
PORTRAIT_FILE = "photo.jpg"  # Optional portrait image

START_DATE = datetime.datetime(2024, 5, 21, 1, 9, 0)  # May 21, 2024, 1:09 AM

INTRO_PARAGRAPH = (
    "From the day of your proposal, when shying to talk, silence felt like a whisper, "
    "everyday falling in love more and more, now i cannot see anything without you, "
    "late-night conversation, and every little second since May 21, 2024 "
    "has left imprint of your love on my heart. Closing my eyes, i see you, "
    "my cells just think of you everytime. The scent of you, the warmth of your touch "
    "still has a mark on my life. So tonight, a surprise for a special one"
    "  To my wifeyyy--Adyaaa"
)

Q1_TEXT = "Will you be mine?"
Q1_AUTO_YES_MSG = "I knew you'd say YES! ♥"

Q2_TEXT = "Do you want a ring?"
HAWWW_SINGLE = "hawww..."
POST_HAWWW_MSG = "me will give, you mine!!!!!"

LANTERN_TEXT = "ADYA KIMOTHI"
POEM_LINE = "Every beat whispers my rasmalai's name."

LOVE_PHRASES = [
    ("Ami tomake bhalobashi", 0.0, 0.72),
    ("T'estimo", -0.68, -0.06),
    ("Wo ai ni", 0.62, -0.06),
    ("Ti amo", -0.66, 0.16),
    ("S'agapo", -0.66, 0.05),
    ("Te amo", 0.62, 0.16),
    ("Seni seviyorum", 0.0, 0.84),
    ("Ek is lief vir jou", -0.44, -0.42),
    ("Mahal kita", 0.42, -0.52),
    ("Eg elska thig", -0.44, -0.54),
    ("Te dua", 0.0, 0.96),
]

# Synced to love_story_clip.mp3 (seconds from clip start -> lyric line)
PROPOSAL_LYRICS = [
    (0.0, "Like this will you be mine for-ever??..."),
]

PROPOSAL_CAPTION = "Marry me"

FINALE_TEXT = "FOREVER YOURS-Uttkarsh"  # Multi-word phrases auto-wrap cleanly!
SUBTITLE_TEXT = "My heart is always yours patootiii."
# ===============================================================

# Enable ANSI escape codes on Windows
if os.name == "nt":
    os.system("")

# Windows non-blocking keyboard support
try:
    import msvcrt

    HAS_MSVCRT = True
except ImportError:
    HAS_MSVCRT = False


def get_media_path(filename):
    """Resolve media paths relative to this script regardless of CWD."""
    return os.path.join(os.path.dirname(os.path.abspath(__file__)), filename)


def detect_video_path(preferred_filename):
    """Return preferred video path, or the first .mp4 found in the script folder."""
    base_dir = os.path.dirname(os.path.abspath(__file__))
    preferred = os.path.join(base_dir, preferred_filename)
    if preferred_filename and os.path.isfile(preferred):
        return preferred
    try:
        for entry in sorted(os.listdir(base_dir)):
            if entry.lower().endswith(".mp4"):
                candidate = os.path.join(base_dir, entry)
                if os.path.isfile(candidate):
                    return candidate
    except OSError:
        pass
    return preferred


ORCHESTRA_PATH = get_media_path(ORCHESTRA_FILE)
LOVE_STORY_PATH = get_media_path(LOVE_STORY_FILE)
VIDEO_PATH = detect_video_path(VIDEO_FILE)
PORTRAIT_PATH = get_media_path(PORTRAIT_FILE)

# Bold 5x5 bitmap font
FONT = {
    "A": [" ### ", "#   #", "#####", "#   #", "#   #"],
    "B": ["#### ", "#   #", "#### ", "#   #", "#### "],
    "C": [" ####", "#    ", "#    ", "#    ", " ####"],
    "D": ["#### ", "#   #", "#   #", "#   #", "#### "],
    "E": ["#####", "#    ", "#### ", "#    ", "#####"],
    "F": ["#####", "#    ", "#### ", "#    ", "#    "],
    "G": [" ####", "#    ", "# ###", "#   #", " ####"],
    "H": ["#   #", "#   #", "#####", "#   #", "#   #"],
    "I": ["#####", "  #  ", "  #  ", "  #  ", "#####"],
    "J": ["  ###", "   # ", "   # ", "#  # ", " ##  "],
    "K": ["#   #", "#  # ", "###  ", "#  # ", "#   #"],
    "L": ["#    ", "#    ", "#    ", "#    ", "#####"],
    "M": ["#   #", "## ##", "# # #", "#   #", "#   #"],
    "N": ["#   #", "##  #", "# # #", "#  ##", "#   #"],
    "O": [" ### ", "#   #", "#   #", "#   #", " ### "],
    "P": ["#### ", "#   #", "#### ", "#    ", "#    "],
    "Q": [" ### ", "#   #", "# # #", "#  # ", " ## #"],
    "R": ["#### ", "#   #", "#### ", "#  # ", "#   #"],
    "S": [" ####", "#    ", " ### ", "    #", "#### "],
    "T": ["#####", "  #  ", "  #  ", "  #  ", "  #  "],
    "U": ["#   #", "#   #", "#   #", "#   #", " ### "],
    "V": ["#   #", "#   #", "#   #", " # # ", "  #  "],
    "W": ["#   #", "#   #", "# # #", "## ##", "#   #"],
    "X": ["#   #", " # # ", "  #  ", " # # ", "#   #"],
    "Y": ["#   #", " # # ", "  #  ", "  #  ", "  #  "],
    "Z": ["#####", "   # ", "  #  ", " #   ", "#####"],
    " ": ["     ", "     ", "     ", "     ", "     "],
    "!": ["  #  ", "  #  ", "  #  ", "     ", "  #  "],
    ".": ["     ", "     ", "     ", "     ", "  #  "],
    ",": ["     ", "     ", "     ", "  #  ", " #   "],
    "<": ["   # ", "  #  ", " #   ", "  #  ", "   # "],
    "3": ["#### ", "    #", " ### ", "    #", "#### "],
}

ASCII_CHARS = "01$%&*@#+=?/\\|;:~"
SPARK_CHARS = ["✦", "✧", "*", "·", "•", "+", "˚", "⋆"]
SHADE_RAMP = " .:-=+*#%@"

RESET = "\033[0m"
HIDE_CURSOR = "\033[?25l"
SHOW_CURSOR = "\033[?25h"
CLEAR = "\033[2J\033[H"


def rgb(r, g, b):
    return (
        f"\033[38;2;{max(0, min(255, int(r)))};"
        f"{max(0, min(255, int(g)))};"
        f"{max(0, min(255, int(b)))}m"
    )


def get_term_size():
    try:
        size = os.get_terminal_size()
        return max(60, size.columns), max(24, size.lines)
    except OSError:
        return 100, 30


def get_elapsed_str():
    """Return live elapsed duration since START_DATE."""
    delta = datetime.datetime.now() - START_DATE
    total_seconds = max(0, int(delta.total_seconds()))
    days, rem = divmod(total_seconds, 86400)
    hours, rem = divmod(rem, 3600)
    minutes, seconds = divmod(rem, 60)
    return f"{days}d {hours:02d}h {minutes:02d}m {seconds:02d}s together"


def build_frame_buffer(w, h):
    return [[(" ", (0, 0, 0)) for _ in range(w)] for _ in range(h)]


def put_text(buf, w, h, y, text, color, center_x=None, x=None):
    """Safely draw text onto the frame buffer."""
    if not (0 <= y < h):
        return
    if x is None:
        cx = w // 2 if center_x is None else center_x
        x = cx - len(text) // 2
    for i, ch in enumerate(text):
        px = x + i
        if 0 <= px < w:
            buf[y][px] = (ch, color)


def draw_top_counter(buf, w, h, alpha=1.0):
    """Draw the persistent live relationship counter on row 0."""
    text = f"✦ {get_elapsed_str()} ✦"
    col = (255 * alpha, 200 * alpha, 222 * alpha)
    put_text(buf, w, h, 0, text, col)


def render_buffer(buf):
    lines = []
    for row in buf:
        last_color = None
        parts = []
        for ch, col in row:
            if ch == " ":
                parts.append(" ")
            else:
                icol = (int(col[0]), int(col[1]), int(col[2]))
                if icol != last_color:
                    parts.append(rgb(*icol))
                    last_color = icol
                parts.append(ch)
        lines.append("".join(parts) + RESET)
    sys.stdout.write("\033[H" + "\n".join(lines))
    sys.stdout.flush()


class AudioManager:
    """Manages looping orchestra.mp3 and switching to love_story_clip.mp3."""

    def __init__(self, orchestra_path, love_story_path):
        self.orchestra_path = orchestra_path
        self.love_story_path = love_story_path
        self.mixer_ready = False
        self.pygame = None
        self.has_orchestra = os.path.isfile(orchestra_path)
        self.has_love_story = os.path.isfile(love_story_path)
        self.love_story_sound = None
        self.love_story_channel = None
        self._used_music_fallback = False
        self.warnings = []

        if not self.has_orchestra:
            self.warnings.append(
                f"[Error] Missing audio file: {orchestra_path} "
                "(orchestra.mp3 will not play)."
            )
        if not self.has_love_story:
            self.warnings.append(
                f"[Error] Missing audio file: {love_story_path} "
                "(love_story_clip.mp3 will not play)."
            )

        if not self.has_orchestra and not self.has_love_story:
            return

        os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")
        try:
            import pygame

            pygame.mixer.init()
            self.pygame = pygame
            self.mixer_ready = True
        except ImportError:
            self.warnings.append(
                "[Error] 'pygame' is not installed; audio playback disabled. "
                "Install with: python -m pip install pygame"
            )
            return
        except Exception as exc:
            self.warnings.append(
                f"[Error] Could not initialize audio mixer ({exc}); audio disabled."
            )
            return

        if self.has_love_story:
            try:
                self.love_story_sound = self.pygame.mixer.Sound(self.love_story_path)
            except Exception as exc:
                self.love_story_sound = None
                self.warnings.append(
                    f"[Warning] Using music fallback for {os.path.basename(self.love_story_path)} ({exc})."
                )

    def start_orchestra(self):
        if not self.mixer_ready or not self.has_orchestra:
            return
        try:
            self.pygame.mixer.music.load(self.orchestra_path)
            self.pygame.mixer.music.set_volume(0.65)
            self.pygame.mixer.music.play(-1)
        except Exception as exc:
            self.warnings.append(f"[Error] Failed to play {self.orchestra_path}: {exc}")
            self.has_orchestra = False

    def switch_to_love_story(self):
        """Pause orchestra.mp3 and play love_story_clip.mp3."""
        if not self.mixer_ready or not self.has_love_story:
            return False, f"Cannot play {self.love_story_path}"
        self._used_music_fallback = False
        try:
            if self.love_story_sound is not None:
                if self.has_orchestra:
                    self.pygame.mixer.music.pause()
                self.love_story_channel = self.love_story_sound.play()
                if self.love_story_channel is not None:
                    self.love_story_channel.set_volume(0.90)
                return True, ""
            else:
                self._used_music_fallback = True
                self.pygame.mixer.music.fadeout(350)
                self.pygame.mixer.music.load(self.love_story_path)
                self.pygame.mixer.music.set_volume(0.90)
                self.pygame.mixer.music.play(0)
                return True, ""
        except Exception as exc:
            return False, f"Failed to play {self.love_story_path}: {exc}"

    def love_story_is_playing(self):
        if not self.mixer_ready:
            return False
        try:
            if self.love_story_channel is not None:
                return bool(self.love_story_channel.get_busy())
            if self._used_music_fallback:
                return bool(self.pygame.mixer.music.get_busy())
        except Exception:
            return False
        return False

    def resume_orchestra(self):
        """Stop love_story_clip.mp3 and resume orchestra.mp3."""
        if not self.mixer_ready:
            return
        try:
            if self.love_story_channel is not None:
                self.love_story_channel.fadeout(500)
                self.love_story_channel = None
            if self._used_music_fallback:
                self._used_music_fallback = False
                if self.has_orchestra:
                    self.pygame.mixer.music.fadeout(350)
                    self.pygame.mixer.music.load(self.orchestra_path)
                    self.pygame.mixer.music.set_volume(0.65)
                    self.pygame.mixer.music.play(-1, fade_ms=700)
            elif self.has_orchestra:
                self.pygame.mixer.music.unpause()
        except Exception:
            pass

    def pause_orchestra(self):
        """Pause looping orchestra.mp3 (e.g., before native video playback)."""
        if not self.mixer_ready or not self.has_orchestra:
            return
        try:
            self.pygame.mixer.music.pause()
        except Exception:
            pass

    def unpause_orchestra(self):
        """Resume looping orchestra.mp3 after pause_orchestra()."""
        if not self.mixer_ready or not self.has_orchestra:
            return
        try:
            self.pygame.mixer.music.unpause()
        except Exception:
            pass

    def stop(self):
        if not self.mixer_ready:
            return
        try:
            if self.love_story_channel is not None:
                self.love_story_channel.stop()
                self.love_story_channel = None
            self.pygame.mixer.music.stop()
            self.pygame.mixer.quit()
        except Exception:
            pass
        finally:
            self.mixer_ready = False


def text_to_points(text, scale_x=1, scale_y=1):
    """Converts a single line of text into (x, y) pixel offsets."""
    points = []
    text = text.upper()
    total_w = len(text) * 6 - 1
    start_x = -total_w * scale_x // 2
    start_y = -5 * scale_y // 2
    for i, ch in enumerate(text):
        glyph = FONT.get(ch, FONT[" "])
        for row_idx, row in enumerate(glyph):
            for col_idx, pixel in enumerate(row):
                if pixel == "#":
                    for sy in range(scale_y):
                        for sx in range(scale_x):
                            px = start_x + (i * 6 + col_idx) * scale_x + sx
                            py = start_y + row_idx * scale_y + sy
                            points.append((px, py))
    return points


def smart_wrap_points(text, max_width):
    """Auto-wrap bitmap text into 2 lines if wider than terminal."""
    text = text.strip().upper()
    single_width = len(text) * 6 - 1

    if single_width <= max_width - 6:
        scale_x = 2 if (single_width * 2 <= max_width - 10) else 1
        return text_to_points(text, scale_x=scale_x, scale_y=1), 3

    words = text.split()
    if len(words) >= 2:
        mid = len(words) // 2
        line1 = " ".join(words[:mid])
        line2 = " ".join(words[mid:])
    else:
        cut = len(text) // 2
        line1, line2 = text[:cut], text[cut:]

    max_line_len = max(len(line1), len(line2))
    scale_x = 2 if (max_line_len * 6 * 2 <= max_width - 10) else 1

    pts1 = [(px, py - 4) for px, py in text_to_points(line1, scale_x=scale_x, scale_y=1)]
    pts2 = [(px, py + 3) for px, py in text_to_points(line2, scale_x=scale_x, scale_y=1)]
    return pts1 + pts2, 7


def inside_heart(nx, ny):
    y = -ny
    val = (nx * nx + y * y - 1) ** 3 - nx * nx * (y ** 3)
    return val <= 0, val


class RainDrop:
    def __init__(self, w, h):
        self.reset(w, h, random_y=True)

    def reset(self, w, h, random_y=False):
        self.x = random.randint(0, w - 1)
        self.y = random.uniform(-h, h) if random_y else random.uniform(-h * 0.5, 0)
        self.speed = random.uniform(0.3, 0.9)
        self.length = random.randint(4, 12)

    def step(self, w, h):
        self.y += self.speed
        if self.y - self.length > h:
            self.reset(w, h)

    def draw(self, buf, w, h, intensity=1.0):
        for i in range(self.length):
            yy = int(self.y - i)
            if 1 <= yy < h and 0 <= self.x < w and buf[yy][self.x][0] == " ":
                fade = (1.0 - i / self.length) * intensity
                buf[yy][self.x] = (
                    random.choice(ASCII_CHARS),
                    (255 * fade * 0.5, 50 * fade * 0.5, 105 * fade * 0.5),
                )


class MiniHeart:
    def __init__(self, w, h):
        self.x = random.uniform(4, w - 5)
        self.y = random.uniform(h * 0.45, h - 2)
        self.vy = random.uniform(0.16, 0.38)
        self.life = random.uniform(0.7, 1.0)

    def step(self):
        self.y -= self.vy
        self.life -= 0.012

    def draw(self, buf, w, h):
        if self.life <= 0:
            return
        shape = [" 0 0 ", "00000", " 000 ", "  0  "]
        ix, iy = int(self.x), int(self.y)
        col = (255 * self.life, 185 * self.life, 220 * self.life)
        for dy, row in enumerate(shape):
            for dx, c in enumerate(row):
                if c != " ":
                    px, py = ix + dx - 2, iy + dy - 2
                    if 0 <= px < w and 1 <= py < h:
                        buf[py][px] = (c, col)


class SparkParticle:
    def __init__(self, start_x, start_y, target_x, target_y, color):
        self.x = float(start_x)
        self.y = float(start_y)
        self.tx = float(target_x)
        self.ty = float(target_y)
        angle = random.uniform(0, 2 * math.pi)
        speed = random.uniform(0.7, 3.2)
        self.vx = math.cos(angle) * speed
        self.vy = math.sin(angle) * speed * 0.55
        self.color = color
        self.char = random.choice(SPARK_CHARS)
        self.life = 1.0

    def step(self, mode="burst"):
        if mode == "burst":
            self.x += self.vx
            self.y += self.vy
            self.vx *= 0.93
            self.vy *= 0.93
            self.vy += 0.025
            self.life *= 0.975
        elif mode == "gather":
            self.x += (self.tx - self.x) * 0.12
            self.y += (self.ty - self.y) * 0.12
            self.life = min(1.0, self.life + 0.05)


def poll_key():
    """Return 'LEFT', 'RIGHT', 'ENTER', 'TOGGLE', or None without blocking."""
    if HAS_MSVCRT:
        if not msvcrt.kbhit():
            return None
        ch = msvcrt.getwch()
        if ch in ("\x00", "\xe0"):
            key2 = msvcrt.getwch()
            if key2 == "K":
                return "LEFT"
            if key2 == "M":
                return "RIGHT"
            return None
        if ch == "\x03":
            raise KeyboardInterrupt
        if ch in ("\r", "\n"):
            return "ENTER"
        if ch == "\t":
            return "TOGGLE"
        low = ch.lower()
        if low in ("a", "h", "y"):
            return "LEFT"
        if low in ("d", "l", "n"):
            return "RIGHT"
        return None
    return None


def draw_button(buf, w, h, cx, top_y, label, selected, color_active=(255, 110, 175)):
    """Draw a rounded button centered at (cx, top_y)."""
    inner_w = max(9, len(label) + 6)
    padded = label.center(inner_w)
    top_line = "╭" + "─" * inner_w + "╮"
    mid_line = "│" + padded + "│"
    bot_line = "╰" + "─" * inner_w + "╯"

    border_col = color_active if selected else (115, 70, 90)
    text_col = (255, 245, 250) if selected else (150, 110, 130)

    x0 = cx - len(top_line) // 2
    put_text(buf, w, h, top_y, top_line, border_col, x=x0)
    put_text(buf, w, h, top_y + 1, "│", border_col, x=x0)
    put_text(buf, w, h, top_y + 1, padded, text_col, x=x0 + 1)
    put_text(buf, w, h, top_y + 1, "│", border_col, x=x0 + 1 + inner_w)
    put_text(buf, w, h, top_y + 2, bot_line, border_col, x=x0)


def ask_yes_no_scene(question, drops, w, h):
    """
    Interactive Left/Right arrow + Enter button prompt.
    Returns True for YES, False for NO.
    """
    selected = 0  # 0 = YES, 1 = NO
    cx, cy = w // 2, h // 2

    if not HAS_MSVCRT:
        buf = build_frame_buffer(w, h)
        draw_top_counter(buf, w, h)
        put_text(buf, w, h, cy - 2, question, (255, 225, 238))
        render_buffer(buf)
        ans = input("\nType y/n and press Enter: ").strip().lower()
        return ans != "n"

    # Flush any buffered keypresses from earlier scenes
    while msvcrt.kbhit():
        msvcrt.getwch()

    hint = "← / → Arrow Keys to choose  •  Enter to confirm"

    while True:
        key = poll_key()
        if key == "LEFT":
            selected = 0
        elif key == "RIGHT":
            selected = 1
        elif key == "TOGGLE":
            selected = 1 - selected
        elif key == "ENTER":
            return selected == 0

        buf = build_frame_buffer(w, h)
        for d in drops[:20]:
            d.step(w, h)
            d.draw(buf, w, h, intensity=0.14)

        draw_top_counter(buf, w, h)

        pulse = 0.88 + 0.12 * math.sin(time.time() * 4.0)
        q_col = (255 * pulse, 215 * pulse, 235 * pulse)
        put_text(buf, w, h, cy - 4, question, q_col)

        yes_label = "▸ YES ◂" if selected == 0 else "YES"
        no_label = "▸ NO ◂" if selected == 1 else "NO"
        btn_gap = 12
        draw_button(buf, w, h, cx - btn_gap, cy - 1, yes_label, selected == 0, (255, 110, 175))
        draw_button(buf, w, h, cx + btn_gap, cy - 1, no_label, selected == 1, (255, 90, 110))

        put_text(buf, w, h, cy + 4, hint, (175, 130, 152))
        render_buffer(buf)
        time.sleep(0.06)


# -----------------------------------------------------------------
# SCENE 1: Typewriter Intro
# -----------------------------------------------------------------
def scene_typewriter_intro(drops, w, h):
    wrap_w = min(max(36, w - 12), 72)
    lines = textwrap.wrap(INTRO_PARAGRAPH.strip(), width=wrap_w)
    if not lines:
        return

    top_y = max(3, (h - len(lines) * 2) // 2)
    total_chars = sum(len(line) for line in lines)
    typed_lines = [""] * len(lines)
    cursor_toggle = 0

    for line_idx, full_line in enumerate(lines):
        for ch_idx, ch in enumerate(full_line):
            typed_lines[line_idx] += ch
            cursor_toggle += 1

            buf = build_frame_buffer(w, h)
            for d in drops[:20]:
                d.step(w, h)
                d.draw(buf, w, h, intensity=0.14)
            draw_top_counter(buf, w, h)

            for r in range(line_idx + 1):
                display = typed_lines[r]
                if r == line_idx and (cursor_toggle // 2) % 2 == 0:
                    display += "▍"
                y = top_y + r * 2
                x = w // 2 - len(full_line) // 2 if r == line_idx else w // 2 - len(lines[r]) // 2
                put_text(buf, w, h, y, display, (255, 226, 238), x=x)

            render_buffer(buf)

            if ch in ".!?":
                time.sleep(0.38)
            elif ch == ",":
                time.sleep(0.20)
            elif ch == ";":
                time.sleep(0.26)
            else:
                time.sleep(0.052)

        # Brief breath between wrapped lines
        if line_idx < len(lines) - 1:
            time.sleep(0.06)

    # Hold with blinking cursor
    hold_frames = 34 if total_chars > 0 else 10
    for frame in range(hold_frames):
        buf = build_frame_buffer(w, h)
        for d in drops[:20]:
            d.step(w, h)
            d.draw(buf, w, h, intensity=0.14)
        draw_top_counter(buf, w, h)

        for r, line in enumerate(lines):
            display = line + ("▍" if (r == len(lines) - 1 and (frame // 5) % 2 == 0) else "")
            put_text(buf, w, h, top_y + r * 2, display, (255, 226, 238), x=w // 2 - len(line) // 2)

        render_buffer(buf)
        time.sleep(0.055)

    # Smooth fade out
    for frame in range(18):
        alpha = max(0.0, 1.0 - frame / 17.0)
        buf = build_frame_buffer(w, h)
        for d in drops[:20]:
            d.step(w, h)
            d.draw(buf, w, h, intensity=0.14 * alpha)
        draw_top_counter(buf, w, h)

        for r, line in enumerate(lines):
            col = (255 * alpha, 226 * alpha, 238 * alpha)
            put_text(buf, w, h, top_y + r * 2, line, col, x=w // 2 - len(line) // 2)

        render_buffer(buf)
        time.sleep(0.045)


# -----------------------------------------------------------------
# SCENE 2: Interactive Question 1 ("Will you be mine?")
# -----------------------------------------------------------------
def scene_question_1(drops, w, h):
    cx, cy = w // 2, h // 2
    btn_gap = 12
    chose_yes = ask_yes_no_scene(Q1_TEXT, drops, w, h)

    if not chose_yes:
        # Visually morph the NO button into YES, highlight it, and auto-press it
        morph_steps = ["NO", "N_", "Y_", "YE", "YES", "▸ YES ◂"]
        for step_idx, morph_label in enumerate(morph_steps):
            for _ in range(5):
                buf = build_frame_buffer(w, h)
                for d in drops[:20]:
                    d.step(w, h)
                    d.draw(buf, w, h, intensity=0.16)
                draw_top_counter(buf, w, h)
                put_text(buf, w, h, cy - 4, Q1_TEXT, (255, 215, 235))
                draw_button(buf, w, h, cx - btn_gap, cy - 1, "YES", False, (255, 110, 175))
                glow = (255, 120 + step_idx * 18, 190 + step_idx * 10)
                draw_button(buf, w, h, cx + btn_gap, cy - 1, morph_label, True, glow)
                render_buffer(buf)
                time.sleep(0.06)

        # Auto-press confirmation message
        for frame in range(42):
            alpha = min(1.0, frame / 10.0)
            buf = build_frame_buffer(w, h)
            for d in drops[:24]:
                d.step(w, h)
                d.draw(buf, w, h, intensity=0.22)
            draw_top_counter(buf, w, h)
            put_text(buf, w, h, cy - 4, Q1_TEXT, (255, 215, 235))
            draw_button(buf, w, h, cx - btn_gap, cy - 1, "YES", False, (255, 110, 175))
            draw_button(buf, w, h, cx + btn_gap, cy - 1, "▸ YES ◂", True, (255, 180, 220))
            put_text(
                buf,
                w,
                h,
                cy + 4,
                Q1_AUTO_YES_MSG,
                (255 * alpha, 175 * alpha, 215 * alpha),
            )
            render_buffer(buf)
            time.sleep(0.055)
    else:
        for frame in range(20):
            buf = build_frame_buffer(w, h)
            for d in drops[:24]:
                d.step(w, h)
                d.draw(buf, w, h, intensity=0.22)
            draw_top_counter(buf, w, h)
            put_text(buf, w, h, cy - 4, Q1_TEXT, (255, 225, 240))
            draw_button(buf, w, h, cx - btn_gap, cy - 1, "▸ YES ◂", True, (255, 175, 218))
            draw_button(buf, w, h, cx + btn_gap, cy - 1, "NO", False, (150, 90, 110))
            put_text(buf, w, h, cy + 4, "♥ Yay! ♥", (255, 180, 220))
            render_buffer(buf)
            time.sleep(0.05)


# -----------------------------------------------------------------
# SCENE 3: Interactive Question 2 ("Do you want a ring?")
# -----------------------------------------------------------------
def scene_question_2(drops, w, h):
    cx, cy = w // 2, h // 2
    chose_yes = ask_yes_no_scene(Q2_TEXT, drops, w, h)
    if chose_yes:
        return

    # Show "hawww..." centered for 1.0 second
    t0 = time.perf_counter()
    while time.perf_counter() - t0 < 1.0:
        buf = build_frame_buffer(w, h)
        draw_top_counter(buf, w, h)
        put_text(buf, w, h, cy, HAWWW_SINGLE, (255, 130, 175))
        render_buffer(buf)
        time.sleep(0.06)

    # Flood entire terminal for 5.0 seconds with random ha + 3..8 ws
    pink_red_palette = [
        (255, 80, 120),
        (255, 105, 180),
        (255, 55, 95),
        (255, 155, 195),
        (235, 65, 145),
        (255, 190, 215),
    ]
    buf = build_frame_buffer(w, h)
    flood_start = time.perf_counter()
    while time.perf_counter() - flood_start < 5.0:
        draw_top_counter(buf, w, h)
        # Fill several random cells per frame for an energetic glowing flood
        for _ in range(max(18, (w * h) // 38)):
            word = "ha" + ("w" * random.randint(3, 8))
            ry = random.randint(1, h - 1)
            rx = random.randint(0, max(0, w - len(word) - 1))
            col = random.choice(pink_red_palette)
            put_text(buf, w, h, ry, word, col, x=rx)
        render_buffer(buf)
        time.sleep(0.055)

    # Clear screen and display POST_HAWWW_MSG centered in glowing pink for 2.5s
    sys.stdout.write(CLEAR)
    sys.stdout.flush()
    msg_start = time.perf_counter()
    while time.perf_counter() - msg_start < 2.5:
        elapsed = time.perf_counter() - msg_start
        fade_in = min(1.0, elapsed / 0.45)
        fade_out = min(1.0, (2.5 - elapsed) / 0.45)
        pulse = 0.88 + 0.12 * math.sin(elapsed * 5.0)
        alpha = fade_in * fade_out * pulse

        buf = build_frame_buffer(w, h)
        draw_top_counter(buf, w, h)
        put_text(
            buf,
            w,
            h,
            cy,
            POST_HAWWW_MSG,
            (255 * alpha, 130 * alpha, 195 * alpha),
        )
        render_buffer(buf)
        time.sleep(0.055)


# -----------------------------------------------------------------
# SCENE 4: Crisp Wide-Framing Silhouette Proposal + Love Story Audio
# -----------------------------------------------------------------
def _plot_pt(buf, w, h, x, y, ch, col, y_max=None):
    lim_y = h - 1 if y_max is None else min(h - 1, y_max)
    ix, iy = int(round(x)), int(round(y))
    if 0 <= ix < w and 1 <= iy <= lim_y:
        buf[iy][ix] = (ch, col)


def _plot_line(buf, w, h, x1, y1, x2, y2, ch, col, y_max=None):
    """Draw a crisp ASCII line segment with directional strokes."""
    dx = x2 - x1
    dy = y2 - y1
    steps = max(1, int(max(abs(dx), abs(dy)) * 1.4))
    for i in range(steps + 1):
        t = i / steps
        x = x1 + dx * t
        y = y1 + dy * t
        _plot_pt(buf, w, h, x, y, ch, col, y_max)


def _plot_contour_ellipse(buf, w, h, cx, cy, rx, ry, col_outline, col_fill, alpha, y_max=None, fill_ch="░"):
    """Draw a crisp rounded contour with light internal shading."""
    x0 = max(0, int(math.floor(cx - rx - 1)))
    x1 = min(w - 1, int(math.ceil(cx + rx + 1)))
    y0 = max(1, int(math.floor(cy - ry - 1)))
    lim_y = h - 1 if y_max is None else min(h - 1, y_max)
    y1 = min(lim_y, int(math.ceil(cy + ry + 1)))
    if rx <= 0.2 or ry <= 0.2:
        return
    for py in range(y0, y1 + 1):
        ny = (py - cy) / ry
        for px in range(x0, x1 + 1):
            nx = (px - cx) / rx
            d = math.sqrt(nx * nx + ny * ny)
            if 0.72 <= d <= 1.06:
                angle = math.atan2(ny, nx)
                if abs(math.sin(angle)) > 0.78:
                    ch = "─"
                elif (nx > 0 and ny > 0) or (nx < 0 and ny < 0):
                    ch = "/"
                else:
                    ch = "\\"
                # Subtle roundness on top/bottom
                if d > 0.90 and abs(ny) > 0.85:
                    ch = "─"
                buf[py][px] = (ch, (col_outline[0] * alpha, col_outline[1] * alpha, col_outline[2] * alpha))
            elif d < 0.72 and fill_ch:
                shade = 0.55 + 0.45 * (1.0 - d)
                buf[py][px] = (
                    fill_ch,
                    (col_fill[0] * shade * alpha, col_fill[1] * shade * alpha, col_fill[2] * shade * alpha),
                )


def _render_wide_proposal(buf, w, h, cx, ground_y, kneel_t, reach_t, slide_t, t, alpha, y_max):
    """
    Single consistent wide framing (NO zoom, NO close-up cut).
    Clean, crisp outlines + fine internal shading so both people, their
    posture, arms, hair/dress contours, and the ring are immediately sharp.

    Stage 1: kneel_t = 0.0 -> standing facing each other with warm glow.
    Stage 2: kneel_t -> 1.0 -> boy smoothly kneels, extending arm with ring.
    Stage 3: reach_t -> 1.0, slide_t -> 1.0 -> girl extends hand, boy slides
             the ring onto her finger with a golden-pink sparkle halo.
    """
    scale = max(0.85, min(1.25, h / 26.0))
    sway = math.sin(t * 1.9) * 0.25 * scale

    boy_out = (232, 212, 245)
    boy_fill = (108, 92, 138)
    boy_edge = (255, 224, 198)
    girl_out = (255, 195, 225)
    girl_fill = (148, 56, 102)
    girl_hair = (255, 165, 205)

    b_out_a = (boy_out[0] * alpha, boy_out[1] * alpha, boy_out[2] * alpha)
    b_fill_a = (boy_fill[0] * alpha, boy_fill[1] * alpha, boy_fill[2] * alpha)
    b_edge_a = (boy_edge[0] * alpha, boy_edge[1] * alpha, boy_edge[2] * alpha)
    g_out_a = (girl_out[0] * alpha, girl_out[1] * alpha, girl_out[2] * alpha)
    g_fill_a = (girl_fill[0] * alpha, girl_fill[1] * alpha, girl_fill[2] * alpha)
    g_hair_a = (girl_hair[0] * alpha, girl_hair[1] * alpha, girl_hair[2] * alpha)

    # Subtle glowing floor line
    half_floor = int(28 * scale)
    for px in range(max(2, cx - half_floor), min(w - 2, cx + half_floor)):
        if 1 <= ground_y < y_max:
            dist = abs(px - cx) / max(1.0, half_floor)
            gf = (1.0 - dist * dist) * 0.55 * alpha
            buf[ground_y][px] = ("─", (255 * gf, 180 * gf, 210 * gf))

    # Soft warm ambient glow between the couple in Stage 1+
    glow_cy = ground_y - 7.5 * scale
    glow_rx = 11.0 * scale
    glow_ry = 5.5 * scale
    for py in range(max(1, int(glow_cy - glow_ry)), min(y_max, int(glow_cy + glow_ry))):
        for px in range(max(0, int(cx - glow_rx)), min(w, int(cx + glow_rx))):
            if buf[py][px][0] != " ":
                continue
            d = ((px - cx) / glow_rx) ** 2 + ((py - glow_cy) / glow_ry) ** 2
            if d < 1.0 and (px + py) % 3 == 0:
                gf = (1.0 - d) * (0.28 + 0.10 * math.sin(t * 2.5)) * alpha
                buf[py][px] = ("·", (255 * gf, 200 * gf, 180 * gf))

    # ==================== BOY (left side, facing right) ====================
    # Hip drops smoothly when going onto one knee
    bx = cx - (13.0 + 1.0 * kneel_t) * scale
    hip_x = bx - 0.5 * kneel_t * scale
    hip_y = ground_y - (5.8 - 2.6 * kneel_t) * scale
    sh_x = hip_x + (0.4 + 1.2 * kneel_t) * scale
    sh_y = hip_y - (5.1 - 0.4 * kneel_t) * scale
    neck_x = sh_x + 0.3 * kneel_t * scale
    neck_y = sh_y - 0.7 * scale
    head_cx = neck_x + 0.6 * kneel_t * scale
    head_cy = neck_y - 1.9 * scale

    # Legs: smooth interpolation from standing -> crisp one-knee proposal
    # Back leg bends down so the knee rests on the horizon line
    b_knee_x = hip_x - (1.2 + 0.8 * kneel_t) * scale
    b_knee_y = hip_y + (2.8 - 0.1 * kneel_t) * scale
    b_foot_x = hip_x - (1.5 + 4.8 * kneel_t) * scale
    b_foot_y = ground_y - 0.2

    # Front leg steps forward with upright bent knee
    f_knee_x = hip_x + (1.3 + 4.0 * kneel_t) * scale
    f_knee_y = hip_y + (2.8 - 2.4 * kneel_t) * scale
    f_foot_x = hip_x + (1.5 + 4.2 * kneel_t) * scale
    f_foot_y = ground_y - 0.2

    # Tailored trousers with crisp contour + subtle inner fill
    for (kx, ky, fx, fy) in ((b_knee_x, b_knee_y, b_foot_x, b_foot_y), (f_knee_x, f_knee_y, f_foot_x, f_foot_y)):
        _plot_line(buf, w, h, hip_x - 0.7, hip_y, kx - 0.7, ky, "│", b_out_a, y_max)
        _plot_line(buf, w, h, hip_x + 0.7, hip_y, kx + 0.7, ky, "│", b_out_a, y_max)
        _plot_line(buf, w, h, hip_x, hip_y, kx, ky, "▒", b_fill_a, y_max)
        _plot_line(buf, w, h, kx - 0.6, ky, fx - 0.6, fy, "│", b_out_a, y_max)
        _plot_line(buf, w, h, kx + 0.6, ky, fx + 0.6, fy, "│", b_out_a, y_max)
        _plot_line(buf, w, h, kx, ky, fx, fy, "▒", b_fill_a, y_max)
        # Shoe resting cleanly on horizon line
        _plot_line(buf, w, h, fx - 0.5, fy, fx + 1.8, fy, "▄", b_edge_a, y_max)

    # Tailored jacket torso (crisp V-taper outline + fine internal shading)
    torso_rows = max(2, int(round(hip_y - sh_y)))
    for r in range(torso_rows + 1):
        p = r / max(1, torso_rows)
        ty = sh_y + r
        tcx = sh_x + (hip_x - sh_x) * p
        hw = (3.1 - p * 0.9) * scale
        if 1 <= int(round(ty)) < y_max:
            for ox in range(int(-hw) + 1, int(hw)):
                ch = "░" if abs(ox) > hw * 0.45 else "▒"
                _plot_pt(buf, w, h, tcx + ox, ty, ch, b_fill_a, y_max)
            _plot_pt(buf, w, h, tcx - hw, ty, "/", b_out_a, y_max)
            _plot_pt(buf, w, h, tcx + hw, ty, "\\", b_out_a, y_max)
    # Shoulder seam & crisp lapel
    _plot_line(buf, w, h, sh_x - 3.0 * scale, sh_y, sh_x + 3.0 * scale, sh_y, "─", b_out_a, y_max)
    _plot_line(buf, w, h, sh_x + 0.8 * scale, sh_y + 0.3, sh_x + 0.1 * scale, sh_y + 2.4 * scale, "╲", b_edge_a, y_max)

    # Head contour + neat hair crown
    _plot_contour_ellipse(buf, w, h, head_cx, head_cy, 2.3 * scale, 1.55 * scale, boy_out, boy_fill, alpha, y_max, fill_ch="░")
    _plot_line(buf, w, h, head_cx - 2.1 * scale, head_cy - 1.1 * scale, head_cx + 1.4 * scale, head_cy - 1.45 * scale, "▄", b_edge_a, y_max)
    # Back arm resting gently on thigh/waist
    elbow_bx = sh_x - 2.8 * scale
    elbow_by = sh_y + 2.1 * scale
    _plot_line(buf, w, h, sh_x - 2.6 * scale, sh_y + 0.4, elbow_bx, elbow_by, "/", b_out_a, y_max)
    _plot_line(buf, w, h, elbow_bx, elbow_by, hip_x - 0.6 * scale, hip_y - 0.3 * scale, "\\", b_out_a, y_max)

    # Front arm extending smoothly forward with the ring (reaches slightly closer in Stage 3)
    arm_sx = sh_x + 2.2 * scale
    arm_sy = sh_y + 0.5 * scale
    elbow_fx = arm_sx + (2.0 + 2.5 * kneel_t + 0.6 * reach_t) * scale
    elbow_fy = arm_sy + (2.2 - 1.2 * kneel_t) * scale
    b_hand_x = arm_sx + (3.2 + 6.4 * kneel_t + 1.6 * reach_t) * scale
    b_hand_y = arm_sy + (3.4 - 3.0 * kneel_t - 0.2 * reach_t) * scale
    _plot_line(buf, w, h, arm_sx, arm_sy, elbow_fx, elbow_fy, "╲", b_out_a, y_max)
    _plot_line(buf, w, h, arm_sx, arm_sy + 0.5, elbow_fx, elbow_fy + 0.5, "─", b_fill_a, y_max)
    _plot_line(buf, w, h, elbow_fx, elbow_fy, b_hand_x, b_hand_y, "─", b_out_a, y_max)
    _plot_pt(buf, w, h, b_hand_x, b_hand_y, "●", b_edge_a, y_max)

    # ==================== GIRL (right side, facing left) ====================
    gx = cx + 13.0 * scale + sway * 0.3
    g_waist_y = ground_y - 6.2 * scale
    g_sh_y = g_waist_y - 4.2 * scale
    g_head_cy = g_sh_y - 2.3 * scale

    # Graceful flared A-line dress contour with soft internal fold shading
    dress_rows = max(2, int(round((ground_y - 0.4) - g_waist_y)))
    for r in range(dress_rows + 1):
        p = r / max(1, dress_rows)
        py = g_waist_y + r
        wave = math.sin(t * 2.2 + p * 3.0) * 0.35 * p * scale
        hw = (2.1 + p * 5.0) * scale
        if 1 <= int(round(py)) < y_max:
            for ox in range(int(-hw) + 1, int(hw)):
                if abs(ox) < 0.8 or abs(abs(ox) - hw * 0.5) < 0.55:
                    ch = "│"
                else:
                    ch = "░" if p < 0.55 else "▒"
                _plot_pt(buf, w, h, gx + wave + ox, py, ch, g_fill_a, y_max)
            _plot_pt(buf, w, h, gx + wave - hw, py, "/", g_out_a, y_max)
            _plot_pt(buf, w, h, gx + wave + hw, py, "\\", g_out_a, y_max)
    # Dress hem contour
    hem_hw = 7.0 * scale
    _plot_line(buf, w, h, gx - hem_hw, ground_y - 0.3, gx + hem_hw, ground_y - 0.3, "─", g_out_a, y_max)

    # Slender waist & bodice outline
    bodice_rows = max(2, int(round(g_waist_y - g_sh_y)))
    for r in range(bodice_rows + 1):
        p = r / max(1, bodice_rows)
        py = g_sh_y + r
        hw = (2.5 - 0.5 * math.sin(p * math.pi * 0.8)) * scale
        if 1 <= int(round(py)) < y_max:
            for ox in range(int(-hw) + 1, int(hw)):
                _plot_pt(buf, w, h, gx + ox, py, "▒", g_fill_a, y_max)
            _plot_pt(buf, w, h, gx - hw, py, "\\", g_out_a, y_max)
            _plot_pt(buf, w, h, gx + hw, py, "/", g_out_a, y_max)
    _plot_line(buf, w, h, gx - 2.3 * scale, g_sh_y, gx + 2.3 * scale, g_sh_y, "─", g_out_a, y_max)

    # Head contour + flowing long hair contour cascading past her shoulders
    _plot_contour_ellipse(buf, w, h, gx - 0.2 * scale, g_head_cy, 2.2 * scale, 1.5 * scale, girl_out, girl_fill, alpha, y_max, fill_ch="░")
    _plot_line(buf, w, h, gx - 1.7 * scale, g_head_cy - 1.15 * scale, gx + 2.0 * scale, g_head_cy - 1.0 * scale, "▄", g_hair_a, y_max)
    _plot_line(buf, w, h, gx + 1.8 * scale, g_head_cy - 0.4 * scale, gx + 3.2 * scale + sway * 0.4, g_head_cy + 4.3 * scale, ")", g_hair_a, y_max)
    _plot_line(buf, w, h, gx + 1.2 * scale, g_head_cy + 0.1 * scale, gx + 2.4 * scale + sway * 0.4, g_head_cy + 4.1 * scale, "░", g_hair_a, y_max)

    # Girl's arm: relaxed -> raised softly in Stage 2 -> extended toward his hand in Stage 3
    g_arm_sx = gx - 2.0 * scale
    g_arm_sy = g_sh_y + 0.5 * scale
    g_elbow_x = g_arm_sx - (1.8 + 2.4 * reach_t) * scale
    g_elbow_y = g_arm_sy + (2.4 - 0.6 * kneel_t - 0.4 * reach_t) * scale
    g_hand_x = g_arm_sx - (2.6 + 1.6 * kneel_t + 6.4 * reach_t) * scale
    g_hand_y = g_arm_sy + (3.4 - 2.0 * kneel_t + 0.2 * reach_t) * scale
    _plot_line(buf, w, h, g_arm_sx, g_arm_sy, g_elbow_x, g_elbow_y, "/", g_out_a, y_max)
    _plot_line(buf, w, h, g_elbow_x, g_elbow_y, g_hand_x, g_hand_y, "─", g_out_a, y_max)
    _plot_pt(buf, w, h, g_hand_x, g_hand_y, "●", g_out_a, y_max)

    # ==================== CRISP SPARKLING RING & HALO ====================
    if kneel_t > 0.15:
        ring_a = min(1.0, (kneel_t - 0.15) / 0.40) * alpha
        # Ring moves smoothly from his outstretched hand onto her extended finger in Stage 3
        e_slide = slide_t * slide_t * (3.0 - 2.0 * slide_t)
        target_rx = g_hand_x - 0.8
        target_ry = g_hand_y - 0.4
        start_rx = b_hand_x + 1.0
        start_ry = b_hand_y - 0.8
        rx = start_rx + (target_rx - start_rx) * e_slide
        ry = start_ry + (target_ry - start_ry) * e_slide

        glint = 0.78 + 0.22 * math.sin(t * 7.8)
        gold_col = (255 * ring_a * glint, 215 * ring_a * glint, 115 * ring_a * glint)
        gem_col = (255 * ring_a, 252 * ring_a, 255 * ring_a)

        # Sharp, clearly visible golden band + bright diamond glint
        _plot_pt(buf, w, h, rx, ry, "◈", gem_col, y_max)
        _plot_pt(buf, w, h, rx, ry + 1, "◯", gold_col, y_max)
        _plot_pt(buf, w, h, rx, ry - 1, "✦", gem_col, y_max)

        # Subtle halo of golden-pink sparkles radiating outward once ring slides on
        halo_count = 6 if slide_t < 0.25 else 18
        for k in range(halo_count):
            ang = (k / halo_count) * 2.0 * math.pi + t * 0.45
            if slide_t < 0.25:
                rad = 2.6 + (k % 2) * 1.4
                ha = ring_a * (0.45 + 0.55 * max(0.0, math.sin(t * 6.0 + k)))
            else:
                burst = min(1.0, (slide_t - 0.25) / 0.75)
                rad = 2.4 + burst * (7.5 + (k % 3) * 2.2)
                ha = ring_a * (0.40 + 0.60 * max(0.0, math.sin(t * 5.8 + k * 0.9)))
            spx = rx + math.cos(ang) * rad * 1.85
            spy = ry + math.sin(ang) * rad * 0.62
            ix, iy = int(round(spx)), int(round(spy))
            if 1 <= iy < y_max and 0 <= ix < w and buf[iy][ix][0] == " ":
                ch = ("✦", "✧", "*", "·")[k % 4]
                scol = (255, 224, 145) if k % 2 == 0 else (255, 180, 220)
                buf[iy][ix] = (ch, (scol[0] * ha, scol[1] * ha, scol[2] * ha))


def ring_proposal_animation(drops, w, h, audio):
    cx, cy = w // 2, h // 2

    # Pause orchestra.mp3 and play love_story_clip.mp3
    ok, err = audio.switch_to_love_story()
    if not ok and err:
        buf = build_frame_buffer(w, h)
        draw_top_counter(buf, w, h)
        put_text(buf, w, h, cy, f"[Audio Error] {err}", (255, 110, 120))
        render_buffer(buf)
        time.sleep(2.0)

    total_duration = 25.0
    if audio.love_story_sound is not None:
        try:
            clip_len = audio.love_story_sound.get_length()
            if 5.0 <= clip_len <= 40.0:
                total_duration = clip_len
        except Exception:
            pass

    lyric_y = max(h - 4, 18)
    ground_y = lyric_y - 3

    start_time = time.perf_counter()
    try:
        while True:
            elapsed = time.perf_counter() - start_time
            if elapsed >= total_duration:
                break

            fade_in = min(1.0, elapsed / 1.0)
            fade_out = min(1.0, (total_duration - elapsed) / 1.2)
            master_alpha = fade_in * fade_out

            buf = build_frame_buffer(w, h)
            for d in drops[:18]:
                d.step(w, h)
                d.draw(buf, w, h, intensity=0.10 * master_alpha)

            draw_top_counter(buf, w, h)

            # Single consistent wide framing across all 3 stages (NO zoom):
            # Stage 1 (0..6s): standing facing each other
            # Stage 2 (6..14s): boy smoothly kneels & holds up sparkling ring
            # Stage 3 (14..25s): girl extends hand, boy slides ring on + sparkle halo
            kneel_raw = (elapsed - 6.0) / 4.2
            kneel_t = max(0.0, min(1.0, kneel_raw))
            kneel_eased = kneel_t * kneel_t * (3.0 - 2.0 * kneel_t)

            reach_raw = (elapsed - 13.5) / 2.6
            reach_t = max(0.0, min(1.0, reach_raw))
            reach_eased = reach_t * reach_t * (3.0 - 2.0 * reach_t)

            slide_raw = (elapsed - 16.0) / 3.8
            slide_t = max(0.0, min(1.0, slide_raw))

            _render_wide_proposal(
                buf, w, h, cx, ground_y,
                kneel_eased, reach_eased, slide_t,
                elapsed, master_alpha, y_max=lyric_y - 1,
            )

            # Clean centered "Marry me" caption fades in as the ring slides on
            if elapsed >= 15.5:
                cap_fade = min(1.0, (elapsed - 15.5) / 1.4)
                cap_pulse = 0.88 + 0.12 * math.sin((elapsed - 15.5) * 3.6)
                cap_alpha = cap_fade * cap_pulse * master_alpha
                put_text(
                    buf,
                    w,
                    h,
                    lyric_y,
                    PROPOSAL_CAPTION,
                    (255 * cap_alpha, 212 * cap_alpha, 228 * cap_alpha),
                )

            render_buffer(buf)
            time.sleep(0.05)
    finally:
        # Stop love_story_clip.mp3 and resume orchestra.mp3
        audio.resume_orchestra()


def scene_ring_proposal(drops, w, h, audio):
    ring_proposal_animation(drops, w, h, audio)


# -----------------------------------------------------------------
# SCENE 5: "I LOVE YOU" Reveal + Pulsing ASCII Heart & Phrases
# -----------------------------------------------------------------
def scene_heart_and_phrases(drops, w, h):
    cx, cy = w // 2, h // 2
    mini_hearts = []

    ily_top = text_to_points("I LOVE", scale_x=1, scale_y=1)
    ily_bot = text_to_points("YOU", scale_x=1, scale_y=1)

    # Part A (~3s): "I LOVE YOU" glowing pink reveal
    for frame in range(60):
        buf = build_frame_buffer(w, h)
        t = frame / 60.0
        alpha = math.sin(t * math.pi) ** 0.65

        for d in drops:
            d.step(w, h)
            d.draw(buf, w, h, intensity=0.22)
        draw_top_counter(buf, w, h)

        for px, py in ily_top:
            x, y = cx + px, cy + py - 3
            if 0 <= x < w and 1 <= y < h:
                buf[y][x] = (
                    "█",
                    (255 * alpha, (165 + 55 * math.sin(frame * 0.2)) * alpha, 205 * alpha),
                )

        for px, py in ily_bot:
            x, y = cx + px, cy + py + 4
            if 0 <= x < w and 1 <= y < h:
                buf[y][x] = (
                    "█",
                    (255 * alpha, (115 + 55 * math.cos(frame * 0.2)) * alpha, 225 * alpha),
                )

        render_buffer(buf)
        time.sleep(0.05)

    # Part B (~7.4s): Pulsing ASCII Heart + Multilingual Phrases
    total_heart_frames = 135
    scale_x = min(w * 0.36, h * 0.80)
    scale_y = scale_x * 0.48

    for frame in range(total_heart_frames):
        buf = build_frame_buffer(w, h)
        fade_in = min(1.0, frame / 20.0)
        fade_out = min(1.0, (total_heart_frames - frame) / 18.0)
        master_alpha = fade_in * fade_out

        pulse = 1.0 + 0.04 * math.sin(frame * 0.26)
        sx = scale_x * pulse
        sy = scale_y * pulse

        for d in drops:
            d.step(w, h)
            d.draw(buf, w, h, intensity=0.35 * master_alpha)
        draw_top_counter(buf, w, h)

        for y in range(1, h):
            ny = (y - cy) / sy
            if abs(ny) > 1.35:
                continue
            for x in range(w):
                nx = (x - cx) / sx
                if abs(nx) > 1.35:
                    continue
                inside, val = inside_heart(nx, ny)
                if inside:
                    dist_glow = max(0.0, min(1.0, 1.0 - abs(val) * 0.9))
                    top_shine = max(0.0, -ny * 0.52)
                    shimmer = 0.82 + 0.18 * math.sin(nx * 5 + frame * 0.22)

                    r = (155 + 100 * (dist_glow * 0.6 + top_shine)) * shimmer * master_alpha
                    g = (30 + 135 * (top_shine * 0.75 + dist_glow * 0.25)) * shimmer * master_alpha
                    b = (70 + 145 * (top_shine * 0.6 + dist_glow * 0.3)) * shimmer * master_alpha
                    buf[y][x] = (random.choice(ASCII_CHARS), (r, g, b))

        if frame > 20:
            ca = min(1.0, (frame - 20) / 15.0) * master_alpha
            for px, py in ily_top:
                x, y = cx + px, cy + py - 2
                if 0 <= x < w and 1 <= y < h:
                    buf[y][x] = ("█", (255 * ca, 240 * ca, 250 * ca))
            for px, py in ily_bot:
                x, y = cx + px, cy + py + 4
                if 0 <= x < w and 1 <= y < h:
                    buf[y][x] = ("█", (255 * ca, 230 * ca, 245 * ca))

        if frame > 14:
            visible_count = min(len(LOVE_PHRASES), (frame - 12) // 6)
            for idx in range(visible_count):
                phrase, rx, ry = LOVE_PHRASES[idx]
                px = int(cx + rx * sx - len(phrase) // 2)
                py = int(cy + ry * sy)
                p_col = (255 * master_alpha, 215 * master_alpha, 240 * master_alpha)
                for i, ch in enumerate(phrase):
                    if 0 <= px + i < w and 1 <= py < h:
                        buf[py][px + i] = (ch, p_col)

        if frame > 45 and random.random() < 0.22:
            mini_hearts.append(MiniHeart(w, h))
        for mh in mini_hearts[:]:
            mh.step()
            mh.draw(buf, w, h)
            if mh.life <= 0:
                mini_hearts.remove(mh)

        render_buffer(buf)
        time.sleep(0.055)


# -----------------------------------------------------------------
# SCENE 6: Layered Glowing Sky Lanterns (ADYA KIMOTHI) + Heartbeat
# -----------------------------------------------------------------
def compute_lantern_layout(text, term_w):
    """
    Compute (lantern_w, gap, space_gap, total_w, start_x) so every character
    lantern in LANTERN_TEXT fits cleanly on a single row with a word gap.
    """
    for lw, gap, space_gap in ((9, 1, 6), (7, 1, 4), (5, 1, 3), (4, 1, 2)):
        total_w = 0
        for i, ch in enumerate(text):
            total_w += space_gap if ch == " " else lw
            if i < len(text) - 1:
                total_w += gap
        if total_w <= term_w - 4:
            return lw, gap, space_gap, total_w, (term_w - total_w) // 2
    lw, gap, space_gap = 3, 1, 2
    total_w = sum((space_gap if ch == " " else lw) + gap for ch in text) - gap
    return lw, gap, space_gap, total_w, max(0, (term_w - total_w) // 2)


def scene_lanterns_and_heartbeat(w, h):
    cx, cy = w // 2, h // 2
    stars = [
        (
            random.randint(0, w - 1),
            random.randint(1, h - 1),
            random.uniform(0, 6.28),
            random.choice([".", "·", "⋆", "✦"]),
            random.uniform(0.08, 0.18),
        )
        for _ in range(max(36, w // 2))
    ]

    lw, gap, space_gap, _total_w, start_x = compute_lantern_layout(LANTERN_TEXT, w)
    inner = max(1, lw - 2)
    mid_inner = inner // 2

    # Gentle natural vertical staggering so the row feels airborne & floating
    stagger_pattern = (0.0, -2.0, -0.8, -1.8, -0.2, -1.6, -0.4, -2.2, -0.6, -1.7, 0.0)
    lantern_slots = []
    cur_x = start_x
    letter_idx = 0
    for idx, ch in enumerate(LANTERN_TEXT):
        if ch == " ":
            cur_x += space_gap + gap
            continue
        lantern_slots.append(
            {
                "char": ch.upper(),
                "x": cur_x,
                "stagger_y": stagger_pattern[letter_idx % len(stagger_pattern)],
                "phase": letter_idx * 0.78,
                "bob_amp": 0.95 if lw >= 7 else 0.65,
                "sway_amp": 1.1 if lw >= 7 else 0.6,
            }
        )
        cur_x += lw + gap
        letter_idx += 1

    # Soft trailing warm embers/sparks drifting downward below the lanterns
    embers = []
    flame_chars = ("▲", "●", "·")
    total_frames = 195
    start_base_y = h - 9
    end_base_y = max(5, cy - 6)

    for frame in range(total_frames):
        buf = build_frame_buffer(w, h)
        fade_in = min(1.0, frame / 24.0)
        fade_out = min(1.0, (total_frames - frame) / 24.0)
        master_alpha = fade_in * fade_out

        # Calm field of twinkling stars in the dark night sky
        for sx, sy, phase, sch, speed in stars:
            tw = (0.25 + 0.75 * max(0.0, math.sin(frame * speed + phase))) * master_alpha
            scol = (220 * tw, 215 * tw, 255 * tw) if sch != "✦" else (255 * tw, 232 * tw, 210 * tw)
            buf[sy][sx] = (sch, scol)

        # Main row of rounded sky lanterns carrying ADYA KIMOTHI
        rise_p = min(1.0, frame / 105.0)
        rise_eased = 1.0 - (1.0 - rise_p) ** 2.4
        base_y = start_base_y + (end_base_y - start_base_y) * rise_eased

        for lt in lantern_slots:
            bob_y = math.sin(frame * 0.095 + lt["phase"]) * lt["bob_amp"]
            sway_x = math.sin(frame * 0.065 + lt["phase"] * 1.1) * lt["sway_amp"]
            ly = int(round(base_y + lt["stagger_y"] + bob_y))
            lx = int(round(lt["x"] + sway_x))

            # Animated flame warmth pulsing from inside the rounded lantern
            warm_pulse = 0.80 + 0.20 * math.sin(frame * 0.40 + lt["phase"])
            flame_idx = int((frame * 0.42 + lt["phase"]) % len(flame_chars))
            flame_ch = flame_chars[flame_idx]

            # Rich warm vertical gradient:
            # amber-rose top -> soft peach-gold mid -> bright golden-yellow bottom
            rim_col = (182 * master_alpha, 96 * master_alpha, 62 * master_alpha)
            upper_side_col = (218 * master_alpha * warm_pulse, 114 * master_alpha * warm_pulse, 96 * master_alpha)
            upper_paper_col = (226 * master_alpha * warm_pulse, 118 * master_alpha * warm_pulse, 108 * master_alpha)
            mid_side_col = (242 * master_alpha * warm_pulse, 162 * master_alpha * warm_pulse, 104 * master_alpha)
            mid_paper_col = (248 * master_alpha * warm_pulse, 184 * master_alpha * warm_pulse, 118 * master_alpha)
            low_side_col = (255 * master_alpha * warm_pulse, 198 * master_alpha * warm_pulse, 106 * master_alpha)
            low_paper_col = (255 * master_alpha * warm_pulse, 214 * master_alpha * warm_pulse, 112 * master_alpha)
            letter_col = (255 * master_alpha, 252 * master_alpha, 236 * master_alpha)
            flame_core_col = (255 * master_alpha, 252 * master_alpha, 200 * master_alpha)
            flame_halo_col = (255 * master_alpha * warm_pulse, 224 * master_alpha * warm_pulse, 118 * master_alpha)

            # Row 0: Rounded top dome rim (tapered inward by 1 char on each side)
            if 1 <= ly < h and inner >= 3:
                top_str = "╭" + "─" * (inner - 2) + "╮"
                put_text(buf, w, h, ly, top_str, rim_col, x=lx + 1)
            elif 1 <= ly < h:
                put_text(buf, w, h, ly, "╭" + "─" * inner + "╮", rim_col, x=lx)

            # Row 1: Upper rounded paper covering (deeper amber-rose)
            if 1 <= ly + 1 < h:
                _plot_pt(buf, w, h, lx, ly + 1, "/", upper_side_col)
                for ox in range(inner):
                    _plot_pt(buf, w, h, lx + 1 + ox, ly + 1, "░", upper_paper_col)
                _plot_pt(buf, w, h, lx + lw - 1, ly + 1, "\\", upper_side_col)

            # Row 2: Wide rounded middle paper covering (soft peach-gold + crisp letter)
            if 1 <= ly + 2 < h:
                _plot_pt(buf, w, h, lx, ly + 2, "│", mid_side_col)
                for ox in range(inner):
                    if ox == mid_inner:
                        _plot_pt(buf, w, h, lx + 1 + ox, ly + 2, lt["char"], letter_col)
                    else:
                        _plot_pt(buf, w, h, lx + 1 + ox, ly + 2, "▒", mid_paper_col)
                _plot_pt(buf, w, h, lx + lw - 1, ly + 2, "│", mid_side_col)

            # Row 3: Tapered lower paper covering (bright golden-yellow wrapping inner flame)
            if 1 <= ly + 3 < h:
                _plot_pt(buf, w, h, lx, ly + 3, "\\", low_side_col)
                for ox in range(inner):
                    dist_f = abs(ox - mid_inner)
                    if dist_f == 0:
                        _plot_pt(buf, w, h, lx + 1 + ox, ly + 3, flame_ch, flame_core_col)
                    elif dist_f == 1 and inner >= 3:
                        _plot_pt(buf, w, h, lx + 1 + ox, ly + 3, "▒", flame_halo_col)
                    else:
                        _plot_pt(buf, w, h, lx + 1 + ox, ly + 3, "░", low_paper_col)
                _plot_pt(buf, w, h, lx + lw - 1, ly + 3, "/", low_side_col)

            # Row 4: Rounded bottom rim (tapered inward by 1 char on each side)
            if 1 <= ly + 4 < h and inner >= 3:
                bot_str = "╰" + "─" * (inner - 2) + "╯"
                put_text(buf, w, h, ly + 4, bot_str, rim_col, x=lx + 1)
            elif 1 <= ly + 4 < h:
                put_text(buf, w, h, ly + 4, "╰" + "─" * inner + "╯", rim_col, x=lx)

            # Spawn subtle trailing warm embers drifting down below each lantern
            if random.random() < 0.22:
                embers.append(
                    {
                        "x": float(lx + lw // 2 + random.uniform(-0.8, 0.8)),
                        "y": float(ly + 5),
                        "vx": random.uniform(-0.08, 0.08),
                        "vy": random.uniform(0.10, 0.24),
                        "life": random.uniform(0.75, 1.0),
                        "ch": random.choice(("·", "•", "⋆")),
                    }
                )

        # Update & draw drifting warm embers
        for emb in embers[:]:
            emb["x"] += emb["vx"]
            emb["y"] += emb["vy"]
            emb["life"] -= 0.045
            if emb["life"] <= 0 or emb["y"] >= h:
                embers.remove(emb)
                continue
            ex, ey = int(round(emb["x"])), int(round(emb["y"]))
            if 1 <= ey < h and 0 <= ex < w and buf[ey][ex][0] == " ":
                ea = emb["life"] * master_alpha
                buf[ey][ex] = (emb["ch"], (255 * ea, 175 * ea, 92 * ea))

        # Center double-beat (lub-dub) pulsing heart + POEM_LINE beneath lanterns
        beat_t = (frame % 26) / 26.0
        beat = 0.0
        if beat_t < 0.16:
            beat = math.sin((beat_t / 0.16) * math.pi)
        elif 0.22 < beat_t < 0.36:
            beat = 0.72 * math.sin(((beat_t - 0.22) / 0.14) * math.pi)

        heart_y = min(h - 4, int(round(end_base_y)) + 8)
        heart_str = "♥   ♥   ♥" if beat > 0.65 else "    ♥    "
        h_col = (
            (230 + 25 * beat) * master_alpha,
            (55 + 95 * beat) * master_alpha,
            (115 + 90 * beat) * master_alpha,
        )
        put_text(buf, w, h, heart_y, heart_str, h_col)

        poem_alpha = min(1.0, max(0.0, (frame - 16) / 20.0)) * master_alpha
        put_text(
            buf,
            w,
            h,
            min(h - 2, heart_y + 2),
            POEM_LINE,
            (255 * poem_alpha, 224 * poem_alpha, 236 * poem_alpha),
        )

        draw_top_counter(buf, w, h)
        render_buffer(buf)
        time.sleep(0.055)


# -----------------------------------------------------------------
# SCENE 7: Native .mp4 Video Playback (ffplay with os.startfile fallback)
# -----------------------------------------------------------------
def scene_video_native(video_path, audio):
    if not video_path or not os.path.isfile(video_path):
        print(f"[Error] Video file not found: {video_path}")
        time.sleep(2.0)
        return

    w, h = get_term_size()
    buf = build_frame_buffer(w, h)
    draw_top_counter(buf, w, h)
    put_text(buf, w, h, h // 2, "Playing our moment...", (255, 210, 228))
    render_buffer(buf)

    # Pause orchestra.mp3 so the video's native audio plays cleanly
    audio.pause_orchestra()
    try:
        ffplay_exe = shutil.which("ffplay")
        if ffplay_exe:
            subprocess.run(
                [ffplay_exe, "-autoexit", "-fs", "-loglevel", "quiet", video_path],
                stdin=subprocess.DEVNULL,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                check=False,
            )
        elif os.name == "nt" and hasattr(os, "startfile"):
            os.startfile(video_path)
            sys.stdout.write(SHOW_CURSOR + RESET + "\n")
            sys.stdout.flush()
            input("Press Enter after the video finishes...")
        else:
            print(f"[Error] Neither ffplay nor os.startfile is available to play {video_path}.")
            time.sleep(2.0)
    except Exception as exc:
        print(f"[Error] Could not play video file ({exc}).")
        time.sleep(2.0)
    finally:
        sys.stdout.write(HIDE_CURSOR + CLEAR)
        sys.stdout.flush()
        audio.unpause_orchestra()


# -----------------------------------------------------------------
# SCENE 8: Multi-Stage Firework Sparkle Finale
# -----------------------------------------------------------------
def scene_firework_finale(drops, w, h):
    cx, cy = w // 2, h // 2
    target_pts, subtitle_offset = smart_wrap_points(FINALE_TEXT, w)
    random.shuffle(target_pts)

    palette = [
        (255, 192, 203),  # soft pink
        (255, 105, 180),  # hot rose
        (255, 223, 186),  # rose gold
        (255, 248, 252),  # warm white
        (238, 130, 238),  # violet pink
        (175, 230, 255),  # ice sparkle
    ]

    # Stage 1: Ascending firework rockets before the main burst
    rockets = [
        (cx - w // 4, h - 2, cy - h // 5, (255, 190, 215)),
        (cx, h - 2, cy - 2, (255, 225, 175)),
        (cx + w // 4, h - 2, cy - h // 5, (220, 160, 255)),
    ]
    for frame in range(18):
        prog = frame / 17.0
        buf = build_frame_buffer(w, h)
        draw_top_counter(buf, w, h)
        for rx, start_y, end_y, col in rockets:
            ry = int(round(start_y + (end_y - start_y) * prog))
            if 1 <= ry < h and 0 <= rx < w:
                buf[ry][rx] = ("✦", col)
                for trail in range(1, 5):
                    ty = ry + trail
                    if 1 <= ty < h:
                        f = 1.0 - trail / 5.0
                        buf[ty][rx] = ("|", (col[0] * f, col[1] * f, col[2] * f))
        render_buffer(buf)
        time.sleep(0.035)

    # Stage 2: Explosive multi-center burst (~1.3s)
    burst_centers = [
        (cx, cy),
        (cx - w // 4, cy - h // 5),
        (cx + w // 4, cy - h // 5),
    ]
    sparks = []
    for i, (tx, ty) in enumerate(target_pts):
        bx, by = burst_centers[i % len(burst_centers)]
        sparks.append(SparkParticle(bx, by, cx + tx, cy + ty - 1, random.choice(palette)))

    for frame in range(32):
        buf = build_frame_buffer(w, h)
        draw_top_counter(buf, w, h)
        for s in sparks:
            s.step(mode="burst")
            ix, iy = int(s.x), int(s.y)
            if 0 <= ix < w and 1 <= iy < h:
                c = tuple(v * min(1.0, s.life * 1.2) for v in s.color)
                buf[iy][ix] = (s.char, c)
        render_buffer(buf)
        time.sleep(0.04)

    # Stage 3: Sparkles gather into auto-wrapped block-letter FINALE_TEXT
    for frame in range(125):
        buf = build_frame_buffer(w, h)
        for d in drops[:16]:
            d.step(w, h)
            d.draw(buf, w, h, intensity=0.14)

        draw_top_counter(buf, w, h)

        for s in sparks:
            s.step(mode="gather")
            ix, iy = int(round(s.x)), int(round(s.y))
            if 0 <= ix < w and 1 <= iy < h:
                dist = math.hypot(s.tx - s.x, s.ty - s.y)
                twinkle = 0.80 + 0.20 * math.sin(frame * 0.35 + s.tx * 0.6)
                c = tuple(min(255, v * twinkle) for v in s.color)
                if dist < 1.2:
                    ch = random.choice(["✦", "✧"]) if random.random() < 0.04 else "█"
                else:
                    ch = s.char
                buf[iy][ix] = (ch, c)

        if frame > 25:
            sub_alpha = min(1.0, (frame - 25) / 18.0)
            sub_y = min(h - 4, cy + subtitle_offset)
            put_text(
                buf,
                w,
                h,
                sub_y,
                SUBTITLE_TEXT,
                (255 * sub_alpha, 215 * sub_alpha, 230 * sub_alpha),
            )
            counter_y = min(h - 2, sub_y + 2)
            put_text(
                buf,
                w,
                h,
                counter_y,
                f"♥ {get_elapsed_str()} ♥",
                (255 * sub_alpha, 190 * sub_alpha, 215 * sub_alpha),
            )

        render_buffer(buf)
        time.sleep(0.05)


def run_show():
    audio = AudioManager(ORCHESTRA_PATH, LOVE_STORY_PATH)
    audio.start_orchestra()

    startup_messages = list(audio.warnings)
    if not os.path.isfile(VIDEO_PATH):
        startup_messages.append(
            f"[Error] Missing video file: {VIDEO_PATH} (Scene 7 will show an error)."
        )

    if startup_messages:
        for msg in startup_messages:
            print(msg)
        time.sleep(2.2)

    w, h = get_term_size()
    sys.stdout.write(HIDE_CURSOR + CLEAR)
    sys.stdout.flush()

    drops = [RainDrop(w, h) for _ in range(int(w * 0.55))]

    try:
        # Scene 1: Typewriter Intro
        scene_typewriter_intro(drops, w, h)

        # Scene 2: Interactive Question 1 ("Will you be mine?")
        scene_question_1(drops, w, h)

        # Scene 3: Interactive Question 2 ("Do you want a ring?")
        scene_question_2(drops, w, h)

        # Scene 4: 3D-Shaded Ring Proposal + Love Story Audio
        scene_ring_proposal(drops, w, h, audio)

        # Scene 5: "I LOVE YOU" + Pulsing ASCII Heart & Multilingual Phrases
        scene_heart_and_phrases(drops, w, h)

        # Scene 6: Floating Love Lanterns & Heartbeat + Poem Line
        scene_lanterns_and_heartbeat(w, h)

        # Scene 7: Native .mp4 Video Playback via ffplay (pauses/resumes orchestra)
        scene_video_native(VIDEO_PATH, audio)

        # Scene 8: Multi-Stage Firework Sparkle Finale
        scene_firework_finale(drops, w, h)

        sys.stdout.write("\n")

    except KeyboardInterrupt:
        pass
    finally:
        audio.stop()
        sys.stdout.write(SHOW_CURSOR + RESET + "\n")
        sys.stdout.flush()


def main():
    run_show()


if __name__ == "__main__":
    main()
