from bs4 import BeautifulSoup
import re
import html

def clean_raw_text(raw_input: str) -> str:
    """
    Cleans raw input text (HTML or plain) into clean plain text.
    Handles most web, news, and dynamic source issues.

    Args:
        raw_input (str): The raw input text.

    Returns:
        str: Cleaned, normalized plain text.
    """

    # 1. Unescape HTML entities (&nbsp;, &gt;, etc.)
    text = html.unescape(raw_input)

    # 2. Parse HTML and remove unwanted tags
    soup = BeautifulSoup(text, "html.parser")

    # Remove non-content elements
    for tag in soup(["script", "style", "footer", "header", "nav", "aside", "iframe"]):
        tag.decompose()

    text = soup.get_text(separator=" ", strip=True)

    # 3. Remove common junk patterns (site names, credits, post links)
    text = re.sub(r"The post .*? appeared.*", "", text, flags=re.IGNORECASE)
    text = re.sub(r"©.*?All rights reserved\.", "", text, flags=re.IGNORECASE)
    text = re.sub(r"Read more.*", "", text, flags=re.IGNORECASE)

    # 4. Remove bracket content (e.g., [photo], [video])
    text = re.sub(r"\[.*?\]", "", text)

    # 5. Remove extra whitespace
    text = re.sub(r"\s+", " ", text).strip()

    # 6. Normalize Unicode (optional, if dealing with weird characters)
    try:
        text = text.encode("utf-8", errors="ignore").decode("utf-8")
    except:
        pass  # fallback if encoding fails

    return text
