# Image Processing Studio

An interactive desktop image-processing application. Load an image, apply point, spatial,
histogram, frequency-domain or geometric operations, compare the result against the original,
and export it.

Built as the Project 6 deliverable for the Image Processing course (FCIS, Ain Shams University).

![Logo](logo.png)

## Team

Project 6, the complete project: the five operation modules and the interface are all
implemented. The five modules and their authors:

| File | Author | Student ID |
|---|---|---|
| `point_operations.py` | عبدالرحمن وليد محمود عطية | 2023170323 |
| `spatialFiltering.py` | زياد هشام زكى أحمد طه | 2023170245 |
| `histogram_processing.py` | محمد رجب محمد قرني | 2023170495 |
| `frequency_domain.py` | يوسف محمد شعبان علي | 20241701033 |
| `frequency_domain.py` | يوسف امير امام امام | 20241701009 |
| `geometric_transformations.py` | أحمد حجاج أحمد شعبان | 20241700022 |

| Part | File | Written by |
|---|---|---|
| Point operations (brightness, contrast, negative, grayscale, gamma, thresholding) | `point_operations.py` | عبدالرحمن وليد محمود عطية — 2023170323 |
| Spatial filtering (2D convolution, mean/Gaussian blur, sharpen, edge detection, emboss, median noise removal) | `spatialFiltering.py` | زياد هشام زكى أحمد طه — 2023170245 |
| Histogram processing (histogram, equalisation, contrast stretch) | `histogram_processing.py` | محمد رجب محمد قرني — 2023170495 |
| Frequency domain (from-scratch FFT, masks, filtering, spectrum) | `frequency_domain.py` | يوسف محمد شعبان علي — 20241701033، يوسف امير امام امام — 20241701009 |
| Geometric transformations (rotation, scaling, translation, three interpolations) | `geometric_transformations.py` | أحمد حجاج أحمد شعبان — 20241700022 |
| Interface (window, canvas, panels, history, threading) | `gui.py` | يوسف محمد شعبان علي — 20241701033، أحمد حجاج أحمد شعبان — 20241700022، محمد رجب محمد قرني — 2023170495 |

The Windows executable (gui.exe) is in the repository: https://github.com/ahmedhaggag2005/Image-Processing-Studio/raw/main/dist/gui.exe. This is the latest build and it contains all five sections.

## Features

### Point operations — `point_operations.py`
| Operation | Parameters |
|---|---|
| Brightness | −100 … +100 |
| Contrast | 0.01× … 2.00× |
| Image negative | — |
| Grayscale | luminance 0.299 R + 0.587 G + 0.114 B |
| Gamma correction | 0.1 … 5.0 |
| Thresholding | 0 … 255 |

### Spatial filtering — `spatialFiltering.py`
Zero-padded 2D convolution implemented from scratch, with the kernels built in code.

| Operation | Kernel |
|---|---|
| Mean (box) blur | k × k, k = 3 … 11 (odd) |
| Gaussian blur | k × k, σ = k / 6, k = 3 … 11 (odd) |
| Sharpen | 3 × 3 sharpening kernel, strength 0 … 100% |
| Edge detection | 3 × 3 |
| Emboss | 3 × 3 relief kernel, output offset by +128 |
| Noise removal (median) | 3 × 3 median, clears salt-and-pepper noise |

The page stacks whatever is enabled in one fixed order: mean blur, Gaussian blur, sharpen, edge
detection, emboss, then median. Each step is off at its default (k = 3 for the two blurs, 50%
for the sharpen strength), so any combination can be switched on and previewed live, and
**Apply** commits the combined result to the history.

### Frequency domain — `frequency_domain.py`
A radix-2 FFT written from scratch (no `numpy.fft`), then the filtering built on top of it.

- Cooley–Tukey FFT along each axis: bit-reversed indexing, twiddle factors, tiled transpose,
  and column blocking so large images stay inside memory.
- `fft_2d`, `ifft_2d`, `fftshift`, `ifftshift`, plus padding and cropping helpers.
- Low-pass and high-pass masks: ideal, Butterworth (order n) and Gaussian, with a cutoff radius
  of 10 … 200.
- Magnitude-spectrum viewer with a log scale view, log(1 + |F|), and a linear view, both
  stretched to the 1st-99.5th percentile so the structure is visible.
- Every control change previews the filtered result live, computed on a downscaled copy so
  dragging stays responsive; Apply runs the same filter at full resolution and adds it to the
  history.

### Histogram processing — `histogram_processing.py`
Plain Python loops over pixel lists, no NumPy in this module.

| Action | What it does |
|---|---|
| Show Histogram | draws the grayscale intensity distribution, 0 … 255, in its own window |
| Equalize Histogram | contrast-limited histogram equalisation, so a few dominant intensities do not swallow the rest of the range |
| Contrast Stretch | remaps the luminance between the **Min Threshold** and **Max Threshold** sliders (0 … 255, the two never cross) onto the full 0 … 255 range |
| Auto Stretch (1%–99%) | picks the stretch limits from the image histogram, ignoring the darkest and brightest 1% of pixels, then applies the stretch |
| Preview Stretch | applies the stretch with the limits currently on the sliders |
| Apply Histogram Operation | commits the previewed result to the history |

Equalisation and stretching are computed on luminance and then re-applied as a per-pixel
brightness delta, so a colour image keeps its colours instead of turning grey.

### Geometric transformations — `geometric_transformations.py`
Forward matrices built in code, inverse mapping over the destination canvas, and the
interpolation written from scratch.

| Control | Range |
|---|---|
| Interpolation | Nearest Neighbor, Bilinear (default), Bicubic |
| Rotation | −360° … +360°, around the image centre |
| Scaling | 0.1× … 5.0× |
| Translation | X and Y offset in pixels, −500 … +500, the same range for every image |

The destination canvas is resized to fit the rotated and scaled image, and the area outside the
picture is left transparent. The offset is a pixel shift applied after the rotation and the
scaling, so it moves the picture inside the canvas the transformation produced; an offset larger
than the canvas moves part of the picture out of view. Moving a control previews the result after
a short debounce, and **Apply Transformation** commits it to the history.

### Interface — `gui.py`
- Dark themed Qt (PySide6) interface with a canvas, per-category control panels and sliders.
- The five section buttons in the side panel carry a coloured icon drawn in code (no image
  files, no extra dependency): a sky-blue slider bank for Point Operations, a green grid of
  cells for Spatial Filtering, a violet wave for Frequency-Domain, amber bars for Histogram
  Processing and a pink square turning into a diamond with an arrow for Geometric
  Transformations. They are 24 px, share one stroke weight and one rounded shape language, and
  each keeps its own colour in the normal and the selected state. Every other button in the
  window, including the toolbar, the operation pages and the panel footer, is text only.
- The Histogram and Geometric pages group their controls in bordered panels, one per block of
  controls, and every control carries a one-line tooltip.
- **Open Image** button in the toolbar, or `Ctrl+O`, opens the same file dialog as double-clicking
  the canvas.
- Drag an image file (png, jpg, jpeg, bmp, gif, tiff, webp) from Explorer onto the window or the
  canvas to load it; the canvas highlights while an image is dragged over it and non-image files
  are ignored.
- Undo / redo history (`Ctrl+Z` / `Ctrl+Y`). **Discard Changes** asks for confirmation first,
  with Cancel as the default button, and only when there is something to discard.
- **Close Image** unloads the image completely and returns to the empty start state (both panes
  empty, history cleared, zoom back to 100%, operations menu shown); it asks for confirmation
  first, with Cancel as the default, and only when an image is loaded. Unlike Discard Changes it
  does not keep the original image around.
- **History** button opens a 200 px panel on the left of the canvas listing every step in
  order, from "Original image" to the latest one, with the current step highlighted; clicking
  a row jumps straight to the state after that step. It follows undo, redo and discard.
- **Curtain Compare** replaces the split view with one pane where the original and the result sit
  on top of each other, split by a draggable divider: original on the left, result on the right,
  each labelled in its own colour. It starts at 50%, the divider can be dragged anywhere across
  the image (or nudged with the arrow keys) and the same zoom and fit controls drive it. Esc or
  the button returns to the split view without touching the image, the history or the zoom. It is
  disabled until there is a processed result to compare.
- **Show Difference** swaps the Processed pane for |original - processed| and relabels it
  "Difference" in amber; pressing it again brings the result back. It never touches the
  history or the stored result.
- **Clean View** (or `Ctrl+Shift+C`) hides the toolbar and the side panel so the two panes
  fill the window. While it is on, a small **Exit Clean View** button floats in the top-right
  corner of the window; it, `Esc`, or the toolbar button brings everything back exactly as it
  was, including the history panel if it was open. The floating button is only there in Clean
  View, and it steps aside while the curtain compare or full screen is open. Unlike `F11`
  Clean View keeps the split view.
- Every slider has an editable number box beside it, so an exact value can be typed instead
  of dragged; the two stay in step and respect the slider's range.
- Hovering a filter, an operation button or a slider shows a one-line explanation.
- Keyboard: `Ctrl+O` open, `Ctrl+S` export, `Ctrl+0` fit, `Ctrl++` / `Ctrl+-` zoom in and out,
  `Ctrl+scroll wheel` zoom on the canvas, `F11` full screen, `Esc` leaves Clean View or full
  screen.
- Always-on side-by-side view: the original image and the processed result next to each other,
  each labelled, sharing the same zoom and fit behaviour.
- Zoom readout stays truthful: **Fit** writes the real factor into the zoom box, typing a value
  takes over from there, and both survive resizes, undo and discard.
- Panning is synchronised: dragging the image in either pane (or moving one scrollbar) moves the
  other pane to the same offset, so the two views stay aligned.
- An info badge in the corner of the canvas shows the file name, the pixel dimensions, RGB or
  Grayscale, and how long the last operation took in milliseconds.
- **Export Comparison PNG** saves the original and the processed result side by side, with the
  Original / Processed captions, at full resolution (scaled to at most 2000 px wide) for a report.
- **Report** writes a PDF of the session: the file name and the date at the top, then every
  applied step in order with its parameters and a before/after pair of images, and the final
  result on the last page. Images are scaled to the page width, the pages continue as needed and
  each one is numbered. It opens a save dialog, so the file goes wherever you choose.
- **Save PNG** in the spectrum window writes the spectrum currently on screen (log or linear,
  whichever the checkbox is showing) as a PNG, at full resolution.
- Closing the window with work that has not been exported asks first, in the same dark dialog
  with Cancel as the default; nothing is asked when there is nothing to lose or the result has
  already been exported, and Close Image and Discard Changes never trigger it.
- `F11` opens the current image alone on a full screen view with Fit applied (processed result if
  there is one, otherwise the original); `Esc` or `F11` returns to the split view without touching
  the history.
- Zoom, pan, fit-to-window: **Fit** scales both panes to the largest size that still fits the
  canvas without cropping, sizes each pane exactly to its image so there is no empty band
  around it, and re-fits on every window resize and maximise.
- Export the processed image.
- Processing runs on a worker thread with a progress indicator, so the window never freezes.
- Nine sound events over eight files, played with QtMultimedia and mapped in one small table at
  the top of `gui.py` (`SOUND_EVENTS`), so more can be added by dropping a file in `sounds/`
  and adding a line: `snd-1.mp3` plays once when the window opens, `snd-2.mp3` plays when the
  program closes after any unsaved-changes prompt has been answered, `snd-3.mp3` plays when a
  discard is confirmed after the reset has already happened, `snd-4.mp3` plays on entering
  Clean View and on entering Curtain Compare (nothing plays when either is left), and
  `snd-5.mp3` plays on the moment Export is pressed, before the save dialog opens, and
  `snd-6.mp3` plays when the Close Image confirmation appears, and `snd-7.mp3` runs while an
  operation is working, starting when the loading overlay appears and stopping the moment the
  result lands, so it is cut short when the operation is quick. Closing the program plays only
  the closing sound, with or without the unsaved-changes warning in front of it. Playback never blocks the interface: the
  window appears at once, the reset is not delayed, and everything stays usable while a sound
  runs. Only closing waits: the program lets the closing sound finish (with a two-second safety
  margin on top of the file's length) before it quits. `click.wav` is a short two-note chime
  played on every enabled button press, in the toolbar, the operation pages, the side panel, the
  dialogs and the Clean View exit button; it is played at 60% of the player volume against 35%
  for the voice clips, so it stays clearly softer, it never stacks on fast clicking, it is
  silent on disabled buttons, and it is dispatched from an application-wide event filter that
  only reads the mouse press, so it cannot delay or block the click. A missing file or an
  unavailable audio backend is ignored silently, so the app always starts and always closes.
  The folder is bundled by `gui.spec`, and the paths are resolved from the script directory, or
  from the PyInstaller extraction folder when frozen.

## Demo video

`demo/demo.mp4` is a four-minute screen recording of the application: opening an image, point
operations, spatial filtering, the frequency-domain page with a high-pass filter and the
magnitude spectrum, Clean View, and closing the image. It was recorded before the histogram and
geometric pages were added, so those two pages are not shown in it.

## Screenshots

![Logo](logo.png)

Sample images for testing are in `samples/`:

- `samples/1.jpg`, `samples/2.webp`, `samples/3.webp`, `samples/camera_original-1.png`,
  `samples/test-image-500x500.jpg`
- `samples/POINT OPERATIONS TST.png` is a thresholding result, and
  `samples/Comparison POINT OPERATIOMS.png` is the original and the result side by side, exported
  from the app.
- `samples/photo_2026-12-16_21-32-29.jpg`, `samples/photo_2026-12-16_21-32-36.jpg`,
  `samples/photo_2026-12-16_21-51-34.jpg` and `samples/photo_2026-12-16_21-51-52.jpg` are photos
  used while testing.

![Sample image](samples/1.jpg)

![Test image](samples/test-image-500x500.jpg)

## Project structure

| Path | What it is |
|---|---|
| `gui.py` | The application: window, canvas, panels, history, threading |
| `point_operations.py` | Brightness, contrast, negative, grayscale, gamma, thresholding |
| `spatialFiltering.py` | Convolution, mean/Gaussian blur, sharpen, edge detection, emboss, median noise removal |
| `frequency_domain.py` | From-scratch FFT, masks, frequency filtering, spectrum |
| `histogram_processing.py` | Histogram, equalisation, contrast stretch |
| `geometric_transformations.py` | Rotation, scaling, translation matrices and the three interpolations |
| `gui.spec` | PyInstaller build definition (windowed, `logo.ico`) |
| `demo/` | Screen recording of the application (`demo.mp4`, four minutes) |
| `dist/` | The built Windows executable, `gui.exe` |
| `samples/` | Sample images for testing |
| `sounds/` | Short sounds the interface plays (`snd-1.mp3` at startup, `snd-2.mp3` when closing, `snd-3.mp3` on a confirmed discard, `snd-4.mp3` on entering Clean View or Curtain Compare, `snd-5.mp3` on Export, `snd-6.mp3` on the Close Image dialog, `snd-7.mp3` while an operation runs, `click.wav` on every enabled button press) |
| `logo.png`, `logo.ico` | Application icon |

## Requirements

- Python 3.10 or newer
- `PySide6` (the full package, which includes QtMultimedia for the sounds)
- `numpy`

```bash
pip install PySide6 numpy
```

## Run

```bash
python gui.py
```

## Download (Windows executable)

No Python and no packages are needed to run the app.

1. Download **gui.exe** directly: https://github.com/ahmedhaggag2005/Image-Processing-Studio/raw/main/dist/gui.exe
   This is the latest build and it contains all five sections: point, spatial, histogram, frequency-domain and geometric.
2. Put the file in any folder and double-click it.
3. If Windows shows "Windows protected your PC", click **More info** then **Run anyway**. The executable is not code-signed, so this warning is expected.
4. Click **Open** and pick one of the images in `samples/`.

The executable in `dist/` bundles all five modules and the sounds, so every feature described
above is in it. Build a fresh one with the steps below after any change.

## Build a standalone executable

```bash
pip install pyinstaller
pyinstaller gui.spec
```

The executable is written to `dist/`.

## Usage

1. Open an image from the toolbar.
2. Pick a category on the right, then adjust the parameters.
3. Apply. The result appears in the Processed pane and is added to the history.
4. Compare the two panes, or export the result.
