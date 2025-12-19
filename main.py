from PIL import Image, ImageChops
import numpy as np
import os


def crop_to_content(img):

    bg = Image.new(img.mode, img.size, img.getpixel((0, 0)))
    diff = ImageChops.difference(img, bg)
    diff = ImageChops.add(diff, diff, 2.0, -20)

    bbox = diff.getbbox()

    if bbox:
        return img.crop(bbox)
    return img


def get_smart_histogram(image_path):
    try:
        with Image.open(image_path) as img:

            if img.mode in ('RGBA', 'LA') or (img.mode == 'P' and 'transparency' in img.info):
                background = Image.new('RGB', img.size, (0, 0, 0))
                img = img.convert('RGBA')
                background.paste(img, mask=img.split()[3])
                img = background

            img = img.convert('L')

            img = crop_to_content(img)

            img = img.resize((100, 100))
            arr = np.array(img)
            hist = np.histogram(arr, bins=256, range=(0, 256))[0]
            hist[:10] = 0

            total_pixels = np.sum(hist)
            if total_pixels == 0: return np.zeros(256)
            norm_hist = hist / total_pixels

            cdf = np.cumsum(norm_hist)

            return cdf
    except Exception as e:
        print(f"error {image_path}: {e}")
        return None


def check_planet_against_group(target_path, reference_paths, threshold):
    target_hist = get_smart_histogram(target_path)
    if target_hist is None:
        return False

    differences = []

    for ref_path in reference_paths:
        ref_hist = get_smart_histogram(ref_path)

        if ref_hist is not None:
            diff = np.mean(np.abs(target_hist - ref_hist))
            differences.append(diff)


    min_diff = min(differences)

    best_match_index = differences.index(min_diff)
    best_match_name = reference_paths[best_match_index]

    print(f"target: {os.path.basename(target_path)}")
    print(f"best: {best_match_name} ({min_diff:.4f})")

    if min_diff < threshold:
        print(f"is mars")
        return True
    else:
        print(f"no mars")
        return False



mars_references = [ # база
    'mars4.png',
    # 'mars2.png',
    'mars3.png',
    'mars5.png',
    'mars7.png',
    'mars6.png',
    'mars10.png'
]

# фото для сравнения ниже
# unknown_planet = 'earth.png'
# unknown_planet = 'earth.png'
unknown_planet =  'mars2.png'

threshold = 0.09

check_planet_against_group(unknown_planet, mars_references, threshold)