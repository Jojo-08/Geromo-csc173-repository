"""Programmatically generates the 16:9 widescreen PowerPoint presentation for TabSight:
CSC173_Geromo_TabSight_Presentation.pptx

Embeds all verified project visuals from ./images/ and ./demo/ at true aspect ratios
and writes the matching slide-by-slide spoken script into PowerPoint Speaker Notes.

Usage (PowerShell):
    pip install python-pptx pillow
    python build_presentation.py
"""

from pathlib import Path
from PIL import Image as PILImage
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------
BASE_DIR = Path(__file__).resolve().parent
IMG_DIR = BASE_DIR / "images"
DEMO_DIR = BASE_DIR / "demo"
OUT_PPTX = BASE_DIR / "CSC173_Geromo_TabSight_Presentation.pptx"

# ---------------------------------------------------------------------------
# Palette (Clean Light Canvas + Deep Navy Title/Closing Slides)
# ---------------------------------------------------------------------------
NAVY = RGBColor(0x0F, 0x17, 0x2A)
NAVY_MID = RGBColor(0x1E, 0x29, 0x3B)
SLIDE_LIGHT = RGBColor(0xF8, 0xFA, 0xFC)
CARD_BG = RGBColor(0xFF, 0xFF, 0xFF)
BORDER = RGBColor(0xCB, 0xD5, 0xE1)
MUTED = RGBColor(0x47, 0x55, 0x69)
MUTED_DARK = RGBColor(0x94, 0xA3, 0xB8)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)

BLUE = RGBColor(0x25, 0x63, 0xEB)
BLUE_SOFT = RGBColor(0xEF, 0xF6, 0xFF)
EMERALD = RGBColor(0x05, 0x96, 0x69)
EMERALD_SOFT = RGBColor(0xEC, 0xFD, 0xF5)
AMBER = RGBColor(0xD9, 0x77, 0x06)
AMBER_SOFT = RGBColor(0xFF, 0xFB, 0xEB)
RED = RGBColor(0xDC, 0x26, 0x26)
RED_SOFT = RGBColor(0xFE, 0xF2, 0xF2)
PURPLE = RGBColor(0x7C, 0x3A, 0xED)
PURPLE_SOFT = RGBColor(0xF5, 0xF3, 0xFF)
ROW_ALT = RGBColor(0xF1, 0xF5, 0xF9)

FONT_MAIN = "Segoe UI"
FONT_MONO = "Consolas"

SLIDE_W = Inches(13.333)
SLIDE_H = Inches(7.5)


# ---------------------------------------------------------------------------
# Speaker Notes (Matches presentation_script.md 1-to-1)
# ---------------------------------------------------------------------------
SPEAKER_NOTES = {
    1: (
        "[0:00 - 0:25 | Slide 1: Title slide]\n"
        "Hi everyone. My name is Johann Sebastian Geromo, a fourth-year Computer Science student here at MSU-IIT. "
        "For my CSC173 Deep Computer Vision final project, I built TabSight, a system that turns ordinary guitar "
        "cover videos into editable guitar tabs using computer vision and audio analysis. Today I will explain why "
        "audio alone is not enough, how the model and geometry work, the bugs and problems I ran into along the way, "
        "my test results, and a demo at the end."
    ),
    2: (
        "[0:25 - 1:05 | Slide 2: Why audio alone is not enough]\n"
        "Lots of guitarists post cover videos online, and if you want to learn a riff from a video, reading standard "
        "sheet music or guessing by ear is slow. The real problem is that audio alone cannot tell you where to put "
        "your fingers. Unlike a piano where one note means one key, a guitar plays the exact same pitch on different "
        "strings and frets. For example, the note D3 can be played open on string 4, or pressed on string 5 at fret 5. "
        "Across frets 0 to 12, around 85 percent of notes have two to four valid spots.\n\n"
        "My project has three main goals using just one normal camera. First, train a segmentation model called "
        "YOLOv8n-seg to find fret zones on a guitar neck, aiming for at least 0.85 Mask mAP at 0.5. Second, combine "
        "those fret zones, hand tracking, and audio pitch detection to output an editable text tab with at least "
        "75 percent position accuracy on new test clips. Third, build a sequence solver called Viterbi and compare it "
        "against audio-only and step-by-step greedy baselines."
    ),
    3: (
        "[1:05 - 1:40 | Slide 3: What others built and what is still missing]\n"
        "Earlier guitar transcription projects mostly fall into two groups. Audio-only approaches like GuitarSet use "
        "special hexaphonic pickups attached to each string, while TabCNN uses a neural network on audio spectrograms. "
        "Neither can look at the video to check where the guitarist's hand actually is.\n\n"
        "On the computer vision side, a recent paper called TapToTab combines YOLO fret detection with simple "
        "frame-by-frame overlap between the hand and the fret boxes. That breaks easily when your fingers hide the "
        "frets, when room lights reflect off the fretboard, or when an unused finger hovers over the wrong string. "
        "TabSight improves on this in four ways: using guitar fret math to fill in hidden frets, using a sequence "
        "solver called Viterbi instead of single-frame guessing, testing properly without video data leakage, and "
        "outputting an editable tab with question marks on uncertain notes plus a live webcam mode."
    ),
    4: (
        "[1:40 - 2:25 | Slide 4: How TabSight works step by step]\n"
        "Here is how the whole pipeline works from video input to guitar tab. The video splits into three branches. "
        "First, our trained YOLOv8n-seg model reads the video frames and traces out the 12 fret zones as polygon shapes. "
        "Since the guitar neck can be tilted, we use a line-fitting method called PCA to find the angle of the neck, "
        "then use a fitting method called RANSAC together with standard guitar fret spacing math (called 12-tone equal "
        "temperament, where frets get closer together by a factor of two to the minus f over 12) to build a clean "
        "6-string by 12-fret grid.\n\n"
        "Second, Google's MediaPipe hand tracker finds the pixel positions of the four fretting fingertips. Third, an "
        "audio library called librosa finds the exact moment each note is plucked (called an onset) and estimates its "
        "pitch using a pitch tracker called pYIN. Finally, a sequence solver called Viterbi combines the grid, "
        "fingertips, and pitch candidates over the whole riff to write an editable text tab."
    ),
    5: (
        "[2:25 - 3:05 | Slide 5: Why I picked YOLOv8n-seg]\n"
        "Why did I use YOLOv8n-seg instead of a regular object detector, U-Net, or Mask R-CNN? First, regular YOLO "
        "only draws flat rectangles around objects. Because a guitar neck is tilted on camera, flat rectangles overlap "
        "neighboring frets. Instance segmentation traces exact slanted polygons around each fret, giving clean left "
        "and right fretwire edges for our grid math.\n\n"
        "Second, the nano size of YOLOv8n-seg is tiny: 3.27 million parameters, 11.5 GFLOPs, and a 7-megabyte file. "
        "It runs in 3.1 milliseconds per frame on an L4 GPU and works smoothly on my laptop CPU during the live webcam "
        "demo, unlike heavier two-stage models like Mask R-CNN. Third, starting from COCO pretrained weights (a model "
        "already trained on everyday objects) instead of random numbers gave me a huge head start on a small 659-image "
        "dataset, improving validation accuracy by 41.5 percentage points over training from scratch."
    ),
    6: (
        "[3:05 - 3:45 | Slide 6: Cleaning the dataset and catching data leakage]\n"
        "Before training, I wrote an audit script to inspect the public Roboflow Guitar Fretboard v4 dataset, which has "
        "922 images. Right away, I caught three things. First, the dataset only labels 12 fret zones (Zone1 to zone12) "
        "and has no Hand class, so I used MediaPipe for the hands. I also skipped the Kaggle fretboard dataset from my "
        "early proposal because it only masks the entire neck as one blob instead of individual frets.\n\n"
        "Second, 505 annotations were plain rectangle boxes instead of polygon outlines, mostly from one video, so I "
        "wrote fix_box_labels.py to convert them into 4-corner polygons with zero dropped labels. Third, looking at the "
        "YouTube video IDs inside the filenames showed that all 10 source videos were mixed across train, validation, "
        "and test splits. To stop the model from memorizing the same guitars, I added a video-grouped split (seed=0) "
        "with 7 training videos (659 images), 1 unseen validation video (35 unique frames), and 2 unseen test videos "
        "(74 unique frames)."
    ),
    7: (
        "[3:45 - 4:25 | Slide 7: YOLOv8n-seg experiments and results]\n"
        "To measure segmentation quality, we use Mask mAP at 0.5, which checks how well the predicted fret polygons "
        "overlap at least 50 percent of the ground-truth polygons. On the exact same 35-frame unseen validation video, "
        "training from random weights from scratch reached only 0.245. Using COCO pretrained weights jumped to 0.642 "
        "without horizontal flip, and 0.660 with horizontal flip enabled (fliplr=0.5), a 41.5-point gain from transfer "
        "learning and 1.8 points from flipping.\n\n"
        "Table B shows why checking for video leakage mattered. On the default Roboflow split, test Mask mAP at 0.5 "
        "looked almost perfect at 0.997 because frames from the same 10 videos were in training. On our leak-free "
        "split of completely unseen YouTube guitars, the true test score is 0.804 at 3.1 milliseconds per frame. "
        "In the loss plots below, validation accuracy peaks at Epoch 24 and starts overfitting afterward, so early "
        "stopping stopped training cleanly at Epoch 44."
    ),
    8: (
        "[4:25 - 5:10 | Slide 8: Problems I ran into and how I fixed them]\n"
        "Testing on my own unseen PRS guitar (which has bird inlays instead of dots) exposed five practical bugs that "
        "I had to fix. First, look at the top image on the right: my fretting hand and lamp glare caused raw YOLO to "
        "miss Frets 1 to 4 and mislabel higher frets. Anchoring our RANSAC fret-spacing fit near Zone 1 recovered the "
        "entire 6-by-12 grid and raised core tab accuracy from 63.6 percent to 82.2 percent.\n\n"
        "Second, MediaPipe grabbed my strumming hand on 21 notes, so I filtered it to keep only the headstock-side hand "
        "(--fretting-side left), dropping hand-occlusion errors from 21 down to zero. Third, background room noise "
        "triggered fake notes, which I fixed with a loudness gate (0.15 RMS) and a 150-millisecond minimum gap between "
        "notes. Finally, in live webcam mode the grid froze when I moved the guitar, so I added a running average "
        "(called EMA smoothing) over the last 3 frames so the grid follows smoothly."
    ),
    9: (
        "[5:10 - 5:40 | Slide 9: How the Viterbi solver picks the final tab]\n"
        "Once we have the 6-by-12 grid, fingertips, and pitch candidates, how does TabSight choose the final fret? "
        "Instead of picking the closest fret one note at a time, the Viterbi decoder scores the entire sequence of "
        "notes together. For pressed frets, it measures the pixel distance from the closest fingertip to that cell "
        "(allowing more leeway across the width of a finger pad than across fret wires).\n\n"
        "For open strings (fret 0), there is no finger on the nut, so we give open strings a fixed baseline cost (2.2) "
        "plus a penalty if a finger looks like it is muting that string. Between notes, it adds a transition cost if "
        "the hand jumps suddenly. On the pilot clip shown here, Viterbi got all 12 notes right (100 percent) and put "
        "question marks next to two close calls with top-two alternatives printed at the bottom."
    ),
    10: (
        "[5:40 - 6:15 | Slide 10: Testing on 20 unseen guitar clips]\n"
        "For the main benchmark, I recorded 20 unseen test riffs covering frets 0 to 5, with 242 total notes where 148 "
        "are pitch-ambiguous. To score fairly even if the audio detector misses one note or adds an extra pluck, I used "
        "Needleman-Wunsch sequence alignment on the pitches before counting string-fret matches. Audio caught 240 of "
        "242 onsets with 93.4 percent pitch accuracy.\n\n"
        "Picking the lowest fret from audio alone scored 57.9 percent overall and only 33.1 percent on ambiguous notes. "
        "Frame-by-frame greedy vision jumped to 81.0 percent, and our Viterbi decoder reached 82.2 percent overall "
        "(beating our 75 percent goal) and 73.0 percent on ambiguous notes. On mixed riffs that shift hand position, "
        "Viterbi beat greedy 86.0 to 82.6 percent, and 7 clips scored 100 percent (including riff13, where audio-only "
        "got 8.3 percent). Looking at the 43 errors, 27 came from neck movement in riff06 and riff07, 11 from wrong "
        "pitches mostly in riff02, 5 from missed onsets, and zero from hand occlusion."
    ),
    11: (
        "[6:15 - 6:45 | Slide 11: Stretch tests: frets 0 to 12 and overdrive]\n"
        "I also ran two stretch tests across frets 0 to 12 on 5 clips totaling 60 notes, where 85 percent of notes are "
        "ambiguous. With a clean guitar tone, audio-only lowest-fret collapsed to 20.0 percent overall and 7.8 percent "
        "on ambiguous notes. TabSight's Viterbi decoder reached 90.0 percent overall and 90.2 percent on ambiguous "
        "notes, making only 1 visual mistake out of 55 correct-pitch notes.\n\n"
        "Next, I re-recorded the exact same 5 riffs with heavy amp overdrive. Pitch accuracy actually stayed high at "
        "98.3 percent, but distorted sustain triggered 7 extra false onsets (67 vs. 60 ground-truth notes) and shifted "
        "onset timing slightly. That caused 16 visual timing errors, bringing Viterbi to 71.7 percent overall and "
        "64.2 percent strict accuracy, still ahead of greedy (70.0 percent) and three times higher than audio-only "
        "(21.7 percent)."
    ),
    12: (
        "[6:45 - 7:20 | Slide 12: Ethics, honest limits, and what I would improve next]\n"
        "To keep the evaluation honest, let's look at ethics, limits, and next steps. On data bias, the 10 YouTube "
        "training videos mostly show right-handed guitars with dot inlays, so testing on my unseen PRS bird-inlay "
        "guitar and adding flags for camera side and string order helped check generalization. All videos stay below "
        "shoulder level so no faces are recorded, and editable tabs let cover artists keep proper credit. All code, "
        "Colab notebooks, and deterministic seed=0 splits are on GitHub, and I used AI coding tools for debugging "
        "help and cleaning up documentation.\n\n"
        "Aside from monophonic riffs and standard tuning, testing the live microphone mode added two important "
        "real-world limits: it only works cleanly with an isolated guitar in a quiet room because background noise "
        "triggers notes, and holding out a long sustained note causes the live tab to repeat the same fret number. "
        "Four concrete fixes come next: bringing the live moving-grid tracker into offline evaluation to fix neck "
        "drift, adding noise filtering, sustain-hold detection, and polyphonic pitch models like Basic Pitch, "
        "expanding training data to more guitars and frets 13 to 22, and exporting ONNX plus a browser demo."
    ),
    13: (
        "[7:20 - 9:00 | Slide 13: System demo]\n"
        "Now let's see TabSight running in three demos.\n\n"
        "[Part 1: Play demo/stretch01_clean_demo.mp4 (~35 sec)]\n"
        "First is our clean frets 0 to 12 test clip. You can see the cyan nut line, green-tinted zones 1 to 5, the "
        "six tapered strings, and the colored fingertip dots. As each note plays [pause 4-5 sec], the decoder "
        "highlights the active fret cell and prints the string and fret number on the scrolling tab bar at the bottom.\n\n"
        "[Part 2: Play demo/stretch01_overdrive_demo.mp4 (~30 sec)]\n"
        "Second is the same riff recorded with overdrive [pause 4-5 sec]. The visual fretboard grid stays steady on "
        "the neck, though you can see a couple of extra triggers when distorted sustain rings out, matching what "
        "showed up in our overdrive benchmark.\n\n"
        "[Part 3: Live Webcam demo_realtime.py --source 0 --mirror --yolo-every 5 --live-mic (~45 sec)]\n"
        "Finally, here is the live webcam and live microphone tab generator running on my laptop. As I tilt or shift "
        "the guitar, the running-average grid smoothly follows the neck. Pressing Y turns on the raw YOLOv8n-seg masks "
        "underneath so you can see how RANSAC stabilizes them. Pressing F switches between frets 0 to 5 and 0 to 12, "
        "and pressing L locks the grid. When I play single notes in a quiet room, the live tab updates right at the "
        "bottom and can be saved with W. Two honest limits you can see here: any room noise picked up by the mic "
        "creates false triggers, and if I hold one note for a long sustain, the simple volume trigger prints the same "
        "fret again."
    ),
    14: (
        "[9:00 - 9:20 | Slide 14: Conclusion and Q&A]\n"
        "To wrap up, TabSight shows that combining a small YOLOv8n-seg segmentation model, 12-TET fretboard geometry "
        "with RANSAC, MediaPipe hand tracking, and a Viterbi sequence solver can disambiguate guitar tabs from one "
        "ordinary camera. It met every main objective (0.804 leak-free test mAP and 82.2 percent core accuracy), "
        "finished all stretch tests (90.0 percent clean and 71.7 percent overdrive), and runs live on a laptop. "
        "Thank you for watching, and I am ready for questions."
    ),
}


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------
def set_slide_bg(slide, color):
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = color


def add_rect(slide, left, top, width, height, fill_color, border_color=None, border_pt=1.0, rounded=False):
    shape_type = MSO_SHAPE.ROUNDED_RECTANGLE if rounded else MSO_SHAPE.RECTANGLE
    shape = slide.shapes.add_shape(shape_type, left, top, width, height)
    shape.fill.solid()
    shape.fill.fore_color.rgb = fill_color
    if border_color is not None:
        shape.line.color.rgb = border_color
        shape.line.width = Pt(border_pt)
    else:
        shape.line.fill.background()
    if rounded:
        try:
            shape.adjustments[0] = 0.06
        except Exception:
            pass
    return shape


def add_text_box(
    slide, left, top, width, height, text="",
    font_size=12, bold=False, color=NAVY_MID, align=PP_ALIGN.LEFT,
    font_name=FONT_MAIN, valign=MSO_ANCHOR.TOP, line_spacing=1.15
):
    tb = slide.shapes.add_textbox(left, top, width, height)
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = valign
    tf.margin_left = Inches(0.05)
    tf.margin_right = Inches(0.05)
    tf.margin_top = Inches(0.03)
    tf.margin_bottom = Inches(0.03)
    p = tf.paragraphs[0]
    p.alignment = align
    p.line_spacing = line_spacing
    run = p.add_run()
    run.text = text
    run.font.name = font_name
    run.font.size = Pt(font_size)
    run.font.bold = bold
    run.font.color.rgb = color
    return tb


def add_bullets(
    slide, left, top, width, height, items,
    font_size=12, color=NAVY_MID, space_after=6, bullet_char="- "
):
    """items: list of (bold_prefix, regular_text) or plain strings."""
    tb = slide.shapes.add_textbox(left, top, width, height)
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(0.05)
    tf.margin_right = Inches(0.05)
    tf.margin_top = Inches(0.03)
    tf.margin_bottom = Inches(0.03)
    for idx, item in enumerate(items):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.space_after = Pt(space_after)
        p.line_spacing = 1.15
        if isinstance(item, tuple):
            prefix, rest = item
            r0 = p.add_run()
            r0.text = bullet_char
            r0.font.name = FONT_MAIN
            r0.font.size = Pt(font_size)
            r0.font.bold = True
            r0.font.color.rgb = BLUE

            r1 = p.add_run()
            r1.text = prefix
            r1.font.name = FONT_MAIN
            r1.font.size = Pt(font_size)
            r1.font.bold = True
            r1.font.color.rgb = NAVY

            r2 = p.add_run()
            r2.text = rest
            r2.font.name = FONT_MAIN
            r2.font.size = Pt(font_size)
            r2.font.color.rgb = color
        else:
            r0 = p.add_run()
            r0.text = f"{bullet_char}{item}"
            r0.font.name = FONT_MAIN
            r0.font.size = Pt(font_size)
            r0.font.color.rgb = color
    return tb


def add_header(slide, kicker, title, slide_num, total_slides=14):
    set_slide_bg(slide, SLIDE_LIGHT)
    add_rect(slide, Inches(0), Inches(0), SLIDE_W, Inches(0.08), BLUE)
    add_text_box(
        slide, Inches(0.6), Inches(0.22), Inches(10.5), Inches(0.28),
        kicker, font_size=10, bold=True, color=BLUE
    )
    add_text_box(
        slide, Inches(0.6), Inches(0.46), Inches(11.8), Inches(0.55),
        title, font_size=24, bold=True, color=NAVY
    )
    add_rect(slide, Inches(0.6), Inches(1.06), Inches(12.133), Inches(0.02), BORDER)
    add_rect(slide, Inches(0), Inches(7.14), SLIDE_W, Inches(0.36), WHITE)
    add_rect(slide, Inches(0), Inches(7.13), SLIDE_W, Inches(0.015), BORDER)
    add_text_box(
        slide, Inches(0.6), Inches(7.18), Inches(9.5), Inches(0.26),
        "TabSight | CSC173 Deep Computer Vision Final Project | Johann Sebastian Y. Geromo (2023-0238) | MSU-IIT",
        font_size=9, color=MUTED
    )
    add_text_box(
        slide, Inches(11.3), Inches(7.18), Inches(1.433), Inches(0.26),
        f"{slide_num} / {total_slides}", font_size=9.5, bold=True, color=NAVY, align=PP_ALIGN.RIGHT
    )


def add_card(slide, left, top, width, height, title=None, accent=BLUE, fill=CARD_BG, title_size=13):
    add_rect(slide, left, top, width, height, fill, border_color=BORDER, border_pt=1.0, rounded=True)
    add_rect(slide, left + Inches(0.02), top + Inches(0.02), width - Inches(0.04), Inches(0.06), accent)
    if title:
        add_text_box(
            slide, left + Inches(0.16), top + Inches(0.14), width - Inches(0.32), Inches(0.32),
            title, font_size=title_size, bold=True, color=NAVY
        )


def add_picture_fit(slide, img_path, box_left, box_top, box_w, box_h, caption=None):
    """Embed image preserving true aspect ratio centered inside box."""
    p = Path(img_path)
    cap_h = Inches(0.28) if caption else Inches(0)
    avail_h = box_h - cap_h

    add_rect(slide, box_left, box_top, box_w, box_h, WHITE, border_color=BORDER, border_pt=1.0, rounded=False)

    pad = Inches(0.08)
    inner_w = box_w - 2 * pad
    inner_h = avail_h - 2 * pad

    if not p.exists():
        print(f"[WARN] Missing image: {p}")
        add_text_box(
            slide, box_left + pad, box_top + pad, inner_w, inner_h,
            f"[Image not found:\n{p.name}]", font_size=11, color=RED,
            align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE
        )
    else:
        with PILImage.open(p) as im:
            px_w, px_h = im.size
        img_ratio = px_w / float(px_h)
        box_ratio = inner_w / float(inner_h)
        if img_ratio >= box_ratio:
            draw_w = inner_w
            draw_h = int(inner_w / img_ratio)
        else:
            draw_h = inner_h
            draw_w = int(inner_h * img_ratio)
        x = box_left + pad + int((inner_w - draw_w) / 2)
        y = box_top + pad + int((inner_h - draw_h) / 2)
        slide.shapes.add_picture(str(p), x, y, width=draw_w, height=draw_h)

    if caption:
        add_text_box(
            slide, box_left + Inches(0.06), box_top + avail_h - Inches(0.02),
            box_w - Inches(0.12), cap_h, caption,
            font_size=9.5, color=MUTED, align=PP_ALIGN.CENTER
        )


def add_styled_table(
    slide, left, top, width, height, headers, rows, col_widths=None,
    highlight_rows=None, font_size=10.5
):
    highlight_rows = set(highlight_rows or [])
    n_rows = len(rows) + 1
    n_cols = len(headers)
    shape = slide.shapes.add_table(n_rows, n_cols, left, top, width, height)
    table = shape.table

    if col_widths:
        for i, w in enumerate(col_widths):
            table.columns[i].width = w

    for c, h_text in enumerate(headers):
        cell = table.cell(0, c)
        cell.fill.solid()
        cell.fill.fore_color.rgb = NAVY
        cell.vertical_anchor = MSO_ANCHOR.MIDDLE
        cell.margin_left = Inches(0.08)
        cell.margin_right = Inches(0.08)
        cell.margin_top = Inches(0.05)
        cell.margin_bottom = Inches(0.05)
        p = cell.text_frame.paragraphs[0]
        p.alignment = PP_ALIGN.LEFT if c == 0 else PP_ALIGN.CENTER
        r = p.add_run()
        r.text = h_text
        r.font.name = FONT_MAIN
        r.font.size = Pt(font_size)
        r.font.bold = True
        r.font.color.rgb = WHITE

    for r_idx, row in enumerate(rows):
        is_hi = r_idx in highlight_rows
        bg_col = EMERALD_SOFT if is_hi else (WHITE if r_idx % 2 == 0 else ROW_ALT)
        for c, val in enumerate(row):
            cell = table.cell(r_idx + 1, c)
            cell.fill.solid()
            cell.fill.fore_color.rgb = bg_col
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            cell.margin_left = Inches(0.08)
            cell.margin_right = Inches(0.08)
            cell.margin_top = Inches(0.04)
            cell.margin_bottom = Inches(0.04)
            p = cell.text_frame.paragraphs[0]
            p.alignment = PP_ALIGN.LEFT if c == 0 else PP_ALIGN.CENTER
            r = p.add_run()
            r.text = str(val)
            r.font.name = FONT_MAIN
            r.font.size = Pt(font_size)
            r.font.bold = is_hi or (c == 0)
            r.font.color.rgb = EMERALD if (is_hi and c > 0) else NAVY_MID
    return shape


def set_notes(slide, slide_num):
    notes_text = SPEAKER_NOTES.get(slide_num, "")
    if notes_text:
        slide.notes_slide.notes_text_frame.text = notes_text


# ---------------------------------------------------------------------------
# Slide Builders
# ---------------------------------------------------------------------------
def build_slide_01_title(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_slide_bg(slide, NAVY)
    add_rect(slide, Inches(0), Inches(0), Inches(0.22), SLIDE_H, BLUE)
    add_rect(slide, Inches(12.85), Inches(0), Inches(0.483), SLIDE_H, NAVY_MID)

    add_rect(slide, Inches(0.85), Inches(0.85), Inches(4.55), Inches(0.42), BLUE, rounded=True)
    add_text_box(
        slide, Inches(0.95), Inches(0.90), Inches(4.35), Inches(0.32),
        "CSC173 Deep Computer Vision | Final Project",
        font_size=11, bold=True, color=WHITE, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE
    )

    add_text_box(
        slide, Inches(0.85), Inches(1.50), Inches(11.4), Inches(1.55),
        "TabSight", font_size=54, bold=True, color=WHITE
    )
    add_text_box(
        slide, Inches(0.85), Inches(2.55), Inches(11.4), Inches(1.25),
        "Automatic Guitar Tablature Generation from Cover Videos\nUsing Deep Computer Vision and Audio Analysis",
        font_size=24, bold=False, color=RGBColor(0xE2, 0xE8, 0xF0), line_spacing=1.22
    )

    add_rect(slide, Inches(0.85), Inches(3.98), Inches(3.2), Inches(0.05), EMERALD)

    add_text_box(
        slide, Inches(0.85), Inches(4.22), Inches(10.5), Inches(1.10),
        "Johann Sebastian Y. Geromo (ID: 2023-0238)\n"
        "Mindanao State University - Iligan Institute of Technology (MSU-IIT)\n"
        "AY 2026-2027, Semester 1  |  github.com/Jojo-08/TabSight",
        font_size=14, color=MUTED_DARK, line_spacing=1.35
    )

    kpis = [
        ("0.804", "Test Mask mAP@0.5 (unseen guitars)", BLUE),
        ("82.2%", "Core 20-clip Viterbi tab accuracy", EMERALD),
        ("90.0%", "Frets 0-12 clean stretch accuracy", PURPLE),
        ("3.1 ms", "YOLOv8n-seg speed per frame (L4)", AMBER),
    ]
    card_w = Inches(2.75)
    gap = Inches(0.22)
    start_x = Inches(0.85)
    for i, (val, lbl, col) in enumerate(kpis):
        x = start_x + i * (card_w + gap)
        add_rect(slide, x, Inches(5.72), card_w, Inches(1.22), NAVY_MID, border_color=col, border_pt=1.5, rounded=True)
        add_text_box(slide, x + Inches(0.15), Inches(5.82), card_w - Inches(0.3), Inches(0.55),
                     val, font_size=28, bold=True, color=WHITE)
        add_text_box(slide, x + Inches(0.15), Inches(6.42), card_w - Inches(0.3), Inches(0.42),
                     lbl, font_size=10.5, color=MUTED_DARK)
    set_notes(slide, 1)


def build_slide_02_problem(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_header(slide, "Problem statement", "Why audio alone is not enough", 2)

    add_card(slide, Inches(0.6), Inches(1.28), Inches(6.15), Inches(2.70),
             "Why guessing guitar tabs by ear is ambiguous", accent=RED)
    add_bullets(slide, Inches(0.76), Inches(1.78), Inches(5.85), Inches(2.10), [
        ("Same pitch in many places: ", "On a guitar, strings overlap in pitch. D3 can be played open on string 4 (S4:F0) or on string 5 fret 5 (S5:F5)."),
        ("Most riff notes are ambiguous: ", "61% of notes in frets 0-5 (148/242) and 85% in frets 0-12 (51/60) have 2 to 4 valid spots."),
        ("Audio-only guesses low frets: ", "Picking the lowest fret by default stops at 57.9% accuracy (0-5) and drops to 20.0% (0-12)."),
        ("Goal: ", "Use one normal camera plus audio, with no special pickups or depth sensors."),
    ], font_size=11.3, space_after=6)

    add_card(slide, Inches(6.95), Inches(1.28), Inches(5.78), Inches(2.70),
             "Visual example: same note D3, two different positions", accent=BLUE)
    fx, fy, fw, fh = Inches(7.55), Inches(1.94), Inches(4.92), Inches(1.50)
    add_rect(slide, fx, fy, fw, fh, RGBColor(0x2D, 0x24, 0x1E), border_color=NAVY, border_pt=1.2)
    add_rect(slide, fx, fy, Inches(0.10), fh, RGBColor(0xF1, 0xF5, 0xF9))
    for f in range(1, 6):
        wx = fx + Inches(0.10 + f * 0.95)
        add_rect(slide, wx, fy, Inches(0.03), fh, RGBColor(0x94, 0xA3, 0xB8))
        add_text_box(slide, wx - Inches(0.55), fy - Inches(0.24), Inches(0.55), Inches(0.22),
                     f"F{f}", font_size=9.5, bold=True, color=MUTED, align=PP_ALIGN.CENTER)
    string_labels = ["S6 E", "S5 A", "S4 D", "S3 G", "S2 B", "S1 e"]
    for s_idx, s_lbl in enumerate(string_labels):
        sy = fy + Inches(0.13 + s_idx * 0.24)
        add_rect(slide, fx, sy, fw, Inches(0.02), RGBColor(0xCB, 0xD5, 0xE1))
        add_text_box(slide, fx - Inches(0.48), sy - Inches(0.10), Inches(0.44), Inches(0.22),
                     s_lbl, font_size=8.5, bold=True, color=NAVY, align=PP_ALIGN.RIGHT)
    c1 = slide.shapes.add_shape(MSO_SHAPE.OVAL, fx - Inches(0.06), fy + Inches(0.51), Inches(0.22), Inches(0.22))
    c1.fill.solid(); c1.fill.fore_color.rgb = AMBER; c1.line.color.rgb = WHITE
    c2 = slide.shapes.add_shape(MSO_SHAPE.OVAL, fx + Inches(4.28), fy + Inches(0.27), Inches(0.22), Inches(0.22))
    c2.fill.solid(); c2.fill.fore_color.rgb = EMERALD; c2.line.color.rgb = WHITE
    add_text_box(
        slide, Inches(7.15), Inches(3.55), Inches(5.40), Inches(0.34),
        "Pitch D3 (146.8 Hz):  Open S4:F0 (audio guess)  vs.  Fretted S5:F5 (vision confirms)",
        font_size=10, bold=True, color=NAVY, align=PP_ALIGN.CENTER
    )

    objs = [
        ("Goal 1: Fret segmentation",
         "Train YOLOv8n-seg to trace guitar fret zones, clean up mixed box labels, and test on unseen guitars (target >= 0.85 Mask mAP@0.5).",
         BLUE),
        ("Goal 2: Vision + audio tab",
         "Combine fret masks, hand tracking, and audio pitch into an editable text tab with '?' flags (target >= 75% position accuracy).",
         EMERALD),
        ("Goal 3: Sequence solver",
         "Build a Viterbi solver that scores the whole riff at once and compare it against audio-only and greedy baselines.",
         PURPLE),
    ]
    ow = Inches(3.90)
    for i, (otitle, odesc, ocol) in enumerate(objs):
        ox = Inches(0.6) + i * (ow + Inches(0.215))
        add_card(slide, ox, Inches(4.22), ow, Inches(2.00), otitle, accent=ocol, title_size=12.5)
        add_text_box(slide, ox + Inches(0.16), Inches(4.74), ow - Inches(0.32), Inches(1.38),
                     odesc, font_size=11, color=NAVY_MID, line_spacing=1.22)

    add_rect(slide, Inches(0.6), Inches(6.38), Inches(12.133), Inches(0.56), BLUE_SOFT, border_color=BLUE, border_pt=1.0, rounded=True)
    add_text_box(
        slide, Inches(0.78), Inches(6.46), Inches(11.8), Inches(0.40),
        "Scope: Single-note riffs, standard tuning (E2-E4), frets 0-5 core | Extras tested: Frets 0-12, Overdrive tone, Top-2 hints, Live webcam + mic tab",
        font_size=10.3, bold=True, color=NAVY, valign=MSO_ANCHOR.MIDDLE
    )
    set_notes(slide, 2)


def build_slide_03_related_work(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_header(slide, "Related work", "What others built and what is still missing", 3)

    headers = ["Project / Paper", "How it works", "Main limit", "What TabSight adds"]
    rows = [
        ["GuitarSet\nXi et al. (ISMIR 2018) [1]",
         "Uses special hexaphonic pickups\n(one pickup per string)",
         "Needs extra hardware; no visual check on hand placement",
         "Works with a normal camera and room/amp audio"],
        ["TabCNN\nWiggins & Kim (ISMIR 2019) [2]",
         "Audio-only CNN trained on\naudio spectrograms",
         "Cannot check where the guitarist actually placed their hand",
         "Uses MediaPipe fingertips + 6x12 fret grid to resolve ties"],
        ["TapToTab\nGhaleb et al. (arXiv 2024) [3]",
         "YOLOv8 fret boxes + per-frame\nhand overlap + FFT audio",
         "Per-frame overlap breaks when fingers block frets or lights glare",
         "12-TET fret math fills in hidden frets + Viterbi sequence solver"],
        ["TabSight (Ours)\nGeromo (MSU-IIT 2026)",
         "YOLOv8n-seg + RANSAC 12-TET +\nMediaPipe + pYIN + Viterbi",
         "Single-note riffs in standard tuning (documented scope)",
         "Video-split check, DP pitch scoring, '?' tabs + live webcam"],
    ]
    add_styled_table(
        slide, Inches(0.6), Inches(1.26), Inches(12.133), Inches(3.25),
        headers, rows,
        col_widths=[Inches(2.55), Inches(2.95), Inches(3.25), Inches(3.383)],
        highlight_rows={3}, font_size=10.2
    )

    gaps = [
        ("1. Fill in hidden frets", "Uses standard guitar fret-spacing math (12-TET) and RANSAC to rebuild frets hidden by fingers or glare.", BLUE),
        ("2. Whole-riff Viterbi solver", "Scores the full riff together instead of one frame at a time, with explicit open-string and muting rules.", EMERALD),
        ("3. Honest leak-free check", "Separates training and test guitars by YouTube video ID and measures accuracy specifically on ambiguous notes.", PURPLE),
        ("4. Editable tabs + live mode", "Adds '?' flags with top-2 backup guesses in plain text tabs, plus a live webcam and mic detector.", AMBER),
    ]
    gw = Inches(2.88)
    for i, (gtitle, gdesc, gcol) in enumerate(gaps):
        gx = Inches(0.6) + i * (gw + Inches(0.204))
        add_card(slide, gx, Inches(4.78), gw, Inches(2.12), gtitle, accent=gcol, title_size=11.5)
        add_text_box(slide, gx + Inches(0.14), Inches(5.30), gw - Inches(0.28), Inches(1.48),
                     gdesc, font_size=10.5, color=NAVY_MID, line_spacing=1.2)
    set_notes(slide, 3)


def build_slide_04_architecture(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_header(slide, "System design", "How TabSight works step by step", 4)

    def node(x, y, w, h, title, sub, fill, border, title_col=NAVY, sub_col=MUTED):
        add_rect(slide, x, y, w, h, fill, border_color=border, border_pt=1.6, rounded=True)
        add_text_box(slide, x + Inches(0.08), y + Inches(0.08), w - Inches(0.16), Inches(0.32),
                     title, font_size=11.2, bold=True, color=title_col, align=PP_ALIGN.CENTER)
        if sub:
            add_text_box(slide, x + Inches(0.08), y + Inches(0.40), w - Inches(0.16), h - Inches(0.46),
                         sub, font_size=9.3, color=sub_col, align=PP_ALIGN.CENTER, line_spacing=1.15)

    def arrow_right(x, y, w=Inches(0.36)):
        arr = slide.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, x, y, w, Inches(0.24))
        arr.fill.solid(); arr.fill.fore_color.rgb = BLUE; arr.line.fill.background()

    node(Inches(0.55), Inches(2.65), Inches(1.75), Inches(1.35),
         "Video Input\n+ Audio", "One normal camera\n(mp4 or webcam 0)", NAVY, NAVY, WHITE, MUTED_DARK)
    arrow_right(Inches(2.38), Inches(3.20))

    node(Inches(2.82), Inches(1.30), Inches(2.55), Inches(1.18),
         "1. YOLOv8n-seg", "Vision model traces 12\nfret zones as polygons", PURPLE_SOFT, PURPLE)
    node(Inches(2.82), Inches(2.74), Inches(2.55), Inches(1.18),
         "2. MediaPipe Hands", "Hand tracker finds 4\nfretting fingertips (left side)", BLUE_SOFT, BLUE)
    node(Inches(2.82), Inches(4.18), Inches(2.55), Inches(1.18),
         "3. librosa Audio", "Finds note pluck times\n+ pYIN pitch estimates", EMERALD_SOFT, EMERALD)

    arrow_right(Inches(5.45), Inches(1.77))
    arrow_right(Inches(5.45), Inches(3.21))
    arrow_right(Inches(5.45), Inches(4.65))

    node(Inches(5.88), Inches(1.30), Inches(2.65), Inches(1.18),
         "PCA + RANSAC\n12-TET 6x12 Grid", "Finds neck angle and fills\nin hidden frets by math", WHITE, PURPLE)
    node(Inches(5.88), Inches(2.74), Inches(2.65), Inches(1.18),
         "Median Fingertip\nPositions", "Reads finger pixels right\nafter pluck (+20..150ms)", WHITE, BLUE)
    node(Inches(5.88), Inches(4.18), Inches(2.65), Inches(1.18),
         "Valid (String, Fret)\nCandidates", "All matching spots in\nstandard tuning E2-E4", WHITE, EMERALD)

    arrow_right(Inches(8.61), Inches(3.21))

    node(Inches(9.04), Inches(1.90), Inches(2.05), Inches(2.85),
         "Viterbi\nSequence Solver",
         "Scores full riff:\n- Tip distance\n- Open prior (2.2)\n- Muting check\n- Hand jump cost",
         NAVY, BLUE, WHITE, RGBColor(0xCB, 0xD5, 0xE1))

    arrow_right(Inches(11.15), Inches(3.21), w=Inches(0.28))

    node(Inches(11.48), Inches(1.75), Inches(1.40), Inches(1.45),
         "Editable\nASCII Tab", "6-string tab\n'?' + top-2", EMERALD_SOFT, EMERALD)
    node(Inches(11.48), Inches(3.45), Inches(1.40), Inches(1.45),
         "Live EMA\nWebcam", "Live grid +\nlive mic tab", AMBER_SOFT, AMBER)

    add_rect(slide, Inches(0.55), Inches(5.68), Inches(12.33), Inches(1.22), WHITE, border_color=NAVY, border_pt=1.2, rounded=True)
    add_text_box(
        slide, Inches(0.75), Inches(5.78), Inches(11.9), Inches(0.38),
        "Standard Guitar Fret Spacing (12-TET):     s(f)  =  s_nut  +  L * ( 1 - 2^(-f / 12) )",
        font_size=14, bold=True, color=BLUE, font_name=FONT_MONO, align=PP_ALIGN.CENTER
    )
    add_text_box(
        slide, Inches(0.75), Inches(6.24), Inches(11.9), Inches(0.56),
        "Because every guitar follows this exact spacing rule (frets get closer near the body), "
        "RANSAC fits nut position s_nut and scale length L from clear fret masks and reconstructs hidden frets.",
        font_size=11, color=NAVY_MID, align=PP_ALIGN.CENTER
    )
    set_notes(slide, 4)


def build_slide_05_why_yolo(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_header(slide, "Model choice", "Why I picked YOLOv8n-seg", 5)

    cards = [
        ("1. Polygons beat flat rectangles",
         PURPLE,
         [
             ("Tilted guitar necks: ", "Guitar necks sit at an angle on video, so flat bounding boxes overlap neighboring frets."),
             ("Exact fret edges: ", "Instance segmentation traces slanted polygon outlines around each fret, giving clean edges for grid fitting."),
             ("One-pass prediction: ", "YOLOv8n-seg outputs box, class label, and polygon mask in one pass."),
         ]),
        ("2. Small enough for live laptop use",
         BLUE,
         [
             ("Tiny footprint: ", "3.27M parameters, 11.5 GFLOPs, 7.0 MB file size, which helps avoid heavy memorization on 659 frames."),
             ("Fast speed: ", "3.1 ms/image on L4 GPU (14.4 ms on T4), fast enough to run every 5 frames on a laptop CPU."),
             ("vs. Mask R-CNN / U-Net: ", "Much lighter than Mask R-CNN, and directly separates Zone1..zone12 instances unlike plain U-Net."),
         ]),
        ("3. Pretrained weights helped a lot",
         EMERALD,
         [
             ("COCO starting weights: ", "411/417 layers transferred from everyday object photos (COCO); output head changed from 80 to 12 classes."),
             ("+41.5 pts over random start: ", "On our unseen validation video, COCO weights hit 0.660 vs. 0.245 from random weights."),
             ("Training setup: ", "AdamW (lr0=0.000625), mosaic turned off last 10 epochs, horizontal flip ablated (+1.8 pts)."),
         ]),
    ]
    cw = Inches(3.90)
    for i, (ctitle, ccol, citems) in enumerate(cards):
        cx = Inches(0.6) + i * (cw + Inches(0.215))
        add_card(slide, cx, Inches(1.28), cw, Inches(3.75), ctitle, accent=ccol, title_size=12.5)
        add_bullets(slide, cx + Inches(0.14), Inches(1.80), cw - Inches(0.28), Inches(3.10), citems, font_size=10.8, space_after=8)

    headers = ["Architecture", "Size & Compute", "Image Size & Batch", "Optimizer & Learning Rate", "Epochs & Reproducibility"]
    rows = [[
        "CSPDarknet (C2f + SPPF)\nPAN-FPN + Segment Head",
        "3.27M params\n11.5 GFLOPs (7.0 MB)",
        "640 x 640 px\nBatch = 16, AMP = True",
        "AdamW (lr0=0.000625)\nwd=0.0005, close_mosaic=10",
        "60 epochs, patience=20\nseed=0, deterministic=True",
    ]]
    add_styled_table(
        slide, Inches(0.6), Inches(5.26), Inches(12.133), Inches(1.58),
        headers, rows, font_size=10.5
    )
    set_notes(slide, 5)


def build_slide_06_dataset(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_header(slide, "Dataset preparation", "Cleaning the dataset and catching data leakage", 6)

    add_card(slide, Inches(0.6), Inches(1.26), Inches(6.25), Inches(1.62),
             "1. Checking what is in Roboflow v4", accent=BLUE, title_size=12)
    add_bullets(slide, Inches(0.76), Inches(1.70), Inches(5.95), Inches(1.12), [
        ("922 images, 12 fret classes: ", "Balanced across Zone1-zone12 (~795-810 train labels each); no Hand class, so MediaPipe tracks hands."),
        ("Skipped Kaggle dataset: ", "It only masks the entire fretboard as one shape instead of separate fret zones."),
    ], font_size=10.8, space_after=4)

    add_card(slide, Inches(0.6), Inches(3.02), Inches(6.25), Inches(1.50),
             "2. Fixing 505 mixed rectangle labels (fix_box_labels.py)", accent=AMBER, title_size=12)
    add_bullets(slide, Inches(0.76), Inches(3.46), Inches(5.95), Inches(1.00), [
        ("Mixed format bug (~5%): ", "505 labels were 4-number boxes instead of polygons, mostly in one video (yt-6j3MKt6ojmA)."),
        ("Polygon conversion: ", "Turned all 505 boxes into 4-corner normalized polygons (0 corrupt / 0 dropped)."),
    ], font_size=10.8, space_after=4)

    add_card(slide, Inches(0.6), Inches(4.66), Inches(6.25), Inches(2.26),
             "3. Catching the 10-video data leak", accent=RED, title_size=12)
    add_bullets(slide, Inches(0.76), Inches(5.10), Inches(5.95), Inches(1.76), [
        ("What went wrong by default: ", "Filenames store YouTube IDs (yt-<id>-<frame>). All 10 videos appeared in train, val, AND test."),
        ("Fixed with --split-by-video (seed=0): ", "7 train videos (659 imgs) | 1 unseen val video (35 frames) | 2 unseen test videos (74 frames)."),
        ("Clean evaluation: ", "0 converted boxes in val/test and zero guitars shared across splits."),
    ], font_size=10.8, space_after=5)

    add_picture_fit(
        slide, IMG_DIR / "dataset_sample.jpg",
        Inches(7.05), Inches(1.26), Inches(5.68), Inches(5.66),
        caption="Roboflow Guitar Fretboard v4: 12 fret-zone polygons across 10 YouTube source videos"
    )
    set_notes(slide, 6)


def build_slide_07_yolo_results(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_header(slide, "Segmentation results", "YOLOv8n-seg experiments and results", 7)

    add_text_box(slide, Inches(0.6), Inches(1.16), Inches(6.55), Inches(0.28),
                 "A. Same unseen validation video (yt-5rcCiXqAShY, 35 frames) | Mask mAP@0.5 = 50% polygon overlap",
                 font_size=10.0, bold=True, color=NAVY)
    add_styled_table(
        slide, Inches(0.6), Inches(1.46), Inches(6.65), Inches(1.78),
        ["Run", "Start weights", "fliplr", "Stop (Best)", "Mask@0.5", "Mask@50:95", "Box@0.5"],
        [
            ["scratch_vid_n", "Random", "0.5", "60 (49)", "0.245", "0.093", "0.264"],
            ["noflip_vid_n", "COCO", "0.0", "46 (26)", "0.642", "0.331", "0.708"],
            ["vid_split_n", "COCO", "0.5", "44 (24)", "0.660", "0.334", "0.730"],
        ],
        col_widths=[Inches(1.30), Inches(0.88), Inches(0.62), Inches(1.00), Inches(0.95), Inches(1.00), Inches(0.90)],
        highlight_rows={2}, font_size=9.5
    )

    add_text_box(slide, Inches(7.45), Inches(1.16), Inches(5.30), Inches(0.28),
                 "B. Held-out test: leaked default split vs. unseen guitars",
                 font_size=10.2, bold=True, color=NAVY)
    add_styled_table(
        slide, Inches(7.45), Inches(1.46), Inches(5.28), Inches(1.78),
        ["Run", "Test split (Imgs)", "Mask@0.5", "Mask@50:95", "Speed"],
        [
            ["baseline_n", "Default (36, leaked)", "0.997", "0.771", "14.4 ms (T4)"],
            ["vid_split_n", "Unseen (74, 0 leak)", "0.804", "0.540", "3.1 ms (L4)"],
        ],
        col_widths=[Inches(1.08), Inches(1.55), Inches(0.85), Inches(0.90), Inches(0.90)],
        highlight_rows={1}, font_size=9.5
    )

    add_rect(slide, Inches(0.6), Inches(3.38), Inches(12.133), Inches(0.46), EMERALD_SOFT, border_color=EMERALD, border_pt=1.0, rounded=True)
    add_text_box(
        slide, Inches(0.75), Inches(3.43), Inches(11.85), Inches(0.36),
        "Takeaways: COCO transfer learning = +41.5 pts (0.660 vs. 0.245) | fliplr=0.5 = +1.8 pts | Video leakage inflated default test score (0.997 vs. 0.804)",
        font_size=10.3, bold=True, color=NAVY, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE
    )

    add_picture_fit(
        slide, IMG_DIR / "training_curves.png",
        Inches(0.6), Inches(3.98), Inches(5.96), Inches(2.96),
        caption="Default split (baseline_n): val accuracy rises smoothly because the same videos were in train"
    )
    add_picture_fit(
        slide, IMG_DIR / "vid_split_results.png",
        Inches(6.77), Inches(3.98), Inches(5.96), Inches(2.96),
        caption="Video-grouped split (vid_split_n): peaks at Epoch 24 before overfitting; early-stopped at Epoch 44"
    )
    set_notes(slide, 7)


def build_slide_08_problems_fixes(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_header(slide, "Debugging & fixes", "Problems I ran into and how I fixed them", 8)

    fixes = [
        ("1. Glare & fingers hiding Frets 1-4 on my PRS guitar",
         "Raw YOLO missed Zone1-Zone4 and mislabeled upper frets. Anchoring RANSAC 12-TET spacing near Zone1 rebuilt the full 6x12 grid.",
         "63.6% -> 82.2% acc.", EMERALD),
        ("2. MediaPipe grabbed my strumming hand",
         "Hand tracker locked onto the picking hand on 21 notes. Kept only the headstock-side hand (--fretting-side left).",
         "21 -> 0 hand errors", BLUE),
        ("3. 505 plain boxes & 10-video split leak",
         "Converted boxes to 4-corner polygons (fix_box_labels.py) and grouped splits by YouTube video ID (seed=0).",
         "0 corrupt, 0 leak", PURPLE),
        ("4. Room noise triggering phantom notes",
         "Added a loudness gate (0.15 RMS) and 150 ms minimum wait between plucks in pilot_audio.py.",
         "240/242 onsets, 93.4%", AMBER),
        ("5. Static grid drifted when guitar moved on webcam",
         "Added a running average (EMA smoothing) over a 3-frame RANSAC window plus an [l] lock toggle in demo_realtime.py.",
         "Smooth live grid", BLUE),
    ]
    y = Inches(1.22)
    h = Inches(1.06)
    gap = Inches(0.11)
    for title, desc, badge, col in fixes:
        add_rect(slide, Inches(0.6), y, Inches(6.45), h, WHITE, border_color=BORDER, border_pt=1.0, rounded=True)
        add_rect(slide, Inches(0.6), y, Inches(0.08), h, col)
        add_text_box(slide, Inches(0.78), y + Inches(0.07), Inches(4.35), Inches(0.28),
                     title, font_size=11, bold=True, color=NAVY)
        add_rect(slide, Inches(5.16), y + Inches(0.08), Inches(1.78), Inches(0.28), SLIDE_LIGHT, border_color=col, border_pt=1.0, rounded=True)
        add_text_box(slide, Inches(5.18), y + Inches(0.09), Inches(1.74), Inches(0.26),
                     badge, font_size=8.8, bold=True, color=col, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)
        add_text_box(slide, Inches(0.78), y + Inches(0.38), Inches(6.15), Inches(0.62),
                     desc, font_size=10, color=NAVY_MID, line_spacing=1.15)
        y += h + gap

    add_picture_fit(
        slide, IMG_DIR / "grid_reconstruction.jpg",
        Inches(7.25), Inches(1.22), Inches(5.48), Inches(5.74),
        caption="Unseen PRS Custom 22 (bird inlays): Top = Raw YOLO fails under hand/glare | Bottom = Rebuilt 6x12 Grid"
    )
    set_notes(slide, 8)


def build_slide_09_viterbi_output(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_header(slide, "Tab decoding", "How the Viterbi solver picks the final tab", 9)

    add_card(slide, Inches(0.6), Inches(1.24), Inches(6.15), Inches(2.58),
             "Viterbi solves the whole riff instead of one note at a time", accent=BLUE, title_size=12.0)
    add_bullets(slide, Inches(0.76), Inches(1.72), Inches(5.85), Inches(2.02), [
        ("Pitch filter: ", "Only considers (string, fret) spots that match the MIDI pitch heard by pYIN."),
        ("Fingertip distance: ", "Measures pixel distance from the closest fingertip right after each pluck (+20..150 ms)."),
        ("Open strings (fret 0): ", "Uses a fixed baseline cost (2.2) plus a penalty if a finger sits on that string and mutes it."),
        ("Hand jump penalty: ", "Penalizes sudden large shifts between notes and marks close ties with '?' + top-2 hints."),
    ], font_size=10.8, space_after=5)

    add_rect(slide, Inches(0.6), Inches(3.98), Inches(6.15), Inches(2.96), NAVY, border_color=BLUE, border_pt=1.2, rounded=True)
    add_text_box(slide, Inches(0.78), Inches(4.08), Inches(5.8), Inches(0.28),
                 "Sample editable tab output: pilot01.mp4 (12/12 = 100% match)",
                 font_size=9.5, bold=True, color=EMERALD)
    tab_code = (
        "e|-------------------------------------------------|\n"
        "B|-------------------------------------1---3---5---|\n"
        "G|-----------------------------2---4?--------------|\n"
        "D|-----------------2---3---5-----------------------|\n"
        "A|-0?--2---3---5-----------------------------------|\n"
        "E|-------------------------------------------------|\n\n"
        "# Low-confidence notes to review:\n"
        "#  #0 @ 4.24s (A2): S5:F0 | top-2: [S5:F0, S6:F5] (margin=0.64)\n"
        "#  #8 @ 9.47s (B3): S3:F4 | top-2: [S3:F4, S2:F0] (conf=0.24)"
    )
    add_text_box(
        slide, Inches(0.78), Inches(4.40), Inches(5.82), Inches(2.44),
        tab_code, font_size=9.3, color=RGBColor(0xE2, 0xE8, 0xF0), font_name=FONT_MONO, line_spacing=1.18
    )

    add_picture_fit(
        slide, IMG_DIR / "pilot_onsets.jpg",
        Inches(6.95), Inches(1.24), Inches(5.78), Inches(5.70),
        caption="pilot01 note frames: green dot = Viterbi choice, pink = MediaPipe fingertips (12/12 exact)"
    )
    set_notes(slide, 9)


def build_slide_10_core_results(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_header(slide, "Main benchmark", "Testing on 20 unseen guitar clips (frets 0 to 5)", 10)

    add_styled_table(
        slide, Inches(0.6), Inches(1.22), Inches(6.65), Inches(1.88),
        ["Method (Needleman-Wunsch aligned)", "Overall (n=242)", "Strict", "Ambiguous (n=148)"],
        [
            ["Audio-only (lowest fret)", "140/242 (57.9%)", "57.9%", "49/148 (33.1%)"],
            ["Greedy (note-by-note A+V)", "196/242 (81.0%)", "81.0%", "105/148 (70.9%)"],
            ["Viterbi (our sequence A+V)", "199/242 (82.2%)", "82.2%", "108/148 (73.0%)"],
        ],
        col_widths=[Inches(2.35), Inches(1.55), Inches(1.00), Inches(1.75)],
        highlight_rows={2}, font_size=9.8
    )

    add_styled_table(
        slide, Inches(7.45), Inches(1.22), Inches(5.28), Inches(1.88),
        ["Riff group", "Notes (Amb)", "Audio", "Greedy", "Viterbi"],
        [
            ["open (riff01-05)", "60 (32)", "81.7%", "81.7%", "81.7%"],
            ["closed (riff06-13)", "96 (58)", "38.5%", "79.2%", "79.2%"],
            ["mixed (riff14-20)", "86 (58)", "62.8%", "82.6%", "86.0%"],
        ],
        col_widths=[Inches(1.68), Inches(1.05), Inches(0.85), Inches(0.85), Inches(0.85)],
        highlight_rows={2}, font_size=10
    )

    add_rect(slide, Inches(0.6), Inches(3.22), Inches(12.133), Inches(0.46), BLUE_SOFT, border_color=BLUE, border_pt=1.0, rounded=True)
    add_text_box(
        slide, Inches(0.75), Inches(3.27), Inches(11.85), Inches(0.36),
        "Onsets: 240/242 (93.4% pitch) | Ambiguous gain: +39.9 pts (33.1% -> 73.0%) | 7 clips hit 100% (riff13: 8.3% -> 100%) | 0 hand occlusion errors",
        font_size=10.3, bold=True, color=NAVY, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE
    )

    add_picture_fit(
        slide, IMG_DIR / "method_comparison.png",
        Inches(0.6), Inches(3.80), Inches(6.05), Inches(3.16),
        caption="Beats 75% goal; Viterbi leads overall and on mixed position-shift riffs (86.0% vs. 82.6%)"
    )
    add_picture_fit(
        slide, IMG_DIR / "error_breakdown.png",
        Inches(6.83), Inches(3.80), Inches(5.90), Inches(3.16),
        caption="43 errors total: 27 neck-drift errors (riff06/07), 11 wrong pitches (riff02), 5 missed onsets, 0 hand occlusion"
    )
    set_notes(slide, 10)


def build_slide_11_stretch(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_header(slide, "Stretch goals", "Stretch tests: frets 0 to 12 and overdrive", 11)

    add_styled_table(
        slide, Inches(0.6), Inches(1.30), Inches(12.133), Inches(2.15),
        ["Stretch test (5 clips, 60 notes, 51 ambig.)", "Onsets (Miss/Extra)", "Pitch acc.", "Audio-only", "Greedy (A+V)", "Viterbi (ours)", "Ambig. (Aud -> Vit)"],
        [
            ["Frets 0-12: Clean tone", "57/60 (3 / 0)", "91.7%", "20.0%", "90.0%", "90.0% (strict 90.0%)", "7.8% -> 90.2%"],
            ["Frets 0-12: Overdriven tone", "67/60 (0 / 7)", "98.3%", "21.7%", "70.0%", "71.7% (strict 64.2%)", "7.8% -> 66.7%"],
        ],
        col_widths=[Inches(3.25), Inches(1.55), Inches(1.00), Inches(1.05), Inches(1.15), Inches(2.25), Inches(1.883)],
        highlight_rows={0}, font_size=10.2
    )

    add_card(slide, Inches(0.6), Inches(3.72), Inches(5.92), Inches(3.15),
             "Clean frets 0 to 12: 90.0% accuracy", accent=EMERALD, title_size=13)
    add_bullets(slide, Inches(0.78), Inches(4.24), Inches(5.58), Inches(2.50), [
        ("High ambiguity (85%): ", "Across 12 frets, nearly every note has 2 to 4 places, so guessing low frets drops to 20.0% (7.8% on ambiguous notes)."),
        ("Vision resolves upper frets: ", "Viterbi gets 54/60 (90.0%) overall and 54/55 on correct-pitch notes, with only 1 visual mistake."),
        ("Grid math holds up to fret 12: ", "The 12-TET RANSAC grid stays lined up past fret 5 without extra training."),
    ], font_size=11.2, space_after=8)

    add_card(slide, Inches(6.81), Inches(3.72), Inches(5.92), Inches(3.15),
             "Overdriven tone stress test: 71.7% accuracy", accent=AMBER, title_size=13)
    add_bullets(slide, Inches(6.99), Inches(4.24), Inches(5.58), Inches(2.50), [
        ("Distortion adds extra onsets: ", "Loud overdrive sustain triggered 7 extra false plucks (67 detected vs. 60 real notes), lowering strict accuracy to 64.2%."),
        ("Timing drift hurts hand lookup: ", "Pitch detection stayed at 98.3%, but shifted onset times caused 16 visual position errors."),
        ("Still beats baselines: ", "Viterbi (71.7%) still beats Greedy (70.0%) and triples Audio-only (21.7%)."),
    ], font_size=11.2, space_after=8)
    set_notes(slide, 11)


def build_slide_12_ethics_future(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_header(slide, "Ethics & next steps", "Ethics, honest limits, and what I would improve next", 12)

    add_card(slide, Inches(0.6), Inches(1.24), Inches(5.85), Inches(2.85),
             "Ethics, bias, privacy, and reproducibility", accent=BLUE, title_size=12.5)
    add_bullets(slide, Inches(0.76), Inches(1.70), Inches(5.55), Inches(2.30), [
        ("Dataset bias: ", "The 10 public YouTube guitars are mostly right-handed with dot inlays; tested on an unseen PRS bird-inlay neck + exposed camera/string flags."),
        ("Privacy & attribution: ", "Framing stays below the shoulders (no faces), and editable tabs keep proper artist credit."),
        ("Reproducibility & AI use: ", "Deterministic seed=0 splits, Colab notebooks, and code are on GitHub; AI tools helped with debugging and docs cleanup."),
    ], font_size=10.3, space_after=5)

    add_card(slide, Inches(0.6), Inches(4.24), Inches(5.85), Inches(2.72),
             "Honest limits (offline + new live mic)", accent=RED, title_size=12.5)
    add_bullets(slide, Inches(0.76), Inches(4.70), Inches(5.55), Inches(2.18), [
        ("Offline limits: ", "Single-note riffs in standard tuning only; static offline grid drifts if the neck moves (riff06/07); overdrive triggers extra plucks."),
        ("Live mic noise limit: ", "Live mic tab mode only works in a quiet room with isolated guitar because background noise triggers false notes."),
        ("Live mic sustain limit: ", "Holding out a long sustained note causes the live tab to repeat the same string/fret because the volume trigger fires again."),
    ], font_size=10.2, space_after=4)

    add_card(slide, Inches(6.70), Inches(1.24), Inches(6.03), Inches(5.72),
             "Four concrete improvements to build next", accent=EMERALD, title_size=13)
    actions = [
        ("1. Move live grid tracking into offline evaluation",
         "Use the running-average (EMA) tracker inside eval/run_benchmark.py so moving the neck in clips like riff06 and riff07 stops causing errors."),
        ("2. Fix live-mic noise, sustain repeats, and chords",
         "Add guitar-bandpass filtering (ignore room noise), a pitch-stability gate (stop repeating held sustain notes), and Basic Pitch for chords/overdrive."),
        ("3. Expand training images (more guitars, frets 1-22)",
         "Label more acoustic, nylon, left-handed, and varied-inlay guitars plus upper frets 13-22 to push cross-guitar Mask mAP@0.5 past 0.804."),
        ("4. Faster laptop/web deployment (ONNX + Gradio)",
         "Export YOLOv8n-seg to ONNX for faster CPU speed and host a simple web demo so anyone can test clips without installing Python libraries."),
    ]
    ay = Inches(1.82)
    for atitle, adesc in actions:
        add_rect(slide, Inches(6.90), ay, Inches(5.63), Inches(1.16), SLIDE_LIGHT, border_color=BORDER, border_pt=0.9, rounded=True)
        add_text_box(slide, Inches(7.04), ay + Inches(0.08), Inches(5.38), Inches(0.28),
                     atitle, font_size=11.0, bold=True, color=EMERALD)
        add_text_box(slide, Inches(7.04), ay + Inches(0.38), Inches(5.38), Inches(0.72),
                     adesc, font_size=10.1, color=NAVY_MID, line_spacing=1.15)
        ay += Inches(1.26)
    set_notes(slide, 12)


def build_slide_13_demo(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_header(slide, "Live & recorded demo", "System demonstration", 13)

    add_picture_fit(
        slide, DEMO_DIR / "detection.gif",
        Inches(0.6), Inches(1.26), Inches(6.25), Inches(4.55),
        caption="Live grid + fingertip tracking preview (demo/detection.gif) - animates in Slide Show mode"
    )

    add_rect(slide, Inches(0.6), Inches(5.96), Inches(6.25), Inches(0.96), NAVY, border_color=BLUE, border_pt=1.0, rounded=True)
    add_text_box(
        slide, Inches(0.75), Inches(6.04), Inches(5.95), Inches(0.80),
        "# Live webcam + live mic tab command:\npython vision/demo_realtime.py --weights runs/seg/baseline_n/weights/best.pt \\\n    --source 0 --mirror --yolo-every 5 --live-mic",
        font_size=9.3, color=RGBColor(0xE2, 0xE8, 0xF0), font_name=FONT_MONO, line_spacing=1.22
    )

    demos = [
        ("Part 1 (~35s): Clean frets 0-12 video demo",
         "File: demo/stretch01_clean_demo.mp4",
         "Shows the 6x12 grid, fingertip dots, and scrolling 6-string tab bar synced with clean audio (90.0% stretch accuracy).",
         EMERALD),
        ("Part 2 (~30s): Overdriven tone demo",
         "File: demo/stretch01_overdrive_demo.mp4",
         "Same riff with distortion: grid tracking stays steady, while louder sustain triggers extra tab hits (71.7% Viterbi).",
         AMBER),
        ("Part 3 (~45s): Live webcam + live mic tab",
         "Keys: [y] YOLO masks | [l] lock | [f] 0-5/0-12 | [w] save | [[/]] mic",
         "Running-average grid follows neck movement live. Works best in a quiet room; long held sustain repeats notes.",
         BLUE),
    ]
    dy = Inches(1.26)
    for dtitle, dsub, ddesc, dcol in demos:
        add_card(slide, Inches(7.05), dy, Inches(5.68), Inches(1.78), dtitle, accent=dcol, title_size=12)
        add_text_box(slide, Inches(7.21), dy + Inches(0.48), Inches(5.36), Inches(0.30),
                     dsub, font_size=9.6, bold=True, color=dcol, font_name=FONT_MONO)
        add_text_box(slide, Inches(7.21), dy + Inches(0.82), Inches(5.36), Inches(0.88),
                     ddesc, font_size=10.6, color=NAVY_MID, line_spacing=1.2)
        dy += Inches(1.94)
    set_notes(slide, 13)


def build_slide_14_conclusion(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_slide_bg(slide, NAVY)
    add_rect(slide, Inches(0), Inches(0), Inches(0.22), SLIDE_H, EMERALD)
    add_rect(slide, Inches(12.85), Inches(0), Inches(0.483), SLIDE_H, NAVY_MID)

    add_text_box(slide, Inches(0.85), Inches(0.65), Inches(6.0), Inches(0.32),
                 "Conclusion", font_size=12, bold=True, color=EMERALD)
    add_text_box(slide, Inches(0.85), Inches(1.02), Inches(11.4), Inches(0.80),
                 "Main goals and stretch tests completed", font_size=34, bold=True, color=WHITE)

    summary = [
        ("Deep CV results",
         "- 0.997 leaked vs. 0.804 leak-free Mask mAP@0.5\n- +41.5 pts from COCO pretraining\n- 505 boxes fixed + 10-video leak fixed\n- 3.1 ms/frame inference (L4 GPU)",
         BLUE),
        ("Tab accuracy",
         "- 82.2% core 20-clip acc. (goal >= 75%)\n- +39.9 pts on ambiguous pitches\n- 90.0% frets 0-12 clean | 71.7% overdrive\n- 0 hand errors after left-side filter",
         EMERALD),
        ("Code and demo",
         "- Reproducible seed=0 Colab notebooks\n- Editable tabs with '?' + top-2 hints\n- Live webcam EMA grid + live mic tab\n- Clear limits documented for future work",
         PURPLE),
    ]
    sw = Inches(3.65)
    for i, (stitle, sbody, scol) in enumerate(summary):
        sx = Inches(0.85) + i * (sw + Inches(0.25))
        add_rect(slide, sx, Inches(2.15), sw, Inches(2.55), NAVY_MID, border_color=scol, border_pt=1.5, rounded=True)
        add_text_box(slide, sx + Inches(0.18), Inches(2.30), sw - Inches(0.36), Inches(0.38),
                     stitle, font_size=14, bold=True, color=WHITE)
        add_text_box(slide, sx + Inches(0.18), Inches(2.78), sw - Inches(0.36), Inches(1.78),
                     sbody, font_size=11.0, color=RGBColor(0xCB, 0xD5, 0xE1), line_spacing=1.35)

    add_rect(slide, Inches(0.85), Inches(5.12), Inches(11.45), Inches(1.55), RGBColor(0x16, 0x24, 0x3D),
             border_color=EMERALD, border_pt=1.2, rounded=True)
    add_text_box(slide, Inches(1.1), Inches(5.26), Inches(10.95), Inches(0.55),
                 "Thank you! Questions and discussion", font_size=24, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
    add_text_box(
        slide, Inches(1.1), Inches(5.86), Inches(10.95), Inches(0.65),
        "Johann Sebastian Y. Geromo (2023-0238) | MSU-IIT | CSC173 Deep Computer Vision\n"
        "GitHub: https://github.com/Jojo-08/TabSight",
        font_size=12, color=MUTED_DARK, align=PP_ALIGN.CENTER, line_spacing=1.3
    )
    set_notes(slide, 14)


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------
def main():
    prs = Presentation()
    prs.slide_width = SLIDE_W
    prs.slide_height = SLIDE_H

    build_slide_01_title(prs)
    build_slide_02_problem(prs)
    build_slide_03_related_work(prs)
    build_slide_04_architecture(prs)
    build_slide_05_why_yolo(prs)
    build_slide_06_dataset(prs)
    build_slide_07_yolo_results(prs)
    build_slide_08_problems_fixes(prs)
    build_slide_09_viterbi_output(prs)
    build_slide_10_core_results(prs)
    build_slide_11_stretch(prs)
    build_slide_12_ethics_future(prs)
    build_slide_13_demo(prs)
    build_slide_14_conclusion(prs)

    prs.save(str(OUT_PPTX))
    print(f"Saved 14-slide presentation -> {OUT_PPTX}")


if __name__ == "__main__":
    main()
