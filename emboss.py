import numpy as np

def apply_emboss(image):
    kernel = np.array([
        [-2, -1,  0],
        [-1,  1,  1],
        [ 0,  1,  2]
    ], dtype=np.float64)
    
    kernel = np.flipud(np.fliplr(kernel))
    k_h, k_w = kernel.shape
    pad_h, pad_w = k_h // 2, k_w // 2
    h, w = image.shape[:2]
    
    if len(image.shape) == 2:
        padded = np.zeros((h + 2 * pad_h, w + 2 * pad_w), dtype=np.float64)
        padded[pad_h:pad_h + h, pad_w:pad_w + w] = image
    else:
        c = image.shape[2]
        padded = np.zeros((h + 2 * pad_h, w + 2 * pad_w, c), dtype=np.float64)
        padded[pad_h:pad_h + h, pad_w:pad_w + w, :] = image

    output = np.zeros_like(image, dtype=np.float64)
    for ki in range(k_h):
        for kj in range(k_w):
            weight = kernel[ki, kj]
            if weight != 0:
                output += padded[ki:ki + h, kj:kj + w] * weight

    return np.clip(output + 128.0, 0, 255).astype(np.uint8)


def remove_noise(image, method="median", kernel_size=3):
    if method == "median":
        pad = kernel_size // 2
        h, w = image.shape[:2]
        if len(image.shape) == 2:
            padded = np.zeros((h + 2 * pad, w + 2 * pad), dtype=image.dtype)
            padded[pad:pad + h, pad:pad + w] = image
        else:
            c = image.shape[2]
            padded = np.zeros((h + 2 * pad, w + 2 * pad, c), dtype=image.dtype)
            padded[pad:pad + h, pad:pad + w, :] = image
            
        neighbors = [
            padded[ki:ki + h, kj:kj + w]
            for ki in range(kernel_size)
            for kj in range(kernel_size)
        ]
        return np.median(np.stack(neighbors, axis=0), axis=0).astype(np.uint8)
        
    elif method == "gaussian":
        return apply_gaussian_blur(image, kernel_size=kernel_size, sigma=1.0)
    
    else:
        raise ValueError("Method must be 'median' or 'gaussian'")

