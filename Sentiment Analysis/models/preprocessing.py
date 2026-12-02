"""Text normalization shared by training and inference."""
import re
from html import unescape

def clean_text(text):
    text = unescape(str(text))
    text = re.sub(r"<[^>]+>", " ", text)
    text = re.sub(r"https?://\S+|www\.\S+", " URL ", text)
    return re.sub(r"\s+", " ", text.lower()).strip()
