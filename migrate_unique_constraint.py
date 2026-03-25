"""
Migration script to update unique constraint from email-only to email+name+surname.
This allows multiple registrants with the same email if they have different names.
"""

import os
import psycopg2
from dotenv import load_dotenv

def run_migration():
    """Run the migration to update unique constraint."""
    # Load environment variables
    load_dotenv()
    DATABASE_URL = os.getenv('DATABASE_URL')
    
    if not DATABASE_URL:
        print("❌ DATABASE_URL not found in environment variables")
        return False
    
    print("🔧 Starting unique constraint migration...")
    print("=" * 50)
    
    try:
        # Connect to database
        print("📡 Connecting to database...")
        conn = psycopg2.connect(DATABASE_URL)
        conn.autocommit = True
        
        with conn.cursor() as cursor:
            # Check current constraints
            print("\n📋 Current unique constraints on registrants table:")
            cursor.execute("""
                SELECT constraint_name, constraint_type 
                FROM information_schema.table_constraints 
                WHERE table_name = 'registrants' AND constraint_type = 'UNIQUE';
            """)
            constraints = cursor.fetchall()
            
            if constraints:
                for constraint in constraints:
                    print(f"   - {constraint[0]}: {constraint[1]}")
            else:
                print("   - No unique constraints found")
            
            # Drop old unique_email constraint
            print("\n🗑️  Dropping old unique_email constraint...")
            try:
                cursor.execute("ALTER TABLE registrants DROP CONSTRAINT IF EXISTS unique_email;")
                print("   ✅ Successfully dropped unique_email constraint")
            except Exception as e:
                print(f"   ⚠️  Error dropping constraint: {e}")
            
            # Add new unique_person constraint
            print("\n➕ Adding new unique_person constraint (email + name + surname)...")
            try:
                cursor.execute("ALTER TABLE registrants ADD CONSTRAINT unique_person UNIQUE (email, name, surname);")
                print("   ✅ Successfully added unique_person constraint")
            except Exception as e:
                print(f"   ❌ Error adding constraint: {e}")
                return False
            
            # Verify new constraints
            print("\n🔍 Verifying new constraints:")
            cursor.execute("""
                SELECT constraint_name, constraint_type 
                FROM information_schema.table_constraints 
                WHERE table_name = 'registrants' AND constraint_type = 'UNIQUE';
            """)
            constraints = cursor.fetchall()
            
            if constraints:
                for constraint in constraints:
                    print(f"   - {constraint[0]}: {constraint[1]}")
            else:
                print("   - No unique constraints found")
        
        conn.close()
        print("\n✅ Migration completed successfully!")
        print("   Now you can have multiple registrants with the same email")
        print("   as long as they have different name/surname combinations.")
        return True
        
    except Exception as e:
        print(f"\n❌ Migration failed: {e}")
        return False

if __name__ == "__main__":
    success = run_migration()
    if not success:
        exit(1)