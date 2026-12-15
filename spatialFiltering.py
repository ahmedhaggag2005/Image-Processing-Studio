#زياد هشام زكى أحمد طه 20231701033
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
    # Vectorized convolution for speed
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

def apply_mean_blur(image, k=3):
    """Applies a Mean (Box) blur with a kernel of size k x k."""
    if k % 2 == 0: k += 1  # Kernel size must be odd
    kernel = np.ones((k, k), dtype=np.float64) / (k * k)
    return convolve_2d(image, kernel)

def apply_gaussian_blur(image, k=3):
    """Applies a Gaussian blur with a kernel of size k x k."""
    if k % 2 == 0: k += 1  # Kernel size must be odd
    sigma = k / 6.0
    center = k // 2
    kernel = np.zeros((k, k), dtype=np.float64)
    
    for i in range(k):
        for j in range(k):
            x = i - center
            y = j - center
            kernel[i, j] = np.exp(-(x**2 + y**2) / (2 * sigma**2))
            
    kernel = kernel / np.sum(kernel)  # Normalize
    return convolve_2d(image, kernel)

def apply_blur(image):
    # Legacy function, defaults to 3x3 mean blur
    return apply_mean_blur(image, 3)

def apply_sharpen(image):
    kernel = np.array([
        [ 0, -1,  0],
        [-1,  5, -1],
        [ 0, -1,  0]
    ], dtype=np.float64)
    return convolve_2d(image, kernel)

def apply_edge_detection(image):
    kernel = np.array([
        [-1, -1, -1],
        [-1,  8, -1],
        [-1, -1, -1]
    ], dtype=np.float64)
    return convolve_2d(image, kernel)
