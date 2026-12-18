import numpy as np

# --- 1. Matrix Builders (Homogeneous Coordinates) ---

def build_translation_matrix(tx, ty):
    """Creates a 3x3 translation matrix."""
    return np.array([
        [1, 0, tx],
        [0, 1, ty],
        [0, 0, 1]
    ], dtype=np.float64)

def build_scale_matrix(sx, sy):
    """Creates a 3x3 scaling matrix."""
    return np.array([
        [sx, 0,  0],
        [0,  sy, 0],
        [0,  0,  1]
    ], dtype=np.float64)

def build_rotation_matrix(angle_deg, cx, cy):
    """Creates a 3x3 rotation matrix around a specific center (cx, cy)."""
    theta = np.radians(angle_deg)
    cos_t, sin_t = np.cos(theta), np.sin(theta)
    
    # Rotation around origin (0,0)
    R = np.array([
        [cos_t, -sin_t, 0],
        [sin_t,  cos_t, 0],
        [0,      0,     1]
    ], dtype=np.float64)
    
    # To rotate around (cx, cy): Translate to origin -> Rotate -> Translate back
    T_to_origin = build_translation_matrix(-cx, -cy)
    T_back = build_translation_matrix(cx, cy)
    
    return T_back @ R @ T_to_origin

# --- 2. Bounding Box Calculation ---

def calculate_bounding_box(matrix, height, width):
    """
    Calculates the new image size required to fit the transformed image 
    and returns an adjusted matrix that keeps coordinates positive.
    """
    # Define the 4 corners of the original image in homogeneous coordinates
    corners = np.array([
        [0, 0, 1],
        [width, 0, 1],
        [0, height, 1],
        [width, height, 1]
    ], dtype=np.float64).T  # Shape: (3, 4)
    
    # Transform corners
    transformed_corners = matrix @ corners
    
    # Find min and max coordinates
    min_x = np.floor(transformed_corners[0].min())
    min_y = np.floor(transformed_corners[1].min())
    max_x = np.ceil(transformed_corners[0].max())
    max_y = np.ceil(transformed_corners[1].max())
    
    new_width = int(max_x - min_x)
    new_height = int(max_y - min_y)
    
    # Create an offset matrix to shift the image back into positive coordinates
    offset_matrix = build_translation_matrix(-min_x, -min_y)
    final_matrix = offset_matrix @ matrix
    
    return new_height, new_width, final_matrix

# --- 3. Interpolation Methods (Vectorized) ---

def _cubic_weight(t):
    """Helper for Bicubic interpolation (Keys' cubic convolution, a=-0.5)."""
    a = -0.5
    abs_t = np.abs(t)
    res = np.zeros_like(t)
    
    # Region 1: |t| <= 1
    mask1 = abs_t <= 1
    res[mask1] = (a + 2) * abs_t[mask1]**3 - (a + 3) * abs_t[mask1]**2 + 1
    
    # Region 2: 1 < |t| <= 2
    mask2 = (abs_t > 1) & (abs_t <= 2)
    res[mask2] = a * abs_t[mask2]**3 - 5*a * abs_t[mask2]**2 + 8*a * abs_t[mask2] - 4*a
    
    return res

def interpolate_pixels(image, src_x, src_y, method):
    """
    Vectorized interpolation.
    image: Source image (H, W, C) or (H, W)
    src_x, src_y: Arrays of fractional coordinates in the source image.
    method: 'nearest', 'bilinear', or 'bicubic'
    """
    h, w = image.shape[:2]
    is_color = image.ndim == 3
    
    # Ensure coordinates are within valid bounds for interpolation
    # We clip slightly inside to avoid index out of bounds for bicubic/bilinear
    src_x = np.clip(src_x, 0, w - 1)
    src_y = np.clip(src_y, 0, h - 1)
    
    if method == 'nearest':
        x_int = np.round(src_x).astype(int)
        y_int = np.round(src_y).astype(int)
        return image[y_int, x_int]
        
    elif method == 'bilinear':
        x0 = np.floor(src_x).astype(int)
        y0 = np.floor(src_y).astype(int)
        x1 = np.minimum(x0 + 1, w - 1)
        y1 = np.minimum(y0 + 1, h - 1)
        
        dx = src_x - x0
        dy = src_y - y0
        
        # Weights
        w00 = (1 - dx) * (1 - dy)
        w10 = dx * (1 - dy)
        w01 = (1 - dx) * dy
        w11 = dx * dy
        
        # Reshape weights for broadcasting if color image
        if is_color:
            w00 = w00[:, np.newaxis]; w10 = w10[:, np.newaxis]
            w01 = w01[:, np.newaxis]; w11 = w11[:, np.newaxis]
            
        p00 = image[y0, x0].astype(np.float64)
        p10 = image[y1, x0].astype(np.float64) # Note: y1 is bottom, x0 is left
        p01 = image[y0, x1].astype(np.float64)
        p11 = image[y1, x1].astype(np.float64)
        
        # Bilinear formula
        result = p00 * w00 + p10 * w01 + p01 * w10 + p11 * w11
        return np.clip(result, 0, 255).astype(np.uint8)
        
    elif method == 'bicubic':
        # Integer base coordinate
        x_int = np.floor(src_x).astype(int)
        y_int = np.floor(src_y).astype(int)
        
        # We need a 4x4 grid around the point: (x-1, x, x+1, x+2)
        dx = src_x - x_int
        dy = src_y - y_int
        
        # X weights for indices [x-1, x, x+1, x+2]
        wx = np.stack([
            _cubic_weight(dx + 1),
            _cubic_weight(dx),
            _cubic_weight(dx - 1),
            _cubic_weight(dx - 2)
        ], axis=1)  # Shape: (N, 4)
        
        # Y weights for indices [y-1, y, y+1, y+2]
        wy = np.stack([
            _cubic_weight(dy + 1),
            _cubic_weight(dy),
            _cubic_weight(dy - 1),
            _cubic_weight(dy - 2)
        ], axis=1)  # Shape: (N, 4)
        
        # Get the 4x4 grid of pixels for every point
        x_indices = np.clip(x_int[:, np.newaxis] + np.arange(-1, 3), 0, w - 1)
        y_indices = np.clip(y_int[:, np.newaxis] + np.arange(-1, 3), 0, h - 1)
        
        # Gather pixels: shape (N, 4, 4, C) or (N, 4, 4)
        pixels = image[y_indices[:, :, np.newaxis], x_indices[:, np.newaxis, :]]
        
        # FIX: Make weights 4D to broadcast with (N, 4, 4, C)
        if is_color:
            wx = wx[:, np.newaxis, :, np.newaxis]  # (N, 1, 4, 1)
            wy = wy[:, :, np.newaxis, np.newaxis]  # (N, 4, 1, 1)
        else:
            wx = wx[:, np.newaxis, :]  # (N, 1, 4)
            wy = wy[:, :, np.newaxis]  # (N, 4, 1)
        
        # Weighted sum
        result = np.sum(wy * pixels * wx, axis=(1, 2))
        return np.clip(result, 0, 255).astype(np.uint8)

# --- 4. Main Transformation Function ---

def apply_geometric_transform(image, angle=0, scale=1.0, tx=0, ty=0, method='bilinear'):
    image = np.asarray(image)
    h, w = image.shape[:2]
    cx, cy = w / 2.0, h / 2.0

    # 1. Shape matrix (rotation around centre + scaling) — NO user translation here
    M_scale = build_scale_matrix(scale, scale)
    M_rot   = build_rotation_matrix(angle, cx, cy)
    M_shape = M_rot @ M_scale

    # 2. Fit the canvas to the rotated/scaled shape
    new_h, new_w, M_norm = calculate_bounding_box(M_shape, h, w)

    # 3. Apply user translation as a FINAL shift inside the fixed canvas
    M_final = build_translation_matrix(tx, ty) @ M_norm
    inv_matrix = np.linalg.inv(M_final)

    # 4. Inverse mapping over the whole canvas
    y_dest, x_dest = np.meshgrid(np.arange(new_h), np.arange(new_w), indexing='ij')
    dest_coords = np.vstack([x_dest.ravel(), y_dest.ravel(), np.ones(x_dest.size)])
    src_coords = inv_matrix @ dest_coords
    src_x, src_y = src_coords[0], src_coords[1]

    valid_mask = (src_x >= 0) & (src_x < w - 1e-5) & (src_y >= 0) & (src_y < h - 1e-5)

    # 5. Destination canvas (transparent = RGBA with alpha 0 outside the picture)
    dest_image = np.zeros((new_h, new_w, 4), dtype=np.uint8)

    if valid_mask.any():
        colors = interpolate_pixels(image, src_x[valid_mask], src_y[valid_mask], method)
        if colors.ndim == 1:
            colors = colors.reshape(1, -1)
        rgba = np.hstack([colors, np.full((colors.shape[0], 1), 255, dtype=np.uint8)])
        dest_image.reshape(-1, 4)[valid_mask] = rgba

    return dest_image