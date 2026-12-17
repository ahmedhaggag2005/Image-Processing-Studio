"""El mo3alagat el asasya lel histogram fe Image Processing Studio."""


def grayscale(image):
    """7awwel sora RGB le daraget noor grayscale men 0 le 255."""
    if not image:
        return []
    if not isinstance(image[0][0], (list, tuple)):
        return [row[:] for row in image]
    result = []
    for row in image:
        gray_row = []
        for pixel in row:
            r, g, b = map(int, pixel[:3])
            gray_row.append(max(0, min(255, round(.299*r + .587*g + .114*b))))
        result.append(gray_row)
    return result


def histogram(image):
    """E7seb tekrarat kol daraget noor bel loops."""
    gray = grayscale(image)
    counts = [0] * 256
    for row in gray:
        for value in row:
            counts[int(value)] += 1
    return counts


def _apply_lut(gray, lut):
    return [[lut[int(value)] for value in row] for row in gray]


def _apply_luminance_delta(image, old_gray, new_gray):
    if not image or not isinstance(image[0][0], (list, tuple)):
        return [row[:] for row in new_gray]
    result = []
    for y, row in enumerate(image):
        result_row = []
        for x, pixel in enumerate(row):
            delta = int(new_gray[y][x]) - int(old_gray[y][x])
            changed = [max(0, min(255, int(pixel[c]) + delta)) for c in range(3)]
            if len(pixel) > 3:
                changed.extend(pixel[3:])
            result_row.append(changed)
        result.append(result_row)
    return result


def equalize(image):
    """7assen tawzee3 el noor w 2allel ta2seer el peaks."""
    gray = grayscale(image)
    counts = histogram(gray)
    total = sum(counts)
    if total == 0 or sum(1 for n in counts if n) <= 1:
        return [row[:] for row in image]

    # 7edded el bins elly feha tekrarat kteer w waza3 el zyada.
    clip_limit = max(1, (2 * total + 255) // 256)
    excess = 0
    for i, count in enumerate(counts):
        if count > clip_limit:
            excess += count - clip_limit
            counts[i] = clip_limit
    share, remainder = divmod(excess, 256)
    for i in range(256):
        counts[i] += share + (1 if i < remainder else 0)

    cdf, running = [], 0
    for count in counts:
        running += count
        cdf.append(running)
    first = next((value for value in cdf if value), 0)
    lut = [max(0, min(255, round((value-first)*255/(total-first)))) for value in cdf]
    mapped = _apply_lut(gray, lut)
    return _apply_luminance_delta(image, gray, mapped)


def contrast_stretch(image, low, high):
    """Emded el noor men low le high 3ala el range kamel."""
    if not 0 <= int(low) < int(high) <= 255:
        raise ValueError("Require 0 <= low < high <= 255")
    gray = grayscale(image)
    lut = [max(0, min(255, round((v-int(low))*255/(int(high)-int(low))))) for v in range(256)]
    return _apply_luminance_delta(image, gray, _apply_lut(gray, lut))


def auto_stretch_limits(image, lower_percent=1.0, upper_percent=99.0):
    """E7seb 7odood el stretch men el percentiles bta3et el sora."""
    if not 0 <= lower_percent < upper_percent <= 100:
        raise ValueError("Require 0 <= lower_percent < upper_percent <= 100")
    counts = histogram(image)
    total = sum(counts)
    if total == 0:
        raise ValueError("Cannot stretch an empty image")
    low_target = max(1, total * lower_percent / 100.0)
    high_target = max(1, total * upper_percent / 100.0)
    running = 0
    low = high = None
    for intensity, count in enumerate(counts):
        running += count
        if low is None and running >= low_target:
            low = intensity
        if running >= high_target:
            high = intensity
            break
    low = 0 if low is None else low
    high = 255 if high is None else high
    if high <= low:
        low, high = max(0, low - 1), min(255, high + 1)
    return (low, high) if high > low else (0, 255)


def auto_contrast_stretch(image, lower_percent=1.0, upper_percent=99.0):
    """E3mel stretch ben el percentiles el ma7sooba men el sora."""
    low, high = auto_stretch_limits(image, lower_percent, upper_percent)
    return contrast_stretch(image, low, high)
