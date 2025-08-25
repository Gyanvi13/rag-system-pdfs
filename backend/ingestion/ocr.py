import pytesseract
from pytesseract import Output
from PIL import Image


def ocr_image_to_words(img: Image.Image):
    data = pytesseract.image_to_data(img, output_type=Output.DICT)
    words = []
    for i in range(len(data["text"])):
        text = data["text"][i]
        if not text.strip():
           continue
        x, y, w, h = data["left"][i], data["top"][i], data["width"][i], data["height"][i]
        words.append({"t": text, "bbox": [x, y, x+w, y+h]})
    return words