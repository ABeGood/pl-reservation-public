"""
Script to pre-fill Polish Card appointment forms for all pending registrants from database.
Opens the form page for each registrant without reservation and fills in their data.
Uses SeleniumBase for Cloudflare bypass.
"""

import logging
import time
from typing import List
from seleniumbase import SB
from database import DatabaseManager
from models import Registrant

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


class PendingRegistrantFormFiller:
    """Handles form filling for all pending registrants from database using SeleniumBase."""

    def __init__(self, form_url: str):
        """
        Initialize the pending registrant form filler.

        Args:
            form_url (str): URL of the Polish Card appointment form
        """
        self.form_url = form_url
        self.db = DatabaseManager()

    def convert_registrant_to_person_data(self, registrant: Registrant) -> dict:
        """
        Convert Registrant model to person_data dict format expected by form filler.

        Args:
            registrant (Registrant): Registrant from database

        Returns:
            dict: Person data dict with keys matching form fields
        """
        return {
            'name': registrant.name,
            'surname': registrant.surname,
            'citizenship': registrant.citizenship.value,  # Enum value
            'email': registrant.email,
            'phone': registrant.phone,
            'application_type': registrant.application_type.value  # Enum value
        }

    def fill_form_fields(self, sb, person_data: dict):
        """
        Fill form fields using SeleniumBase.

        Args:
            sb: SeleniumBase driver instance
            person_data (dict): Person data dictionary
        """
        try:
            # Fill name
            sb.wait_for_element("#imie", timeout=10)
            sb.clear("#imie")
            sb.type("#imie", person_data['name'])
            logger.info(f"✓ Name: {person_data['name']}")

            # Fill surname
            sb.wait_for_element("#nazwisko", timeout=10)
            sb.clear("#nazwisko")
            sb.type("#nazwisko", person_data['surname'])
            logger.info(f"✓ Surname: {person_data['surname']}")

            # Fill citizenship
            if 'citizenship' in person_data:
                sb.wait_for_element("#obywatel", timeout=10)
                sb.select_option_by_text("#obywatel", person_data['citizenship'])
                logger.info(f"✓ Citizenship: {person_data['citizenship']}")

            # Fill email
            if 'email' in person_data:
                sb.wait_for_element("#email", timeout=10)
                sb.clear("#email")
                sb.type("#email", person_data['email'])
                logger.info(f"✓ Email: {person_data['email']}")

            # Fill phone
            if 'phone' in person_data:
                sb.wait_for_element("#telefon", timeout=10)
                sb.clear("#telefon")
                sb.type("#telefon", person_data['phone'])
                logger.info(f"✓ Phone: {person_data['phone']}")

            # Fill application type
            if 'application_type' in person_data:
                sb.wait_for_element("#rodzaj", timeout=10)
                sb.select_option_by_text("#rodzaj", person_data['application_type'])
                logger.info(f"✓ Application type: {person_data['application_type']}")

            return True

        except Exception as e:
            logger.error(f"❌ Error filling form fields: {e}")
            import traceback
            traceback.print_exc()
            return False

    def process_pending_registrants(self, desired_month: int = None):
        """
        Fetch pending registrants and fill forms for each one.

        Args:
            desired_month (int, optional): Filter by desired month (1-12)
        """
        try:
            # Fetch pending registrants from database
            logger.info("Fetching pending registrants from database...")
            pending = self.db.get_pending_registrants(desired_month=desired_month)

            if not pending:
                logger.info("No pending registrants found")
                return

            logger.info(f"Found {len(pending)} pending registrants")

            # Convert to person data format
            people_data = [self.convert_registrant_to_person_data(r) for r in pending]

            # Log registrants to be processed
            logger.info("\n" + "="*60)
            logger.info("PENDING REGISTRANTS TO PROCESS")
            logger.info("="*60)
            for i, (registrant, person_data) in enumerate(zip(pending, people_data), 1):
                logger.info(f"{i}. ID={registrant.id}: {person_data['name']} {person_data['surname']} - {person_data['email']}")
            logger.info("="*60 + "\n")

            # Use SeleniumBase with UC mode (undetected-chromedriver mode)
            with SB(uc=True, headless=False) as sb:
                # Process each registrant in a separate window/tab
                for i, (registrant, person_data) in enumerate(zip(pending, people_data)):
                    logger.info(f"\n{'='*60}")
                    logger.info(f"Processing registrant {i+1}/{len(pending)}")
                    logger.info(f"ID: {registrant.id}")
                    logger.info(f"Name: {person_data['name']} {person_data['surname']}")
                    logger.info(f"Email: {person_data['email']}")
                    logger.info(f"Desired month: {registrant.desired_month}")
                    logger.info(f"{'='*60}\n")

                    # Open form in new window
                    if i == 0:
                        # First registrant - open directly
                        logger.info("Opening first form page...")
                        sb.driver.get(self.form_url)
                        target_window = sb.driver.current_window_handle
                    else:
                        # Subsequent registrants - open in new window (not tab)
                        logger.info(f"Opening new window for registrant {i+1}...")
                        sb.driver.execute_script(f"window.open('{self.form_url}', '_blank', 'width=1200,height=900');")
                        # Get the newly opened window handle
                        handles = sb.driver.window_handles
                        target_window = handles[-1]
                        # Switch to it
                        sb.switch_to_window(target_window)

                    # Log current window
                    logger.info(f"Working on window: {target_window[-8:]}")

                    # Wait for form elements only (no Cloudflare wait)
                    sb.wait_for_element("#for_rezerwacji", timeout=15)
                    sb.wait_for_element("#imie", timeout=15)

                    # Fill form fields immediately
                    success = self.fill_form_fields(sb, person_data)

                    if success:
                        logger.info(f"✅ Form pre-filled for registrant ID {registrant.id} on window {target_window[-8:]}")
                    else:
                        logger.warning(f"⚠️  Form filling failed for registrant ID {registrant.id}")

                logger.info("\n" + "="*60)
                logger.info(f"✅ COMPLETED: Pre-filled {len(pending)} pending registrants")
                logger.info(f"All forms are ready - click submit on each tab when ready")
                logger.info("="*60)

                # Keep browser open for manual submission
                input("\nPress Enter to close all tabs...")

        except KeyboardInterrupt:
            logger.info("\n⚠️  Process interrupted by user")
        except Exception as e:
            logger.error(f"❌ Error processing pending registrants: {e}")
            raise
        finally:
            self.db.disconnect()


def main():
    """Main execution function."""

    # Configuration
    FORM_URL = "https://olsztyn.uw.gov.pl/wizytakartapolaka/pokoj_A1.php"

    # Optional: Filter by desired month (1-12) or None for all pending
    DESIRED_MONTH = None  # Example: 8 for August, or None for all months

    # Initialize and run
    filler = PendingRegistrantFormFiller(FORM_URL)

    try:
        filler.process_pending_registrants(desired_month=DESIRED_MONTH)
    except Exception as e:
        logger.error(f"Script execution failed: {e}")


if __name__ == "__main__":
    main()