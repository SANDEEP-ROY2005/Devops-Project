"""Functional browser tests using Selenium WebDriver."""

from __future__ import annotations

import os
import threading
import time

import pytest
from selenium import webdriver
from selenium.common.exceptions import WebDriverException
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import Select, WebDriverWait
from werkzeug.serving import make_server

from app import create_app

pytestmark = pytest.mark.functional


def _create_headless_driver():
    """Initialize a headless Chrome (or Edge fallback) WebDriver."""
    chrome_options = webdriver.ChromeOptions()
    chrome_options.add_argument("--headless=new")
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")
    chrome_options.add_argument("--window-size=1280,900")
    try:
        return webdriver.Chrome(options=chrome_options)
    except WebDriverException:
        edge_options = webdriver.EdgeOptions()
        edge_options.add_argument("--headless=new")
        edge_options.add_argument("--window-size=1280,900")
        return webdriver.Edge(options=edge_options)


@pytest.fixture(scope="module")
def live_url(tmp_path_factory):
    """Return APP_URL if provided, otherwise run an isolated local test server."""
    external_url = os.environ.get("APP_URL")
    if external_url:
        yield external_url.rstrip("/")
        return

    db_dir = tmp_path_factory.mktemp("selenium_db")
    flask_app = create_app(
        {
            "TESTING": True,
            "DATABASE": str(db_dir / "functional.db"),
        }
    )
    server = make_server("127.0.0.1", 0, flask_app)
    port = server.server_port
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        yield f"http://127.0.0.1:{port}"
    finally:
        server.shutdown()
        thread.join(timeout=5)


@pytest.fixture()
def driver():
    """Provide a WebDriver instance for a single test."""
    try:
        web_driver = _create_headless_driver()
    except WebDriverException as exc:
        pytest.skip(f"Headless browser driver unavailable: {exc}")
        return
    try:
        yield web_driver
    finally:
        web_driver.quit()


def test_full_todo_user_workflow(driver, live_url):
    """Test opening app, adding, viewing, editing, completing, reopening, and deleting."""
    wait = WebDriverWait(driver, 10)
    unique_suffix = str(int(time.time() * 1000))
    initial_title = f"Selenium Task {unique_suffix}"
    edited_title = f"Edited Selenium Task {unique_suffix}"

    # 1. Open application
    driver.get(live_url)
    wait.until(EC.presence_of_element_located((By.ID, "add-task-form")))
    assert "TaskFlow" in driver.title

    # 2. Add a task
    driver.find_element(By.ID, "task-title").send_keys(initial_title)
    driver.find_element(By.ID, "task-description").send_keys("Created by Selenium")
    Select(driver.find_element(By.ID, "task-priority")).select_by_value("high")
    driver.find_element(By.ID, "add-task-btn").click()

    # 3. View task in Pending Tasks list
    pending_list = driver.find_element(By.ID, "pending-list")
    wait.until(lambda d: initial_title in pending_list.text)
    assert initial_title in pending_list.text

    # 4. Edit the task
    task_card = pending_list.find_element(
        By.XPATH, f".//li[.//span[contains(@class, 'task-title') and text()='{initial_title}']]"
    )
    task_card.find_element(By.CSS_SELECTOR, ".js-edit-btn").click()

    edit_title_input = wait.until(EC.visibility_of_element_located((By.ID, "edit-task-title")))
    edit_title_input.clear()
    edit_title_input.send_keys(edited_title)
    driver.find_element(By.ID, "save-edit-btn").click()

    wait.until(lambda d: edited_title in driver.find_element(By.ID, "pending-list").text)

    # 5. Complete the task and verify it moves to Completed Tasks
    pending_card = driver.find_element(By.ID, "pending-list").find_element(
        By.XPATH, f".//li[.//span[contains(@class, 'task-title') and text()='{edited_title}']]"
    )
    pending_card.find_element(By.CSS_SELECTOR, ".js-toggle-btn").click()

    completed_list = driver.find_element(By.ID, "completed-list")
    wait.until(lambda d: edited_title in completed_list.text)
    assert edited_title not in driver.find_element(By.ID, "pending-list").text

    # 6. Mark completed task back as pending
    completed_card = completed_list.find_element(
        By.XPATH, f".//li[.//span[contains(@class, 'task-title') and text()='{edited_title}']]"
    )
    completed_card.find_element(By.CSS_SELECTOR, ".js-toggle-btn").click()
    wait.until(lambda d: edited_title in driver.find_element(By.ID, "pending-list").text)

    # 7. Delete the task
    card_to_delete = driver.find_element(By.ID, "pending-list").find_element(
        By.XPATH, f".//li[.//span[contains(@class, 'task-title') and text()='{edited_title}']]"
    )
    card_to_delete.find_element(By.CSS_SELECTOR, ".js-delete-btn").click()

    wait.until(lambda d: edited_title not in driver.find_element(By.ID, "pending-list").text)
