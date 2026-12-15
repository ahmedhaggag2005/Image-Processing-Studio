# Image Processing Studio

An interactive desktop image-processing application. Load an image, apply point, spatial or
frequency-domain operations, compare the result against the original, and export it.

Built as the Project 6 deliverable for the Image Processing course (FCIS, Ain Shams University).

![Logo](logo.png)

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
| Sharpen | 3 × 3 Laplacian, strength 0 … 100% |
| Edge detection | 3 × 3 |

### Frequency domain — `frequency_domain.py`
A radix-2 FFT written from scratch (no `numpy.fft`), then the filtering built on top of it.

- Cooley–Tukey FFT along each axis: bit-reversed indexing, twiddle factors, tiled transpose,
  and column blocking so large images stay inside memory.
- `fft_2d`, `ifft_2d`, `fftshift`, `ifftshift`, plus padding and cropping helpers.
- Low-pass and high-pass masks: ideal, Butterworth (order n) and Gaussian, with a cutoff radius
  of 10 … 200.
- Magnitude-spectrum viewer.
- Preview path on a downscaled copy so the sliders stay responsive on large images.

### Interface — `gui.py`
- Dark themed Qt (PySide6) interface with a canvas, per-category control panels and sliders.
- Undo / redo history (`Ctrl+Z` / `Ctrl+Y`).
- Compare with original, side by side, with its own zoom.
- Zoom, pan, fit-to-window.
- Export the processed image.
- Processing runs on a worker thread with a progress indicator, so the window never freezes.

### Not implemented yet
The Histogram category (visualisation, equalisation, contrast stretch) and two buttons in the
Spatial panel (emboss, median filter) are placeholders that report "coming soon".

## Project structure

| Path | What it is |
|---|---|
| `gui.py` | The application: window, canvas, panels, history, threading |
| `point_operations.py` | Brightness, contrast, negative, grayscale, gamma, thresholding |
| `spatialFiltering.py` | Convolution, mean/Gaussian blur, sharpen, edge detection |
| `frequency_domain.py` | From-scratch FFT, masks, frequency filtering, spectrum |
| `gui.spec` | PyInstaller build definition (windowed, `logo.ico`) |
| `samples/` | Sample images for testing |
| `logo.png`, `logo.ico` | Application icon |

## Requirements

- Python 3.10 or newer
- `PySide6`
- `numpy`

```bash
pip install PySide6 numpy
```

## Run

```bash
python gui.py
```

## Build a standalone executable

```bash
pip install pyinstaller
pyinstaller gui.spec
```

The executable is written to `dist/`.

## Usage

1. Open an image from the toolbar.
2. Pick a category on the left, then adjust the parameters.
3. Apply. The result appears on the canvas and is added to the history.
4. Compare with the original, or export the result.
