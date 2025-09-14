# typing_bot_human.py
# F2-triggered typing bot for 10fastfingers
# Simulates human typing with occasional mistakes, backspaces, and realistic WPM/accuracy

import time
import random
import keyboard            # pip install keyboard
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

TARGET_WORDS = 68        # total words to type
MISTAKES = 2             # number of intentional mistakes
URL = "https://10fastfingers.com/typing-test/english"
TRIGGER_KEY = "f2"

# --- start browser ---
driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()))
driver.get(URL)
wait = WebDriverWait(driver, 20)
time.sleep(2)

# detect iframe (if any)
iframe_elem = None
try:
    iframe_elem = driver.find_element(By.TAG_NAME, "iframe")
    print("iframe detected.")
except Exception:
    iframe_elem = None
    print("no iframe detected.")

# --- focus input field ---
def find_and_focus_input():
    driver.switch_to.default_content()
    try:
        input_box = wait.until(EC.element_to_be_clickable((By.ID, "inputfield")))
        input_box.click()
        return True
    except Exception:
        if iframe_elem:
            try:
                driver.switch_to.frame(iframe_elem)
                input_box = wait.until(EC.element_to_be_clickable((By.ID, "inputfield")))
                input_box.click()
                driver.switch_to.default_content()
                return True
            except Exception:
                driver.switch_to.default_content()
                return False
        return False

if not find_and_focus_input():
    print("⚠️ Could not find the typing input field.")
    time.sleep(10)
    driver.quit()
    raise SystemExit("input field not found")

print(f"Ready — press {TRIGGER_KEY.upper()} to type each word (with human-like speed and mistakes).")
typed = 0

# --- get highlighted word ---
def get_highlighted_word():
    selectors = [
        "#row1 span.highlight",
        "#row1 span.active",
        ".words span.highlight",
        ".words span.active",
        ".test-wrapper span.highlight",
        ".test-wrapper span.active",
        ".word.highlight"
    ]
    driver.switch_to.default_content()
    for sel in selectors:
        els = driver.find_elements(By.CSS_SELECTOR, sel)
        if els:
            return els[0].text.strip()
    if iframe_elem:
        try:
            driver.switch_to.frame(iframe_elem)
            for sel in selectors:
                els = driver.find_elements(By.CSS_SELECTOR, sel)
                if els:
                    word = els[0].text.strip()
                    driver.switch_to.default_content()
                    return word
        except Exception:
            pass
        driver.switch_to.default_content()
    return None

# --- prepare mistakes ---
mistake_indices = random.sample(range(TARGET_WORDS), MISTAKES)

# --- main typing loop ---
while typed < TARGET_WORDS:
    keyboard.wait(TRIGGER_KEY)
    time.sleep(0.05)  # debounce

    word = get_highlighted_word()
    if not word:
        print("⚠️ Could not read the highlighted word. Try again.")
        continue

    # focus input
    driver.switch_to.default_content()
    try:
        input_box = driver.find_element(By.ID, "inputfield")
    except Exception:
        if iframe_elem:
            driver.switch_to.frame(iframe_elem)
            input_box = driver.find_element(By.ID, "inputfield")
            driver.switch_to.default_content()
        else:
            print("❌ Couldn't find input box.")
            continue

    # human-like typing with optional mistake
    try:
        driver.switch_to.default_content()
        input_box.click()

        # intentional mistake
        if typed in mistake_indices:
            mistake_word = word[:-1] + random.choice("abcdefghijklmnopqrstuvwxyz")
            for ch in mistake_word:
                input_box.send_keys(ch)
                time.sleep(random.uniform(0.02, 0.06))
            # backspace to correct
            for _ in range(len(mistake_word)):
                input_box.send_keys("\b")
                time.sleep(random.uniform(0.05, 0.12))
        
        # type correct word
        for ch in word:
            input_box.send_keys(ch)
            time.sleep(random.uniform(0.05, 0.15))  # human-like keystroke delay
        input_box.send_keys(" ")
        
        typed += 1
        print(f"[{typed}/{TARGET_WORDS}] Typed: {word}")
    except Exception as ex:
        print("Error typing:", ex)
        driver.switch_to.default_content()
        continue

print("✅ Done: reached target words. Browser stays open for review.")
# leave browser open for demonstration
