"""Animated GIFs for the README.

Run with a Python that has Pillow installed:
    python make_readme_gifs.py
Writes banner.gif, process.gif and chat.gif into docs/assets/. Frames are drawn
at twice their size and scaled down, for smooth text and shapes.
"""
import math
import re
import os

from PIL import Image, ImageDraw, ImageFont

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets")
FONT_DIR = "/System/Library/Fonts/Supplemental/"
ROUNDED = FONT_DIR + "Arial Rounded Bold.ttf"
REGULAR = FONT_DIR + "Arial.ttf"
BOLD = FONT_DIR + "Arial Bold.ttf"
S = 2  # supersampling factor

# Palette
BLUSH = (255, 238, 246)
LAVENDER = (241, 230, 255)
PINK = (255, 79, 154)
HOT = (226, 33, 120)
ROSE = (255, 160, 204)
PALE = (255, 214, 233)
LILAC = (176, 132, 255)
PALE_LILAC = (226, 211, 255)
PEACH = (255, 190, 170)
PLUM = (74, 25, 66)
WHITE = (255, 255, 255)


def font(path, size):
    return ImageFont.truetype(path, int(size * S))


def mix(a, b, t):
    return tuple(int(round(a[i] + (b[i] - a[i]) * t)) for i in range(3))


def gradient(w, h, c1, c2, phase=0.0):
    """A diagonal gradient that drifts with the phase, for a seamless loop."""
    img = Image.new("RGB", (w, h))
    px = img.load()
    for x in range(0, w, 2):
        for y in range(0, h, 2):
            t = 0.5 + 0.5 * math.sin((x + y * 0.6) / w * math.pi * 1.3 + phase)
            c = mix(c1, c2, t)
            px[x, y] = c
            if x + 1 < w:
                px[x + 1, y] = c
            if y + 1 < h:
                px[x, y + 1] = c
                if x + 1 < w:
                    px[x + 1, y + 1] = c
    return img


def wrap(text, f, width):
    words, lines, line = text.split(), [], ""
    for w in words:
        trial = (line + " " + w).strip()
        if f.getlength(trial) <= width:
            line = trial
        else:
            lines.append(line)
            line = w
    lines.append(line)
    return lines


def save(frames, name, duration):
    """Quantize all frames to one shared palette, so colours do not flicker."""
    sample = Image.new("RGB", (frames[0].width, frames[0].height * 4))
    for i, k in enumerate(range(0, len(frames), max(1, len(frames) // 4))):
        if i < 4:
            sample.paste(frames[k], (0, frames[0].height * i))
    pal = sample.quantize(colors=160, method=Image.Quantize.MEDIANCUT)
    out = [f.quantize(palette=pal, dither=Image.Dither.NONE) for f in frames]
    path = os.path.join(OUT, name)
    out[0].save(path, save_all=True, append_images=out[1:], duration=duration, loop=0,
                optimize=True, disposal=1)
    print(f"{name}: {len(frames)} frames, {os.path.getsize(path) / 1024:.0f} KB")


def finish(img, w, h):
    return img.resize((w, h), Image.LANCZOS)


# ---------------------------------------------------------------------------
# Banner: the name, with question marks rising and turning into exclamations
# ---------------------------------------------------------------------------
def banner():
    W, H, N = 1200, 300, 40
    w, h = W * S, H * S
    glyphs = [(0.06, 0.1, 34, PINK), (0.14, 0.55, 26, LILAC), (0.22, 0.3, 40, ROSE),
              (0.79, 0.2, 38, PINK), (0.86, 0.7, 28, LILAC), (0.94, 0.45, 34, ROSE),
              (0.30, 0.85, 22, PEACH), (0.70, 0.9, 24, PEACH), (0.03, 0.75, 22, LILAC),
              (0.97, 0.05, 22, PINK)]
    title_f, sub_f, chip_f = font(ROUNDED, 104), font(REGULAR, 27), font(BOLD, 17)
    frames = []
    for k in range(N):
        t = k / N
        img = gradient(w, h, BLUSH, LAVENDER, 2 * math.pi * t)
        d = ImageDraw.Draw(img)
        for gx, gy, size, col in glyphs:
            y = (gy - t) % 1.0               # rises, wraps around seamlessly
            ch = "?" if y > 0.45 else "!"    # a question becomes an explanation
            fade = min(1.0, min(y, 1 - y) * 5)
            c = mix(BLUSH, col, fade)
            f = font(ROUNDED, size)
            d.text((gx * w, y * h), ch, font=f, fill=c, anchor="mm")
        # title with a soft offset shadow
        cx, cy = w / 2, h * 0.40
        d.text((cx + 5 * S, cy + 5 * S), "DExOnto", font=title_f, fill=PALE_LILAC, anchor="mm")
        d.text((cx, cy), "DExOnto", font=title_f, fill=PINK, anchor="mm")
        d.text((cx, h * 0.68), "an ontology of explanations that support people's decisions",
               font=sub_f, fill=PLUM, anchor="mm")
        # chips
        chips = ["UFO-grounded", "OntoUML · Tonto", "OWL 2 · gUFO", "CC BY 4.0"]
        widths = [chip_f.getlength(c) + 28 * S for c in chips]
        x = w / 2 - (sum(widths) + 12 * S * (len(chips) - 1)) / 2
        for c, cw in zip(chips, widths):
            pulse = 0.5 + 0.5 * math.sin(2 * math.pi * t + x / w * 6)
            fill = mix(PALE, ROSE, 0.35 * pulse)
            d.rounded_rectangle([x, h * 0.80, x + cw, h * 0.80 + 34 * S], radius=17 * S,
                                fill=fill)
            d.text((x + cw / 2, h * 0.80 + 17 * S), c, font=chip_f, fill=HOT, anchor="mm")
            x += cw + 12 * S
        frames.append(finish(img, W, H))
    save(frames, "banner.gif", 80)


# ---------------------------------------------------------------------------
# Process: the explanation process, one step at a time
# ---------------------------------------------------------------------------
STEPS = [
    ("situation", "DecisionContext", "The context already contains one or more explanation triggers."),
    ("situation", "ExplanationTrigger", "A conflict, knowledge gap or surprise becomes effective in deliberation."),
    ("event", "Deliberation", "It evaluates the options and creates an ExplanationNeed from its triggers."),
    ("subkind", "ExplanationNeed", "The need concerns a why-question with topic, contrast and relevant aspects."),
    ("event", "AskForExplanation", "The seeking intention is manifested; the ask poses the question and is received."),
    ("subkind", "SupportIntention", "The received request gives rise to an intention to meet one or more ExplanationRequirements."),
    ("subkind", "PragmaticExplanation", "It answers the question, terminates the need and support intention, and creates a state."),
]


def wrap_camel(name, f, width):
    """Break a CamelCase class name between its words when it is too wide."""
    lines = [""]
    for part in re.findall(r"[A-Z][a-z]*|[^A-Z]+", name):
        if lines[-1] and f.getlength(lines[-1] + part) > width:
            lines.append(part)
        else:
            lines[-1] += part
    return lines


def process():
    W, H = 1200, 380
    w, h = W * S, H * S
    PER, HOLD = 14, 10
    n = len(STEPS)
    card_w, gap = 154 * S, 14 * S
    x0 = (w - (n * card_w + (n - 1) * gap)) / 2
    top, card_h = 82 * S, 154 * S
    st_f, nm_f = font(REGULAR, 14), font(BOLD, 17)
    head_f, cap_f, num_f = font(ROUNDED, 30), font(REGULAR, 18), font(ROUNDED, 16)
    frames = []
    total = n * PER + HOLD
    for k in range(total):
        step = min(k // PER, n - 1)
        local = (k - step * PER) / PER if k < n * PER else 1.0
        img = gradient(w, h, BLUSH, LAVENDER, 0.4)
        d = ImageDraw.Draw(img)
        d.text((w / 2, 42 * S), "How DExOnto models explanation seeking", font=head_f, fill=PLUM,
               anchor="mm")
        for i, (stereo, name, _) in enumerate(STEPS):
            x = x0 + i * (card_w + gap)
            done, active = i < step, i == step
            if active:
                pop = math.sin(min(1.0, local * 2.2) * math.pi / 2)
                fill, border, bw = mix(PALE, PINK, pop), HOT, 4 * S
                tcol = mix(PLUM, WHITE, pop)
                lift = -6 * S * pop
            elif done:
                fill, border, bw, tcol, lift = ROSE, PINK, 3 * S, PLUM, 0
            else:
                fill, border, bw, tcol, lift = WHITE, PALE_LILAC, 3 * S, mix(PLUM, WHITE, 0.45), 0
            y = top + lift
            d.rounded_rectangle([x, y, x + card_w, y + card_h], radius=22 * S, fill=fill,
                                outline=border, width=bw)
            # step number bubble
            d.ellipse([x + 10 * S, y + 10 * S, x + 36 * S, y + 36 * S],
                      fill=HOT if (active or done) else PALE_LILAC)
            d.text((x + 23 * S, y + 23.5 * S), str(i + 1), font=num_f, fill=WHITE, anchor="mm")
            d.text((x + card_w / 2, y + 48 * S), f"«{stereo}»", font=st_f, fill=tcol, anchor="mm")
            lines = wrap_camel(name, nm_f, card_w - 24 * S)
            name_y = y + (92 + (len(lines) - 1) * -12) * S
            for j, line in enumerate(lines):
                d.text((x + card_w / 2, name_y + j * 24 * S), line,
                       font=nm_f, fill=tcol, anchor="mm")
            # arrow to the next card, with a travelling dot
            if i < n - 1:
                ax0, ax1, ay = x + card_w + 5 * S, x + card_w + gap - 5 * S, top + card_h / 2
                d.line([ax0, ay, ax1 - 6 * S, ay], fill=LILAC, width=3 * S)
                d.polygon([(ax1, ay), (ax1 - 9 * S, ay - 6 * S), (ax1 - 9 * S, ay + 6 * S)],
                          fill=LILAC)
                if active and k < n * PER:
                    dx = ax0 + (ax1 - ax0) * local
                    d.ellipse([dx - 6 * S, ay - 6 * S, dx + 6 * S, ay + 6 * S], fill=HOT)
        # caption for the active step
        cap = STEPS[step][2]
        cap_lines = wrap(cap, cap_f, w * 0.76)
        cap_top = 262 * S
        cap_h = (26 + 28 * len(cap_lines)) * S
        d.rounded_rectangle([w * 0.10, cap_top, w * 0.90, cap_top + cap_h], radius=24 * S,
                            fill=WHITE, outline=PALE, width=3 * S)
        cap_y = cap_top + (cap_h - (len(cap_lines) - 1) * 28 * S) / 2
        for j, line in enumerate(cap_lines):
            d.text((w / 2, cap_y + j * 28 * S), line, font=cap_f, fill=PLUM, anchor="mm")
        frames.append(finish(img, W, H))
    save(frames, "process.gif", 90)


# ---------------------------------------------------------------------------
# Chat: the energy-contract scenario as a conversation
# ---------------------------------------------------------------------------
QUESTION = "Why greenFlex rather than basicFix?"
ANSWER = ("greenFlex costs a little more because all of its energy is renewable: its "
          "green certificate guarantees that every kWh you use is matched by certified "
          "renewable generation. That matters to you, and the extra cost still fits "
          "within your monthly budget.")
TAGS = ["answers the why-question q1", "meets requirements r1–r4",
        "relevant: environment · budget", "explanation need satisfied"]


def chat():
    W, H = 900, 540
    w, h = W * S, H * S
    msg_f, who_f, tag_f = font(REGULAR, 21), font(BOLD, 15), font(BOLD, 15)
    head_f = font(ROUNDED, 22)
    q_frames = math.ceil(len(QUESTION) / 2)
    dots, a_step = 14, 5
    a_frames = math.ceil(len(ANSWER) / a_step)
    tag_frames, hold = 4 * 4, 30
    total = 6 + q_frames + 6 + dots + a_frames + tag_frames + hold
    frames = []
    for k in range(total):
        img = gradient(w, h, BLUSH, LAVENDER, 1.1)
        d = ImageDraw.Draw(img)
        # window
        d.rounded_rectangle([30 * S, 20 * S, w - 30 * S, h - 20 * S], radius=30 * S, fill=WHITE,
                            outline=PALE, width=3 * S)
        d.rounded_rectangle([30 * S, 20 * S, w - 30 * S, 72 * S], radius=30 * S, fill=PALE)
        d.rectangle([30 * S, 50 * S, w - 30 * S, 72 * S], fill=PALE)
        for i, c in enumerate([PINK, PEACH, LILAC]):
            d.ellipse([(56 + 22 * i) * S, 38 * S, (70 + 22 * i) * S, 52 * S], fill=c)
        d.text((w / 2, 46 * S), "energy assistant", font=head_f, fill=HOT, anchor="mm")

        t = k - 6
        # Alex's question, typed
        q_len = max(0, min(len(QUESTION), t * 2))
        if q_len:
            text = QUESTION[:q_len]
            tw = msg_f.getlength(QUESTION) + 40 * S
            bx1 = w - 60 * S
            bx0 = bx1 - tw
            d.text((bx1, 96 * S), "Alex", font=who_f, fill=HOT, anchor="rm")
            d.rounded_rectangle([bx0, 108 * S, bx1, 158 * S], radius=25 * S, fill=PINK)
            d.text((bx0 + 20 * S, 133 * S), text, font=msg_f, fill=WHITE, anchor="lm")
        t -= q_frames + 6
        # typing dots, then the answer
        ax0, ay0 = 60 * S, 200 * S
        if 0 <= t < dots:
            d.text((ax0, ay0 - 12 * S), "assistant", font=who_f, fill=LILAC, anchor="lm")
            d.rounded_rectangle([ax0, ay0, ax0 + 96 * S, ay0 + 46 * S], radius=23 * S,
                                fill=PALE_LILAC)
            for i in range(3):
                bounce = math.sin((t / 4 - i * 0.3) * math.pi) * 4 * S
                cx = ax0 + (28 + 20 * i) * S
                d.ellipse([cx - 6 * S, ay0 + 23 * S - 6 * S - bounce,
                           cx + 6 * S, ay0 + 23 * S + 6 * S - bounce], fill=LILAC)
        t -= dots
        if t >= 0:
            n_chars = min(len(ANSWER), (t + 1) * a_step)
            full = wrap(ANSWER, msg_f, 560 * S)
            shown, left = [], n_chars
            for line in full:
                shown.append(line[:max(0, left)])
                left -= len(line) + 1
            bw = max(msg_f.getlength(line) for line in full) + 40 * S
            bh = (28 * len(full) + 26) * S
            d.text((ax0, ay0 - 12 * S), "assistant", font=who_f, fill=LILAC, anchor="lm")
            d.rounded_rectangle([ax0, ay0, ax0 + bw, ay0 + bh], radius=25 * S, fill=PALE_LILAC)
            for j, line in enumerate(shown):
                d.text((ax0 + 20 * S, ay0 + (27 + 28 * j) * S), line, font=msg_f, fill=PLUM,
                       anchor="lm")
            # DExOnto tags under the answer
            t2 = t - a_frames
            tx, ty = ax0, ay0 + bh + 22 * S
            for i, tag in enumerate(TAGS):
                if t2 >= i * 4:
                    a = min(1.0, (t2 - i * 4 + 1) / 4)
                    tw = tag_f.getlength(tag) + 30 * S
                    if tx + tw > w - 60 * S:
                        tx, ty = ax0, ty + 44 * S
                    d.rounded_rectangle([tx, ty, tx + tw, ty + 34 * S], radius=17 * S,
                                        fill=mix(WHITE, PALE, a), outline=mix(WHITE, ROSE, a),
                                        width=2 * S)
                    d.text((tx + tw / 2, ty + 17 * S), tag, font=tag_f,
                           fill=mix(WHITE, HOT, a), anchor="mm")
                    tx += tw + 10 * S
        frames.append(finish(img, W, H))
    save(frames, "chat.gif", 70)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    banner()
    process()
    chat()
