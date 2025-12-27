from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.common.exceptions import TimeoutException
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.firefox.firefox_profile import FirefoxProfile

import os
import re
import time
import json
import string
import argparse
from datetime import datetime

is_headless = False
amazon_dom = "https://www.amazon.com/"

options = webdriver.FirefoxOptions()
if is_headless:
    options.add_argument("-headless")
firefox_profile = FirefoxProfile()
firefox_profile.set_preference("javascript.enabled", True)
options.profile = firefox_profile
options.binary_location = "/home/vazh07/Downloads/geckodriver-v0.36.0-linux64/"

def create_today_folder(prfx="", sfx=""):
    today = datetime.today().strftime('%Y-%m-%d')
    folder_name = f"{prfx}{today}{sfx}"
    if not os.path.exists(folder_name):
        os.makedirs(folder_name)
        print(f"Folder created: {folder_name}")
    else:
        print(f"⚠️ Warning: Folder already exists: {folder_name}")
    return folder_name

def perform_search(driver, product_name):
    driver.get(amazon_dom)
    wait = WebDriverWait(driver, 15)
    search_id = "twotabsearchtextbox"
    lst_replace = lambda lst01: [] if not lst01 else lst01
    try:
        print("Info::Waiting for Search Bar::")
        wait.until(EC.presence_of_element_located((By.ID, search_id)))
        search_bar = driver.find_element(By.ID, search_id)
        print("Info::Search Bar Found::")
        search_bar.send_keys(product_name)
        print(f"Info::Searching for {product_name}...")
        search_btn = driver.find_element(By.ID, "nav-search-submit-button")
        search_btn.click()
        print("Info::Search started")
        wait.until(EC.presence_of_element_located((By.XPATH, "/html/body/div[1]/div[1]/div[1]/div[1]/div/span[1]/div[1]/div[1]/div/span[1]/div/div/h2")))
        results01 = driver.find_elements(By.CLASS_NAME, "puisg-row")
        results02 = driver.find_elements(By.CLASS_NAME, "sg-col-4-of-24 sg-col-4-of-12 s-result-item s-asin sg-col-4-of-16 sg-col s-widget-spacing-small sg-col-4-of-20")
        results = lst_replace(results01)+lst_replace(results02)
        if not results:
            print("ALERT::No results were found::")
            return
        html_contents = [elem.get_attribute("innerHTML") for elem in results]
        html_folder = create_today_folder("AMZN_",f"_{product_name}")
        if not html_folder:
            print("ALERT::No folder was created for saving::")
            return
        pattern = r'<h2 aria-label=\"([^\"]+)\" class=\"a-size-medium a-spacing-none a-color-base a-text-normal\">'
        punctuation_remover = str.maketrans('', '', string.punctuation)
        for indx01, html_content in enumerate(html_contents):
            match = re.search(pattern, html_content)
            product_item_name = indx01
            if match:
                product_item_name = match.group(1).translate(punctuation_remover)
                print("Info:: Product",product_item_name)
                with open(f"{html_folder}/{product_item_name}.html", "w", encoding="utf-8") as file:
                    file.write(html_content + "\n")
            else:
                print("No match found for product",product_item_name)
    except TimeoutException:
        print("Error::Element not found within the timeout period.")
        driver.quit()


parser = argparse.ArgumentParser(description="Script with optional parameter")
parser.add_argument(
    "--product_name",
    type=str,
    help="Name of the product to search",
    default=None
)
args = parser.parse_args()
if args.product_name is None:
    print("⚠️ WARNING: No name provided. Using default value.")
    product_name = "Elden Ring"
else:
    product_name = args.product_name
with webdriver.Firefox(options=options) as driver:
    perform_search(driver, product_name)
    