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
    pad_h = k_h // 2
    pad_w = k_w // 2
    
    padded_img = pad_image(image, pad_h, pad_w)
    
   
    padded_img = padded_img.astype(np.float64)
    output = np.zeros_like(image, dtype=np.float64)
    
    
    if len(image.shape) == 2:
        h, w = image.shape
        for i in range(h):
            for j in range(w):
                
                region = padded_img[i:i + k_h, j:j + k_w]
                output[i, j] = np.sum(region * kernel)
                
    
    else:
        h, w, c = image.shape
        for ch in range(c):
            for i in range(h):
                for j in range(w):
                    region = padded_img[i:i + k_h, j:j + k_w, ch]
                    output[i, j, ch] = np.sum(region * kernel)
                    
    output = np.clip(output, 0, 255).astype(np.uint8)
    return output

def apply_blur(image):
    kernel = np.ones((3, 3), dtype=np.float64) / 9.0
    return convolve_2d(image, kernel)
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
