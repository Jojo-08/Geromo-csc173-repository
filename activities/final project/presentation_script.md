# TabSight video presentation script and Q&A notes

- Presenter: Johann Sebastian Y. Geromo (2023-0238), MSU-IIT, CSC173 Deep Computer Vision (AY 2026-2027 Sem 1)
- Project: TabSight: Automatic Guitar Tablature Generation from Cover Videos Using Deep Computer Vision and Audio Analysis
- Target runtime: about 8:00 to 9:00 total (around 6:30 for slides plus 1:45 to 2:00 for the demo at the end, spoken at roughly 130 words per minute)
- Matching slides: `CSC173_Geromo_TabSight_Presentation.pptx` (every slide below matches the PowerPoint Speaker Notes word for word)

---

## Slide-by-slide spoken script

### Slide 1: Title slide `[0:00 - 0:25]`
> *[Show Slide 1]*  
> Hi everyone. My name is Johann Sebastian Geromo, a fourth-year Computer Science student here at MSU-IIT. For my CSC173 Deep Computer Vision final project, I built TabSight, a system that turns ordinary guitar cover videos into editable guitar tabs using computer vision and audio analysis. Today I will explain why audio alone is not enough, how the model and geometry work, the bugs and problems I ran into along the way, my test results, and a demo at the end.

---

### Slide 2: Why audio alone is not enough `[0:25 - 1:05]`
> *[Show Slide 2 and point to the fretboard drawing on the right]*  
> Lots of guitarists post cover videos online, and if you want to learn a riff from a video, reading standard sheet music or guessing by ear is slow. The real problem is that audio alone cannot tell you where to put your fingers. Unlike a piano where one note means one key, a guitar plays the exact same pitch on different strings and frets. For example, the note D3 can be played open on string 4, or pressed on string 5 at fret 5. Across frets 0 to 12, around 85 percent of notes have two to four valid spots.
>
> My project has three main goals using just one normal camera. First, train a segmentation model called YOLOv8n-seg to find fret zones on a guitar neck, aiming for at least 0.85 Mask mAP at 0.5. Second, combine those fret zones, hand tracking, and audio pitch detection to output an editable text tab with at least 75 percent position accuracy on new test clips. Third, build a sequence solver called Viterbi and compare it against audio-only and step-by-step greedy baselines.

---

### Slide 3: What others built and what is still missing `[1:05 - 1:40]`
> *[Show Slide 3]*  
> Earlier guitar transcription projects mostly fall into two groups. Audio-only approaches like GuitarSet use special hexaphonic pickups attached to each string, while TabCNN uses a neural network on audio spectrograms. Neither can look at the video to check where the guitarist's hand actually is.
>
> On the computer vision side, a recent paper called TapToTab combines YOLO fret detection with simple frame-by-frame overlap between the hand and the fret boxes. That breaks easily when your fingers hide the frets, when room lights reflect off the fretboard, or when an unused finger hovers over the wrong string. TabSight improves on this in four ways: using guitar fret math to fill in hidden frets, using a sequence solver called Viterbi instead of single-frame guessing, testing properly without video data leakage, and outputting an editable tab with question marks on uncertain notes plus a live webcam mode.

---

### Slide 4: How TabSight works step by step `[1:40 - 2:25]`
> *[Show Slide 4 and trace left to right]*  
> Here is how the whole pipeline works from video input to guitar tab. The video splits into three branches. First, our trained YOLOv8n-seg model reads the video frames and traces out the 12 fret zones as polygon shapes. Since the guitar neck can be tilted, we use a line-fitting method called PCA to find the angle of the neck, then use a fitting method called RANSAC together with standard guitar fret spacing math (called 12-tone equal temperament, where frets get closer together by a factor of two to the minus f over 12) to build a clean 6-string by 12-fret grid.
>
> Second, Google's MediaPipe hand tracker finds the pixel positions of the four fretting fingertips. Third, an audio library called librosa finds the exact moment each note is plucked (called an onset) and estimates its pitch using a pitch tracker called pYIN. Finally, a sequence solver called Viterbi combines the grid, fingertips, and pitch candidates over the whole riff to write an editable text tab.

---

### Slide 5: Why I picked YOLOv8n-seg `[2:25 - 3:05]`
> *[Show Slide 5]*  
> Why did I use YOLOv8n-seg instead of a regular object detector, U-Net, or Mask R-CNN? First, regular YOLO only draws flat rectangles around objects. Because a guitar neck is tilted on camera, flat rectangles overlap neighboring frets. Instance segmentation traces exact slanted polygons around each fret, giving clean left and right fretwire edges for our grid math.
>
> Second, the nano size of YOLOv8n-seg is tiny: 3.27 million parameters, 11.5 GFLOPs, and a 7-megabyte file. It runs in 3.1 milliseconds per frame on an L4 GPU and works smoothly on my laptop CPU during the live webcam demo, unlike heavier two-stage models like Mask R-CNN. Third, starting from COCO pretrained weights (a model already trained on everyday objects) instead of random numbers gave me a huge head start on a small 659-image dataset, improving validation accuracy by 41.5 percentage points over training from scratch.

---

### Slide 6: Cleaning the dataset and catching data leakage `[3:05 - 3:45]`
> *[Show Slide 6 and point to the sample grid on the right]*  
> Before training, I wrote an audit script to inspect the public Roboflow Guitar Fretboard v4 dataset, which has 922 images. Right away, I caught three things. First, the dataset only labels 12 fret zones (Zone1 to zone12) and has no Hand class, so I used MediaPipe for the hands. I also skipped the Kaggle fretboard dataset from my early proposal because it only masks the entire neck as one blob instead of individual frets.
>
> Second, 505 annotations were plain rectangle boxes instead of polygon outlines, mostly from one video, so I wrote `fix_box_labels.py` to convert them into 4-corner polygons with zero dropped labels. Third, looking at the YouTube video IDs inside the filenames showed that all 10 source videos were mixed across train, validation, and test splits. To stop the model from memorizing the same guitars, I added a video-grouped split (`seed=0`) with 7 training videos (659 images), 1 unseen validation video (35 unique frames), and 2 unseen test videos (74 unique frames).

---

### Slide 7: YOLOv8n-seg experiments and results `[3:45 - 4:25]`
> *[Show Slide 7 and point to Table A, Table B, and the bottom training plots]*  
> To measure segmentation quality, we use Mask mAP at 0.5, which checks how well the predicted fret polygons overlap at least 50 percent of the ground-truth polygons. On the exact same 35-frame unseen validation video, training from random weights from scratch reached only 0.245. Using COCO pretrained weights jumped to 0.642 without horizontal flip, and 0.660 with horizontal flip enabled (`fliplr=0.5`), a 41.5-point gain from transfer learning and 1.8 points from flipping.
>
> Table B shows why checking for video leakage mattered. On the default Roboflow split, test Mask mAP at 0.5 looked almost perfect at 0.997 because frames from the same 10 videos were in training. On our leak-free split of completely unseen YouTube guitars, the true test score is 0.804 at 3.1 milliseconds per frame. In the loss plots below, validation accuracy peaks at Epoch 24 and starts overfitting afterward, so early stopping stopped training cleanly at Epoch 44.

---

### Slide 8: Problems I ran into and how I fixed them `[4:25 - 5:10]`
> *[Show Slide 8 and point to the top vs. bottom image on the right]*  
> Testing on my own unseen PRS guitar (which has bird inlays instead of dots) exposed five practical bugs that I had to fix. First, look at the top image on the right: my fretting hand and lamp glare caused raw YOLO to miss Frets 1 to 4 and mislabel higher frets. Anchoring our RANSAC fret-spacing fit near Zone 1 recovered the entire 6-by-12 grid and raised core tab accuracy from 63.6 percent to 82.2 percent.
>
> Second, MediaPipe grabbed my strumming hand on 21 notes, so I filtered it to keep only the headstock-side hand (`--fretting-side left`), dropping hand-occlusion errors from 21 down to zero. Third, background room noise triggered fake notes, which I fixed with a loudness gate (0.15 RMS) and a 150-millisecond minimum gap between notes. Finally, in live webcam mode the grid froze when I moved the guitar, so I added a running average (called EMA smoothing) over the last 3 frames so the grid follows smoothly.

---

### Slide 9: How the Viterbi solver picks the final tab `[5:10 - 5:40]`
> *[Show Slide 9 and point to the sample tab and onset strip]*  
> Once we have the 6-by-12 grid, fingertips, and pitch candidates, how does TabSight choose the final fret? Instead of picking the closest fret one note at a time, the Viterbi decoder scores the entire sequence of notes together. For pressed frets, it measures the pixel distance from the closest fingertip to that cell (allowing more leeway across the width of a finger pad than across fret wires).
>
> For open strings (fret 0), there is no finger on the nut, so we give open strings a fixed baseline cost (2.2) plus a penalty if a finger looks like it is muting that string. Between notes, it adds a transition cost if the hand jumps suddenly. On the pilot clip shown here, Viterbi got all 12 notes right (100 percent) and put question marks next to two close calls with top-two alternatives printed at the bottom.

---

### Slide 10: Testing on 20 unseen guitar clips `[5:40 - 6:15]`
> *[Show Slide 10 and point to the two charts at the bottom]*  
> For the main benchmark, I recorded 20 unseen test riffs covering frets 0 to 5, with 242 total notes where 148 are pitch-ambiguous. To score fairly even if the audio detector misses one note or adds an extra pluck, I used Needleman-Wunsch sequence alignment on the pitches before counting string-fret matches. Audio caught 240 of 242 onsets with 93.4 percent pitch accuracy.
>
> Picking the lowest fret from audio alone scored 57.9 percent overall and only 33.1 percent on ambiguous notes. Frame-by-frame greedy vision jumped to 81.0 percent, and our Viterbi decoder reached 82.2 percent overall (beating our 75 percent goal) and 73.0 percent on ambiguous notes. On mixed riffs that shift hand position, Viterbi beat greedy 86.0 to 82.6 percent, and 7 clips scored 100 percent (including `riff13`, where audio-only got 8.3 percent). Looking at the 43 errors, 27 came from neck movement in `riff06` and `riff07`, 11 from wrong pitches mostly in `riff02`, 5 from missed onsets, and zero from hand occlusion.

---

### Slide 11: Stretch tests: frets 0 to 12 and overdrive `[6:15 - 6:45]`
> *[Show Slide 11]*  
> I also ran two stretch tests across frets 0 to 12 on 5 clips totaling 60 notes, where 85 percent of notes are ambiguous. With a clean guitar tone, audio-only lowest-fret collapsed to 20.0 percent overall and 7.8 percent on ambiguous notes. TabSight's Viterbi decoder reached 90.0 percent overall and 90.2 percent on ambiguous notes, making only 1 visual mistake out of 55 correct-pitch notes.
>
> Next, I re-recorded the exact same 5 riffs with heavy amp overdrive. Pitch accuracy actually stayed high at 98.3 percent, but distorted sustain triggered 7 extra false onsets (67 vs. 60 ground-truth notes) and shifted onset timing slightly. That caused 16 visual timing errors, bringing Viterbi to 71.7 percent overall and 64.2 percent strict accuracy, still ahead of greedy (70.0 percent) and three times higher than audio-only (21.7 percent).

---

### Slide 12: Ethics, honest limits, and what I would improve next `[6:45 - 7:20]`
> *[Show Slide 12]*  
> To keep the evaluation honest, let's look at ethics, limits, and next steps. On data bias, the 10 YouTube training videos mostly show right-handed guitars with dot inlays, so testing on my unseen PRS bird-inlay guitar and adding flags for camera side and string order helped check generalization. All videos stay below shoulder level so no faces are recorded, and editable tabs let cover artists keep proper credit. All code, Colab notebooks, and deterministic `seed=0` splits are on GitHub, and I used AI coding tools for debugging help and cleaning up documentation.
>
> Aside from monophonic riffs and standard tuning, testing the live microphone mode added two important real-world limits: it only works cleanly with an isolated guitar in a quiet room because background noise triggers notes, and holding out a long sustained note causes the live tab to repeat the same fret number. Four concrete fixes come next: bringing the live moving-grid tracker into offline evaluation to fix neck drift, adding noise filtering, sustain-hold detection, and polyphonic pitch models like Basic Pitch, expanding training data to more guitars and frets 13 to 22, and exporting ONNX plus a browser demo.

---

### Slide 13: System demo `[7:20 - 9:00]`
> *[Show Slide 13, then switch between the two rendered videos and the live webcam window]*  
> Now let's see TabSight running in three demos.
>
> **[Part 1: Play `demo/stretch01_clean_demo.mp4` (~35 sec)]**  
> First is our clean frets 0 to 12 test clip. You can see the cyan nut line, green-tinted zones 1 to 5, the six tapered strings, and the colored fingertip dots. As each note plays *[pause 4-5 seconds so the viewer hears the audio and watches the tab scroll]*, the decoder highlights the active fret cell and prints the string and fret number on the scrolling tab bar at the bottom.
>
> **[Part 2: Play `demo/stretch01_overdrive_demo.mp4` (~30 sec)]**  
> Second is the same riff recorded with overdrive *[pause 4-5 seconds]*. The visual fretboard grid stays steady on the neck, though you can see a couple of extra triggers when distorted sustain rings out, matching what showed up in our overdrive benchmark.
>
> **[Part 3: Live Webcam `demo_realtime.py --source 0 --mirror --yolo-every 5 --live-mic` (~45 sec)]**  
> Finally, here is the live webcam and live microphone tab generator running on my laptop. As I tilt or shift the guitar, the running-average grid smoothly follows the neck. Pressing `Y` turns on the raw YOLOv8n-seg masks underneath so you can see how RANSAC stabilizes them. Pressing `F` switches between frets 0 to 5 and 0 to 12, and pressing `L` locks the grid. When I play single notes in a quiet room, the live tab updates right at the bottom and can be saved with `W`. Two honest limits you can see here: any room noise picked up by the mic creates false triggers, and if I hold one note for a long sustain, the simple volume trigger prints the same fret again.

---

### Slide 14: Conclusion and Q&A `[9:00 - 9:20]`
> *[Show Slide 14]*  
> To wrap up, TabSight shows that combining a small YOLOv8n-seg segmentation model, 12-TET fretboard geometry with RANSAC, MediaPipe hand tracking, and a Viterbi sequence solver can disambiguate guitar tabs from one ordinary camera. It met every main objective (0.804 leak-free test mAP and 82.2 percent core accuracy), finished all stretch tests (90.0 percent clean and 71.7 percent overdrive), and runs live on a laptop. Thank you for watching, and I am ready for questions.

---

## Professor defense Q&A cheat sheet (plain 20-second answers)

### Q1: Why did you use `YOLOv8n-seg` instead of plain `YOLOv8` boxes, `U-Net`, or `Mask R-CNN`?
> Regular YOLO only draws flat axis-aligned boxes, which overlap adjacent frets whenever the guitar neck is tilted on camera. Instance segmentation gives tilted polygon edges for accurate grid fitting. Compared to Mask R-CNN, the nano YOLOv8n-seg model is much smaller (3.27M parameters, 7.0 MB, 3.1 ms on GPU), so it runs live on a laptop CPU. Compared to semantic U-Net, instance segmentation outputs separate fret-zone IDs and confidence scores directly for RANSAC, and COCO pretraining improved validation mAP by 41.5 points over training from scratch.

### Q2: If YOLO already segments the frets, why do you still need RANSAC and the 12-TET equation?
> On a new guitar under real room lighting, fingers cover Zones 1 to 4 and glare creates shifted duplicate boxes. Because every standard guitar neck follows the physical 12-tone equal temperament formula (`s(f) = s_nut + L * (1 - 2^(-f/12))`), anchoring RANSAC near Zone 1 uses the clear surviving masks to ignore bad labels and fill in hidden frets plus tapered string lines. Without it, core tab accuracy was 63.6 percent; with it, accuracy jumped to 82.2 percent.

### Q3: Your default test Mask mAP@0.5 was `0.997`, but on the video split it dropped to `0.804`. Did your model fail?
> Not at all, catching that drop was an important check. When I inspected the YouTube IDs in the Roboflow filenames, all 10 source videos appeared across train, validation, and test splits, meaning `0.997` mostly measured memorizing frames from the same videos. When we split strictly by video so test guitars were completely unseen, the true cross-guitar Mask mAP@0.5 was `0.804`, which still supported 82.2 percent core and 90.0 percent 0-to-12 tab accuracy on my own unseen PRS guitar.

### Q4: Why use a Viterbi solver instead of simply picking the closest fret at each note (Greedy)?
> Greedy decoding judges each frame independently, so if another finger happens to hover near a valid candidate on a different string, greedy picks the wrong spot. Viterbi scores the entire note sequence together using fingertip distance, an explicit open-string cost (2.2) plus muting check, and a hand-movement penalty between consecutive notes. That sequence context helped Viterbi beat greedy on mixed position-shift riffs (`86.0%` vs `82.6%`) and overdrive (`71.7%` vs `70.0%`).

### Q5: Why did accuracy drop from `90.0%` (clean) to `71.7%` (overdrive) on the exact same riffs?
> Overdrive compresses the audio and makes notes sustain much louder and longer. Pitch estimation stayed accurate (`98.3%`), so the problem was not pYIN reading wrong notes. Instead, distorted sustain triggered 7 extra false onsets (`67` detected vs `60` ground truth) and shifted onset timestamps slightly, which made the vision lookup read the fingers mid-shift (`16` visual errors).

### Q6: Why does your new `--live-mic` mode struggle in noisy rooms and repeat notes on long sustain?
> Right now, `LiveMicListener` triggers on raw short-window RMS loudness (`--mic-thresh`), so background speech or room noise above that threshold gets treated as a pluck and produces false tab notes. For long sustain, once the short cooldown expires while the string is still ringing loudly, the threshold check fires a second event for the same held note. Fixing both requires frequency/guitar-bandpass filtering (or noise-floor estimation) plus a pitch-stability gate that checks whether the MIDI note and finger position actually changed before writing a new tab hit.
