"""
Selenium Instagram photo poster for @hnfathima.

WARNING: Automating Instagram can violate Meta's Terms of Use and risk
account restrictions. Prefer dry-run / review mode. For production, use the
official Instagram Graph API with a Business/Creator account.
"""

from __future__ import annotations

import logging
import time
from pathlib import Path

from selenium import webdriver
from selenium.common.exceptions import TimeoutException
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait
from webdriver_manager.chrome import ChromeDriverManager

logger = logging.getLogger(__name__)


class InstagramPoster:
    def __init__(
        self,
        username: str,
        password: str,
        headless: bool = False,
        dry_run: bool = True,
        pause_before_share: bool = True,
    ) -> None:
        self.username = username
        self.password = password
        self.headless = headless
        self.dry_run = dry_run
        self.pause_before_share = pause_before_share
        self.driver: webdriver.Chrome | None = None

    def _build_driver(self) -> webdriver.Chrome:
        options = Options()
        if self.headless:
            options.add_argument("--headless=new")
        options.add_argument("--start-maximized")
        options.add_argument("--disable-notifications")
        options.add_argument("--disable-blink-features=AutomationControlled")
        options.add_experimental_option("excludeSwitches", ["enable-automation"])
        options.add_experimental_option("useAutomationExtension", False)
        service = Service(ChromeDriverManager().install())
        driver = webdriver.Chrome(service=service, options=options)
        driver.execute_script(
            "Object.defineProperty(navigator, 'webdriver', {get: () => undefined})"
        )
        return driver

    def _wait(self, timeout: int = 20) -> WebDriverWait:
        assert self.driver is not None
        return WebDriverWait(self.driver, timeout)

    def _dismiss_dialogs(self) -> None:
        assert self.driver is not None
        for label in ("Not Now", "Not now", "Allow all cookies", "Decline optional cookies"):
            try:
                btn = self._wait(3).until(
                    EC.element_to_be_clickable((By.XPATH, f"//button[contains(., '{label}')]"))
                )
                btn.click()
                time.sleep(1)
            except TimeoutException:
                continue

    def login(self) -> None:
        assert self.driver is not None
        self.driver.get("https://www.instagram.com/accounts/login/")
        time.sleep(2)
        self._dismiss_dialogs()

        user_input = self._wait().until(EC.presence_of_element_located((By.NAME, "username")))
        pass_input = self.driver.find_element(By.NAME, "password")
        user_input.clear()
        user_input.send_keys(self.username)
        pass_input.clear()
        pass_input.send_keys(self.password)
        pass_input.send_keys(Keys.ENTER)
        time.sleep(5)
        self._dismiss_dialogs()
        logger.info("Login submitted for @%s", self.username)

    def _open_create(self) -> None:
        assert self.driver is not None
        # New post icon in left nav (desktop)
        selectors = [
            (By.CSS_SELECTOR, "svg[aria-label='New post']"),
            (By.CSS_SELECTOR, "svg[aria-label='New Post']"),
            (By.XPATH, "//span[text()='Create']/ancestor::a | //span[text()='Create']/ancestor::div[@role='link']"),
        ]
        last_error: Exception | None = None
        for by, value in selectors:
            try:
                el = self._wait(8).until(EC.element_to_be_clickable((by, value)))
                el.click()
                time.sleep(2)
                return
            except Exception as exc:  # noqa: BLE001
                last_error = exc
        raise RuntimeError(f"Could not open Create dialog: {last_error}")

    def _upload_image(self, image_path: Path) -> None:
        assert self.driver is not None
        file_input = self._wait().until(
            EC.presence_of_element_located((By.CSS_SELECTOR, "input[type='file']"))
        )
        file_input.send_keys(str(image_path.resolve()))
        time.sleep(3)

        # Skip crop / filters if "Next" appears
        for _ in range(2):
            try:
                next_btn = self._wait(5).until(
                    EC.element_to_be_clickable(
                        (By.XPATH, "//div[@role='button' and normalize-space()='Next']")
                    )
                )
                next_btn.click()
                time.sleep(2)
            except TimeoutException:
                break

    def _enter_caption(self, caption: str) -> None:
        assert self.driver is not None
        caption_box = self._wait().until(
            EC.presence_of_element_located(
                (
                    By.XPATH,
                    "//div[@aria-label='Write a caption...'] | //div[@aria-label='Write a caption…'] | //textarea",
                )
            )
        )
        caption_box.click()
        caption_box.send_keys(caption)
        time.sleep(1)

    def _share(self) -> None:
        assert self.driver is not None
        if self.dry_run:
            logger.info("DRY RUN: caption filled and image uploaded — not sharing.")
            return

        if self.pause_before_share:
            logger.info("Review the post in the browser window.")
            input("Press Enter to click Share (or Ctrl+C to cancel)... ")

        share_btn = self._wait().until(
            EC.element_to_be_clickable(
                (By.XPATH, "//div[@role='button' and (normalize-space()='Share' or normalize-space()='Post')]")
            )
        )
        share_btn.click()
        time.sleep(8)
        logger.info("Share clicked.")

    def post_photo(self, image_path: Path, caption: str) -> None:
        if not image_path.exists():
            raise FileNotFoundError(image_path)

        self.driver = self._build_driver()
        try:
            self.login()
            self._open_create()
            self._upload_image(image_path)
            self._enter_caption(caption)
            self._share()
            if self.dry_run:
                logger.info("Dry run complete. Closing in 8 seconds so you can review.")
                time.sleep(8)
        finally:
            if self.driver is not None:
                self.driver.quit()
                self.driver = None
