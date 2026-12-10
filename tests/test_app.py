import os
import uuid

import pytest
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait


@pytest.fixture
def driver():
    options = Options()
    options.binary_location = "/usr/bin/chromium"
    options.add_argument("--headless")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")

    browser = webdriver.Chrome(
        service=Service("/usr/bin/chromedriver"),
        options=options
    )

    browser.implicitly_wait(10)

    yield browser

    browser.quit()


def test_page_title(driver):
    driver.get(os.environ["APP_URL"])
    assert driver.title == "Student Management System"


def test_add_student(driver):
    driver.get(os.environ["APP_URL"])

    wait = WebDriverWait(driver, 20)
    name = "Student-" + uuid.uuid4().hex[:8]

    driver.find_element(By.ID, "name").send_keys(name)
    driver.find_element(By.ID, "add").click()

    assert wait.until(
        EC.text_to_be_present_in_element(
            (By.ID, "students"), name
        )
    )

    driver.refresh()

    assert wait.until(
        EC.text_to_be_present_in_element(
            (By.ID, "students"), name
        )
    )

