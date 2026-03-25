"""
Test script for Cloudflare Turnstile integration with send_registration_request_with_retry()

This script tests the full submission flow with mock/test data to verify:
1. Cloudflare token acquisition works
2. CAPTCHA solving integration works
3. Full submission to send.php completes
"""

from ajax2py import get_cloudflare_token_and_send_reg_request
from realtime_availability_monitor import RealTimeAvailabilityMonitor
from logging_config import get_logger

logger = get_logger(__name__)

def test_registration_with_mock_data():
    """
    Test registration submission with mock parameters.

    IMPORTANT: Update the timeslot_data with a REAL available slot before running!
    Check availability first using realtime_availability_monitor.py or ajax2py.py
    """

    # Base URL
    base_url = 'https://olsztyn.uw.gov.pl/wizytakartapolaka/'

    # Mock registrant data (update with real data if needed)
    registrant_data = {
        'name': 'Jan',                          # Max 15 chars
        'surname': 'Makaruk',                   # Max 20 chars
        'citizenship': 'Ukraina',               # One of: ['Białoruś', 'Rosja', 'Ukraina', 'status bezpaństwowca']
        'email': 'jan.mak45@gmail.com',        # Valid email format
        'phone': '506222934',                   # Digits only
        'application_type': 'osoba dorosła'     # One of: ['osoba dorosła', 'osoba dorosła i małoletnie dzieci', 'małoletni']
    }

    # Mock timeslot data
    # ⚠️ IMPORTANT: Replace with REAL available slot data!
    # Check availability first using:
    #   python realtime_availability_monitor.py
    # or
    from ajax2py import get_timeslots_for_single_date
    slots = get_timeslots_for_single_date('2025-12-01', base_url, 'godziny_pokoj_A1.php')

    timeslot_data = {
        'date': '2025-11-18',           # Format: YYYY-MM-DD (must be available date)
        'timeslot_value': 'A209:00',    # Format: A1HH:MM or A2HH:MM (must match available slot)
        'room': 'A2'                    # Important: 'A1' or 'A2' (determines which page to load for token)
    }

    monitor = RealTimeAvailabilityMonitor()
    slots = monitor.get_timeslots()

    # Maximum retry attempts
    max_retries = 3

    logger.info("=" * 80)
    logger.info("🧪 Testing Cloudflare Turnstile Integration")
    logger.info("=" * 80)
    logger.info(f"📍 Base URL: {base_url}")
    logger.info(f"👤 Registrant: {registrant_data['name']} {registrant_data['surname']}")
    logger.info(f"📅 Timeslot: {timeslot_data['date']} at {timeslot_data['timeslot_value']}")
    logger.info(f"🔄 Max retries: {max_retries}")
    logger.info("=" * 80)

    # Confirmation prompt
    print("\n⚠️  WARNING: This will attempt a REAL submission to the server!")
    print(f"📋 Data to submit:")
    print(f"   Name: {registrant_data['name']} {registrant_data['surname']}")
    print(f"   Email: {registrant_data['email']}")
    print(f"   Phone: {registrant_data['phone']}")
    print(f"   Date: {timeslot_data['date']} at {timeslot_data['timeslot_value']}")
    print(f"   Room: {timeslot_data['room']}")

    response = input("\n❓ Continue with submission? (yes/no): ").strip().lower()
    if response != 'yes':
        logger.info("❌ Test cancelled by user")
        return

    logger.info("\n🚀 Starting registration submission test...")

    try:
        # Call send_registration_request_with_retry
        # This will automatically:
        # 1. Get session ID
        # 2. Fetch and solve CAPTCHA
        # 3. Acquire Cloudflare Turnstile token
        # 4. Submit to send.php
        # 5. Retry on failures up to max_retries times

        result = get_cloudflare_token_and_send_reg_request(
            base_url=base_url,
            registrant_data=registrant_data,
            timeslot_data=timeslot_data,
            max_retries=max_retries,
        )

        # Display results
        logger.info("\n" + "=" * 80)
        logger.info("📊 SUBMISSION RESULT")
        logger.info("=" * 80)

        if result.get('success'):
            logger.info("✅ SUCCESS! Registration submitted successfully")
            logger.info(f"📝 Response: {result.get('message', 'No message')}")
            if result.get('confirmation_number'):
                logger.info(f"🎫 Confirmation: {result['confirmation_number']}")
        else:
            logger.error("❌ FAILED! Registration submission failed")
            logger.error(f"💥 Error: {result.get('error', 'Unknown error')}")

        logger.info(f"🔢 Attempt: {result.get('attempt', '?')}/{result.get('max_retries', '?')}")

        # Display full result for debugging
        logger.info("\n" + "-" * 80)
        logger.info("📄 Full Result Details:")
        logger.info("-" * 80)
        for key, value in result.items():
            logger.info(f"   {key}: {value}")
        logger.info("=" * 80)

        return result

    except Exception as e:
        logger.error(f"\n💥 EXCEPTION during test: {e}")
        import traceback
        logger.error(traceback.format_exc())
        return {
            'success': False,
            'error': f'Exception: {str(e)}'
        }


if __name__ == '__main__':
    print("""
╔══════════════════════════════════════════════════════════════════════════════╗
║                  Cloudflare Turnstile Submission Test                        ║
╚══════════════════════════════════════════════════════════════════════════════╝

This script tests the complete registration submission flow including:
  ✓ Session management
  ✓ Cloudflare Turnstile token acquisition
  ✓ Form submission to send.php

Prerequisites:
  1. pip install undetected-chromedriver
  2. Valid .env file with CAPTCHA API credentials (USER_ID, KEY)
  3. Chrome/Chromium browser installed
  4. REAL available timeslot (check with realtime_availability_monitor.py first!)

⚠️  This will make a REAL submission attempt to the server!
""")

    result = test_registration_with_mock_data()

    if result and result.get('success'):
        print("\n✅ Test completed successfully!")
    else:
        print("\n❌ Test failed. Check logs above for details.")
