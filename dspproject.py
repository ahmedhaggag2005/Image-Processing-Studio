import numpy as np

def pad_image(image, pad_height, pad_width):
    if len(image.shape) == 2:
        h, w = image.shape
        padded = np.zeros((h + 2 * pad_height, w + 2 * pad_width), dtype=image.dtype)
        padded[pad_height:pad_height + h, pad_width:pad_width + w] = image
    else:
        h, w, c = image.shape
        padded = np.zeros((h + 2 * pad_height, w + 2 * pad_width, c), dtype=image.dtype)
        padded[pad_height:pad_height + h, pad_width:pad_width + w, :] = image
    return padded

def convolve_2d(image, kernel):
    kernel = np.flipud(np.fliplr(kernel))
    k_h, k_w = kernel.shape
    pad_h, pad_w = k_h // 2, k_w // 2
    padded = pad_image(image, pad_h, pad_w).astype(np.float64)
    if image.ndim == 2:
        windows = np.lib.stride_tricks.sliding_window_view(padded, (k_h, k_w))
        output = np.einsum('ijkl,kl->ij', windows, kernel)
    else:
        windows = np.lib.stride_tricks.sliding_window_view(padded, (k_h, k_w), axis=(0, 1))
        output = np.einsum('ijckl,kl->ijc', windows, kernel)
    return np.clip(output, 0, 255).astype(np.uint8)

def median_filter(image, size):
    pad = size // 2
    padded = pad_image(image, pad, pad).astype(np.float64)
    if image.ndim == 2:
        windows = np.lib.stride_tricks.sliding_window_view(padded, (size, size))
    else:
        windows = np.lib.stride_tricks.sliding_window_view(padded, (size, size), axis=(0, 1))
    return np.median(windows, axis=(-2, -1)).astype(np.uint8)

def apply_blur(image):
    kernel = np.ones((3, 3), dtype=np.float64) / 9.0
    return convolve_2d(image, kernel)

def apply_sharpen(image):
    kernel = np.array([[0,-1,0],[-1,5,-1],[0,-1,0]], dtype=np.float64)
    return convolve_2d(image, kernel)

def apply_edge_detection(image):
    kernel = np.array([[-1,-1,-1],[-1,8,-1],[-1,-1,-1]], dtype=np.float64)
    return convolve_2d(image, kernel)
