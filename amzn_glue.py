from lxml import html

def locate_url(filepath):
    # Load local HTML file
    with open(filepath, "r", encoding="utf-8") as f:
        tree = html.parse(f)
    # Absolute XPath
    xpath = "/html/body/div[3]/div/div/div[1]/a"
    # Execute XPath
    elements = tree.xpath(xpath)
    if elements:
        link = elements[0]
        # Access attributes or text
        href = link.get("href")
        text = link.text_content().strip()
        print("Text:", text)
        print("Href:", href)
    else:
        print("Element not found")


import glob
import os
from pathlib import Path

pattern = "AMZN_????-??-??_*"

for path in glob.glob(pattern):
    if os.path.isdir(path):
        folder = Path(path)
        for file in folder.iterdir():
            if file.is_file():
                locate_url(f"{path}/{file.name}")