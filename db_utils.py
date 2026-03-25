"""
Database utility functions for CSV export and JSON import.
"""

import os
import csv
import logging
from typing import List, Optional
from models import load_registrants_from_json, Registrant
from database import DatabaseManager

# Configure logging
from logging_config import setup_logging, get_logger

# Set up verbose console logging for this module
setup_logging(log_level=logging.DEBUG)
logger = get_logger(__name__)


def download_tables_as_csv(output_dir: str = "exports") -> bool:
    """
    Download all database tables as CSV files.
    
    Args:
        output_dir (str): Directory to save CSV files
        
    Returns:
        bool: True if successful, False otherwise
    """
    logger.info(f"📥 Downloading tables as CSV to {output_dir}/...")
    
    try:
        # Create output directory if it doesn't exist
        os.makedirs(output_dir, exist_ok=True)
        
        with DatabaseManager() as db:
            # Export registrants table
            registrants_sql = """
            SELECT id, name, surname, citizenship, email, phone, 
                   application_type, desired_month, created_at, 
                   reservation
            FROM registrants
            ORDER BY id;
            """
            
            registrants_file = os.path.join(output_dir, "registrants.csv")
            with open(registrants_file, 'w', newline='', encoding='utf-8') as csvfile:
                with db.connection.cursor() as cursor:
                    cursor.execute(registrants_sql)
                    
                    # Get column names
                    columns = [desc[0] for desc in cursor.description]
                    writer = csv.DictWriter(csvfile, fieldnames=columns)
                    writer.writeheader()
                    
                    # Write data
                    rows = cursor.fetchall()
                    for row in rows:
                        writer.writerow(dict(row))
                    
                    logger.info(f"   ✅ Exported {len(rows)} registrants to {registrants_file}")
            
            # Export reservations table
            reservations_sql = """
            SELECT id, appointment_date, appointment_time, appointment_datetime,
                   room, registration_code, confirmed_name, confirmed_surname, 
                   confirmed_email, confirmed_phone, confirmed_citizenship, 
                   confirmed_application_type, created_at, updated_at
            FROM reservations
            ORDER BY id;
            """
            
            reservations_file = os.path.join(output_dir, "reservations.csv")
            with open(reservations_file, 'w', newline='', encoding='utf-8') as csvfile:
                with db.connection.cursor() as cursor:
                    cursor.execute(reservations_sql)
                    
                    # Get column names
                    columns = [desc[0] for desc in cursor.description]
                    writer = csv.DictWriter(csvfile, fieldnames=columns)
                    writer.writeheader()
                    
                    # Write data
                    rows = cursor.fetchall()
                    for row in rows:
                        writer.writerow(dict(row))
                    
                    logger.info(f"   ✅ Exported {len(rows)} reservations to {reservations_file}")
        
        logger.info(f"✅ All tables exported successfully to {output_dir}/")
        return True
        
    except Exception as e:
        logger.error(f"❌ Failed to export tables: {e}")
        return False


def insert_new_registrants_from_json(json_file_path: str = "registrants.json") -> List[int]:
    """
    Insert new registrants from JSON file without changing existing ones.
    Only adds registrants that don't already exist (based on email + name + surname combination).
    
    Args:
        json_file_path (str): Path to JSON file with registrant data
        
    Returns:
        List[int]: List of newly created registrant IDs
        
    Raises:
        FileNotFoundError: If JSON file not found
        ValueError: If JSON data is invalid
        Exception: If database operation fails
    """
    logger.info(f"📥 Inserting new registrants from {json_file_path}...")
    
    try:
        # Load registrants from JSON
        registrants = load_registrants_from_json(json_file_path)
        logger.info(f"📄 Loaded {len(registrants)} registrants from JSON")
        
        new_registrants = []
        existing_count = 0
        
        with DatabaseManager() as db:
            # Check which registrants already exist (by email + name + surname combination)
            for registrant in registrants:
                check_sql = "SELECT id FROM registrants WHERE email = %s AND name = %s AND surname = %s;"
                with db.connection.cursor() as cursor:
                    cursor.execute(check_sql, (registrant.email, registrant.name, registrant.surname))
                    existing = cursor.fetchone()
                    
                    if existing:
                        existing_count += 1
                        logger.info(f"   🔄 Skipping existing registrant: {registrant.email} ({registrant.name} {registrant.surname})")
                    else:
                        new_registrants.append(registrant)
            
            logger.info(f"   📊 Found {existing_count} existing registrants (skipped)")
            logger.info(f"   ➕ {len(new_registrants)} new registrants to add")
            
            # Insert only new registrants
            if new_registrants:
                created_ids = db.batch_add_registrants(new_registrants)
                logger.info(f"   ✅ Successfully inserted {len(created_ids)} new registrants")
                logger.info(f"   🆔 New registrant IDs: {created_ids}")
            else:
                created_ids = []
                logger.info(f"   ℹ️  No new registrants to add")
        
        logger.info(f"📊 Summary:")
        logger.info(f"   📄 Total in JSON: {len(registrants)}")
        logger.info(f"   🔄 Already existing: {existing_count}")
        logger.info(f"   ➕ Newly added: {len(created_ids)}")
        
        return created_ids
        
    except FileNotFoundError as e:
        logger.error(f"❌ File not found: {e}")
        raise
    except ValueError as e:
        logger.error(f"❌ Invalid data: {e}")
        raise
    except Exception as e:
        logger.error(f"❌ Unexpected error: {e}")
        raise


def main():
    """
    Main function for testing the utility functions.
    """
    print("🔧 Database Utilities")
    print("=" * 50)
    
    # Check environment setup
    if not os.getenv('DATABASE_URL'):
        print("⚠️  DATABASE_URL not found in environment")
        print("   Please add DATABASE_URL to your .env file")
        return
    
    while True:
        print("\n📋 Available Operations:")
        print("1. 📥 Download tables as CSV")
        print("2. ➕ Insert new registrants from JSON")
        print("0. ❌ Exit")
        
        choice = input("\nSelect operation (0-2): ").strip()
        
        try:
            if choice == '0':
                print("👋 Goodbye!")
                break
            elif choice == '1':
                output_dir = input("Enter output directory (default: exports): ").strip()
                if not output_dir:
                    output_dir = "exports"
                download_tables_as_csv(output_dir)
            elif choice == '2':
                json_file = input("Enter JSON file path (default: registrants.json): ").strip()
                if not json_file:
                    json_file = "registrants-new.json"
                created_ids = insert_new_registrants_from_json(json_file)
                logger.info(f"ℹ️  Created registrant IDs: {created_ids}")
            else:
                logger.error("❌ Invalid choice. Please select 0-2.")
                
        except Exception as e:
            logger.error(f"❌ Operation failed: {e}")
            continue


if __name__ == "__main__":
    main()