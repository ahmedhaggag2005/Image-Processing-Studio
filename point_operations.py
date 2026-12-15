#عبدالرحمن وليد محمود عطية 2023170323

# adjust_brightness()

def adjust_brightness(image, value):
    result = []

    for row in image:
        new_row = []

        for pixel in row:
            new_pixel = []

            for color in pixel:
                color = int(color + value)

                if color > 255:
                    color = 255
                elif color < 0:
                    color = 0

                new_pixel.append(color)

            new_row.append(new_pixel)

        result.append(new_row)

    return result


# adjust_contrast()

def adjust_contrast(image, factor):
    if factor <= 0:
        raise ValueError("Contrast factor must be greater than zero")

    result = []

    for row in image:
        new_row = []

        for pixel in row:
            new_pixel = []

            for color in pixel:
                new_color = 128 + factor * (color - 128)

                if new_color > 255:
                    new_color = 255
                elif new_color < 0:
                    new_color = 0

                new_pixel.append(round(new_color))

            new_row.append(new_pixel)

        result.append(new_row)

    return result

# image_negative()

def image_negative(image):
    result = []

    for row in image:
        new_row = []

        for pixel in row:
            new_pixel = []

            for color in pixel:
                new_pixel.append(255 - color)

            new_row.append(new_pixel)

        result.append(new_row)

    return result

# convert_to_grayscale()

def convert_to_grayscale(image):
    result = []

    for row in image:
        new_row = []

        for pixel in row:
            red = pixel[0]
            green = pixel[1]
            blue = pixel[2]

            gray = int(0.299 * red + 0.587 * green + 0.114 * blue)

            new_row.append([gray, gray, gray])

        result.append(new_row)

    return result

# gamma_correction()

def gamma_correction(image, gamma):
    if not isinstance(gamma, (int, float)) or gamma <= 0:
        raise ValueError("Gamma must be a positive number")

    result = []

    for row in image:
        new_row = []

        for pixel in row:
            new_pixel = []

            for color in pixel:
                new_color = 255 * ((color / 255) ** (1 / gamma))
                new_color = round(new_color)

                if new_color > 255:
                    new_color = 255
                elif new_color < 0:
                    new_color = 0

                new_pixel.append(new_color)

            new_row.append(new_pixel)

        result.append(new_row)

    return result

# image_thresholding()

def image_thresholding(image, threshold):
    if threshold < 0 or threshold > 255:
        raise ValueError("Threshold must be between 0 and 255")

    result = []

    for row in image:
        new_row = []

        for pixel in row:
            gray = int(0.299 * pixel[0] + 0.587 * pixel[1] + 0.114 * pixel[2])

            if gray >= threshold:
                new_pixel = [255, 255, 255]
            else:
                new_pixel = [0, 0, 0]

            new_row.append(new_pixel)

        result.append(new_row)

    return result


        




