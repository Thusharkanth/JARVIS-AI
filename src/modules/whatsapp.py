"""
WhatsApp Automation Module for JARVIS.
Uses Selenium to automate WhatsApp Web.
"""
import time
from typing import List, Dict, Any, Optional
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager

from ..utils.logger import logger
from ..utils.config_loader import get_config


class WhatsAppAutomation:
    """Automates WhatsApp Web using Selenium."""

    def __init__(self):
        """Initialize WhatsApp automation."""
        self.config = get_config()
        self.driver: Optional[webdriver.Chrome] = None
        self.is_logged_in = False

        logger.info("WhatsApp Automation module initialized")

    def start(self, headless: bool = False) -> Dict[str, Any]:
        """
        Start WhatsApp Web session.

        Args:
            headless: Run in headless mode (no UI)

        Returns:
            Dict with success status
        """
        try:
            logger.info("Starting WhatsApp Web...")

            # Chrome options
            options = webdriver.ChromeOptions()
            options.add_argument("--user-data-dir=data/chrome_profile")  # Persist session
            options.add_argument("--disable-blink-features=AutomationControlled")

            if headless:
                options.add_argument("--headless")

            # Initialize driver
            service = Service(ChromeDriverManager().install())
            self.driver = webdriver.Chrome(service=service, options=options)

            # Navigate to WhatsApp Web
            self.driver.get("https://web.whatsapp.com/")

            logger.info("WhatsApp Web opened. Please scan QR code if needed...")

            # Wait for user to log in (check for search box)
            try:
                WebDriverWait(self.driver, 60).until(
                    EC.presence_of_element_located((By.XPATH, '//div[@contenteditable="true"][@data-tab="3"]'))
                )
                self.is_logged_in = True
                logger.info("Successfully logged into WhatsApp Web")
                return {"success": True, "message": "WhatsApp Web started"}

            except Exception:
                logger.warning("Login timeout - QR code not scanned")
                return {
                    "success": False,
                    "message": "Please scan QR code to log in",
                }

        except Exception as e:
            logger.error(f"Error starting WhatsApp: {e}")
            return {"success": False, "message": str(e)}

    def send_message(self, contact: str, message: str) -> Dict[str, Any]:
        """
        Send a message to a contact.

        Args:
            contact: Contact name or phone number
            message: Message text

        Returns:
            Dict with success status
        """
        if not self.is_logged_in:
            return {"success": False, "message": "Not logged into WhatsApp"}

        try:
            logger.info(f"Sending message to {contact}: {message}")

            # Search for contact
            search_box = WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.XPATH, '//div[@contenteditable="true"][@data-tab="3"]'))
            )

            search_box.click()
            search_box.clear()
            search_box.send_keys(contact)
            time.sleep(2)

            # Click on first result
            try:
                contact_element = WebDriverWait(self.driver, 10).until(
                    EC.presence_of_element_located((By.XPATH, f'//span[@title="{contact}"]'))
                )
                contact_element.click()
                time.sleep(1)
            except Exception:
                logger.warning(f"Contact '{contact}' not found")
                return {
                    "success": False,
                    "message": f"Contact '{contact}' not found",
                }

            # Type message
            message_box = WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located(
                    (By.XPATH, '//div[@contenteditable="true"][@data-tab="10"]')
                )
            )

            message_box.click()
            message_box.send_keys(message)
            message_box.send_keys(Keys.RETURN)

            logger.info(f"Message sent to {contact}")
            return {"success": True, "message": f"Message sent to {contact}"}

        except Exception as e:
            logger.error(f"Error sending message: {e}")
            return {"success": False, "message": str(e)}

    def read_unread_messages(self) -> List[Dict[str, str]]:
        """
        Read unread messages.

        Returns:
            List of unread messages with sender and text
        """
        if not self.is_logged_in:
            return []

        try:
            messages = []

            # Find unread chats (those with green badge)
            unread_chats = self.driver.find_elements(
                By.XPATH,
                '//span[@class="_31gEB"]',  # Unread message count badge
            )

            logger.info(f"Found {len(unread_chats)} unread chats")

            for i, chat in enumerate(unread_chats[:5]):  # Limit to 5 chats
                try:
                    # Get parent chat element
                    chat_elem = chat.find_element(By.XPATH, "./ancestor::div[@role='listitem']")

                    # Get sender name
                    sender = chat_elem.find_element(By.XPATH, './/span[@title]').get_attribute(
                        "title"
                    )

                    # Click chat
                    chat_elem.click()
                    time.sleep(1)

                    # Get last message
                    message_elements = self.driver.find_elements(
                        By.XPATH, '//div[contains(@class, "message-in")]//span[@class="_11JPr"]'
                    )

                    if message_elements:
                        last_message = message_elements[-1].text

                        messages.append({"sender": sender, "message": last_message})

                        logger.debug(f"Unread from {sender}: {last_message}")

                except Exception as e:
                    logger.error(f"Error reading message {i}: {e}")
                    continue

            return messages

        except Exception as e:
            logger.error(f"Error reading unread messages: {e}")
            return []

    def get_recent_messages(self, contact: str, count: int = 5) -> List[str]:
        """
        Get recent messages from a specific contact.

        Args:
            contact: Contact name
            count: Number of messages to retrieve

        Returns:
            List of recent messages
        """
        if not self.is_logged_in:
            return []

        try:
            # Search for contact
            search_box = self.driver.find_element(
                By.XPATH, '//div[@contenteditable="true"][@data-tab="3"]'
            )
            search_box.click()
            search_box.clear()
            search_box.send_keys(contact)
            time.sleep(2)

            # Click on contact
            contact_element = self.driver.find_element(
                By.XPATH, f'//span[@title="{contact}"]'
            )
            contact_element.click()
            time.sleep(1)

            # Get recent messages
            message_elements = self.driver.find_elements(
                By.XPATH, '//div[contains(@class, "message")]//span[@class="_11JPr"]'
            )

            messages = [msg.text for msg in message_elements[-count:]]

            return messages

        except Exception as e:
            logger.error(f"Error getting recent messages: {e}")
            return []

    def close(self) -> Dict[str, Any]:
        """Close WhatsApp Web session."""
        try:
            if self.driver:
                self.driver.quit()
                self.driver = None
                self.is_logged_in = False
                logger.info("WhatsApp Web session closed")
                return {"success": True, "message": "WhatsApp session closed"}

        except Exception as e:
            logger.error(f"Error closing WhatsApp: {e}")
            return {"success": False, "message": str(e)}

    def __del__(self):
        """Destructor."""
        self.close()
