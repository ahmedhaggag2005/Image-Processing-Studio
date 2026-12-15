
# يوسف محمد شعبان على 20241701033
# يوسف امير امام امام 20241701009 
import numpy as np

def next_power_of_two(value):
    power = 1
    while power < value:
        power = power * 2
    return power

def bit_reversed_indices(length):
    bits = int(np.log2(length))
    values = np.arange(length)
    indices = np.zeros(length, dtype=np.int64)
    for bit in range(bits):
        indices = (indices << 1) | ((values >> bit) & 1)
    return indices

def twiddle_factors(size, inverse):
    angles = 2.0 * np.pi * np.arange(size // 2) / size
    return np.exp(1j * angles if inverse else -1j * angles).astype(np.complex64)

def fft_axis0(block, inverse):
    length, width = block.shape[0], block.shape[1]
    if next_power_of_two(length) != length:
        raise ValueError("FFT length must be a power of two, pad the image with pad_to_shape and frequency_shape first")
    data = np.array(block[bit_reversed_indices(length)], dtype=np.complex64)
    size = 2
    while size <= length:
        half = size // 2
        blocks = data.reshape(-1, size, width)
        even = blocks[:, :half, :]
        odd = blocks[:, half:, :]
        product = odd * twiddle_factors(size, inverse)[:, np.newaxis]
        np.subtract(even, product, out=odd)
        np.add(even, product, out=even)
        size = size * 2
    return data

def column_block_size(length, block_elements=4194304, max_width=1024):
    return int(min(max(block_elements // max(length, 1), 1), max_width))

def transform_columns(data, inverse):
    length, width = data.shape[0], data.shape[1]
    block = column_block_size(length)
    for start in range(0, width, block):
        data[:, start:start + block] = fft_axis0(data[:, start:start + block], inverse)
    return data

def transpose_tiled(data, tile=64):
    rows, columns = data.shape[0], data.shape[1]
    transposed = np.empty((columns, rows), dtype=data.dtype)
    for row_start in range(0, rows, tile):
        row_end = min(row_start + tile, rows)
        for column_start in range(0, columns, tile):
            column_end = min(column_start + tile, columns)
            transposed[column_start:column_end, row_start:row_end] = data[row_start:row_end, column_start:column_end].T
    return transposed

def transform_2d(image, inverse):
    data = np.array(image, dtype=np.complex64)
    data = transform_columns(transpose_tiled(data), inverse)
    return transform_columns(transpose_tiled(data), inverse)

def fft_1d(values):
    values = np.array(values, dtype=np.complex64).reshape(-1, 1)
    return fft_axis0(values, False)[:, 0]

def ifft_1d(values):
    values = np.array(values, dtype=np.complex64).reshape(-1, 1)
    return fft_axis0(values, True)[:, 0] / values.shape[0]

def fft_2d(image):
    return transform_2d(image, False)

def ifft_2d(spectrum):
    spectrum = np.asarray(spectrum)
    return transform_2d(spectrum, True) / (spectrum.shape[0] * spectrum.shape[1])

def fftshift(spectrum):
    rows, columns = spectrum.shape[0], spectrum.shape[1]
    return np.roll(np.roll(spectrum, rows // 2, axis=0), columns // 2, axis=1)

def ifftshift(spectrum):
    rows, columns = spectrum.shape[0], spectrum.shape[1]
    return np.roll(np.roll(spectrum, -(rows // 2), axis=0), -(columns // 2), axis=1)

def frequency_shape(image):
    image = np.asarray(image)
    return (next_power_of_two(image.shape[0]), next_power_of_two(image.shape[1]))

def pad_to_shape(image, shape):
    image = np.asarray(image)
    pad_height = shape[0] - image.shape[0]
    pad_width = shape[1] - image.shape[1]
    top = pad_height // 2
    bottom = pad_height - top
    left = pad_width // 2
    right = pad_width - left
    if image.ndim == 2:
        return np.pad(image, ((top, bottom), (left, right)), mode='edge')
    return np.pad(image, ((top, bottom), (left, right), (0, 0)), mode='edge')

def crop_to_shape(image, shape):
    pad_height = image.shape[0] - shape[0]
    pad_width = image.shape[1] - shape[1]
    top = pad_height // 2
    left = pad_width // 2
    if image.ndim == 2:
        return image[top:top + shape[0], left:left + shape[1]]
    return image[top:top + shape[0], left:left + shape[1], :]

def squared_distance_grid(shape):
    row_distances = np.arange(shape[0], dtype=np.float32) - shape[0] // 2
    column_distances = np.arange(shape[1], dtype=np.float32) - shape[1] // 2
    return row_distances[:, np.newaxis] ** 2 + column_distances[np.newaxis, :] ** 2

def ideal_low_pass_mask(shape, cutoff):
    if cutoff < 0:
        raise ValueError("Cutoff must be zero or greater")
    return (squared_distance_grid(shape) <= cutoff ** 2).astype(np.float32)

def ideal_high_pass_mask(shape, cutoff):
    if cutoff < 0:
        raise ValueError("Cutoff must be zero or greater")
    return (squared_distance_grid(shape) > cutoff ** 2).astype(np.float32)

def butterworth_low_pass_mask(shape, cutoff, order):
    if cutoff <= 0:
        raise ValueError("Cutoff must be greater than zero")
    if order <= 0:
        raise ValueError("Order must be greater than zero")
    ratio = squared_distance_grid(shape) / cutoff ** 2
    return (1.0 / (1.0 + ratio ** order)).astype(np.float32)

def butterworth_high_pass_mask(shape, cutoff, order):
    return (1.0 - butterworth_low_pass_mask(shape, cutoff, order)).astype(np.float32)

def gaussian_low_pass_mask(shape, cutoff):
    if cutoff <= 0:
        raise ValueError("Cutoff must be greater than zero")
    return np.exp(-squared_distance_grid(shape) / (2.0 * cutoff ** 2)).astype(np.float32)

def gaussian_high_pass_mask(shape, cutoff):
    return (1.0 - gaussian_low_pass_mask(shape, cutoff)).astype(np.float32)

def low_pass_mask(shape, kind, cutoff, order=2):
    kind = str(kind).lower()
    if kind == "ideal":
        return ideal_low_pass_mask(shape, cutoff)
    if kind == "butterworth":
        return butterworth_low_pass_mask(shape, cutoff, order)
    if kind == "gaussian":
        return gaussian_low_pass_mask(shape, cutoff)
    raise ValueError("Unknown filter kind: " + str(kind))

def high_pass_mask(shape, kind, cutoff, order=2):
    kind = str(kind).lower()
    if kind == "ideal":
        return ideal_high_pass_mask(shape, cutoff)
    if kind == "butterworth":
        return butterworth_high_pass_mask(shape, cutoff, order)
    if kind == "gaussian":
        return gaussian_high_pass_mask(shape, cutoff)
    raise ValueError("Unknown filter kind: " + str(kind))

def filter_channel(channel, mask):
    spectrum = fft_2d(channel) * ifftshift(np.asarray(mask, dtype=np.float32))
    return np.real(ifft_2d(spectrum))

def apply_frequency_filter(image, mask):
    image = np.asarray(image)
    mask = np.asarray(mask, dtype=np.float32)
    if mask.ndim != 2:
        raise ValueError("Mask must be two dimensional")
    padded = pad_to_shape(image, mask.shape).astype(np.float32)
    if padded.ndim == 2:
        filtered = filter_channel(padded, mask)
    else:
        filtered = np.stack([filter_channel(padded[:, :, channel], mask) for channel in range(padded.shape[2])], axis=2)
    result = crop_to_shape(filtered, image.shape[:2])
    return np.clip(np.rint(result), 0, 255).astype(np.uint8)

def apply_low_pass(image, cutoff, kind="gaussian", order=2):
    mask = low_pass_mask(frequency_shape(image), kind, cutoff, order)
    return apply_frequency_filter(image, mask)

def apply_high_pass(image, cutoff, kind="gaussian", order=2):
    mask = high_pass_mask(frequency_shape(image), kind, cutoff, order)
    return apply_frequency_filter(image, mask)

def magnitude_spectrum(image):
    image = np.asarray(image)
    padded = pad_to_shape(image, frequency_shape(image)).astype(np.float32)
    if padded.ndim == 3:
        padded = 0.299 * padded[:, :, 0] + 0.587 * padded[:, :, 1] + 0.114 * padded[:, :, 2]
    magnitude = np.log1p(np.abs(fftshift(fft_2d(padded))))
    peak = magnitude.max()
    if peak == 0:
        return np.zeros(magnitude.shape, dtype=np.uint8)
    return np.clip(magnitude / peak * 255.0, 0, 255).astype(np.uint8)

def preview_size(image, long_edge=1024):
    image = np.asarray(image)
    scale = min(1.0, long_edge / max(image.shape[0], image.shape[1]))
    return (max(1, int(round(image.shape[0] * scale))), max(1, int(round(image.shape[1] * scale))))

def band_mean(values, edges, axis):
    sums = np.add.reduceat(values, edges[:-1], axis=axis)
    lengths = np.diff(edges).astype(values.dtype)
    lengths_shape = [1] * values.ndim
    lengths_shape[axis] = lengths.size
    return sums / np.reshape(lengths, lengths_shape)

def downscale(image, long_edge=1024):
    image = np.asarray(image)
    shape = preview_size(image, long_edge)
    if shape == (image.shape[0], image.shape[1]):
        return np.clip(np.rint(image), 0, 255).astype(np.uint8)
    values = np.asarray(image, dtype=np.float32)
    row_edges = np.linspace(0, values.shape[0], shape[0] + 1).astype(np.int64)
    column_edges = np.linspace(0, values.shape[1], shape[1] + 1).astype(np.int64)
    values = band_mean(values, column_edges, 1)
    values = band_mean(values, row_edges, 0)
    return np.clip(np.rint(values), 0, 255).astype(np.uint8)

def preview_cutoff(image, cutoff, long_edge=1024):
    image = np.asarray(image)
    small = downscale(image, long_edge)
    scale = max(small.shape[0], small.shape[1]) / max(image.shape[0], image.shape[1])
    return cutoff * max(frequency_shape(small)) / (max(frequency_shape(image)) * scale)

def apply_low_pass_preview(image, cutoff, kind="gaussian", order=2, long_edge=1024):
    return apply_low_pass(downscale(image, long_edge), preview_cutoff(image, cutoff, long_edge), kind, order)

def apply_high_pass_preview(image, cutoff, kind="gaussian", order=2, long_edge=1024):
    return apply_high_pass(downscale(image, long_edge), preview_cutoff(image, cutoff, long_edge), kind, order)

def magnitude_spectrum_preview(image, long_edge=1024):
    return magnitude_spectrum(downscale(image, long_edge))
