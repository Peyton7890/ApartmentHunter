import json
import os
import pg8000.native

def lambda_handler(event, context):
    """Database migration Lambda handler
    
    Creates initial database schema and populates demo data
    Runs once on deployment and when populate_database.py file changes
    
    Args:
        event: Lambda event (contains action: 'migrate')
        context: Lambda context object
        
    Returns:
        dict: Status response with success/error message
    """
    print(f"Migration event: {json.dumps(event)}")
    
    try:
        # Connect to PostgreSQL database with SSL encryption
        conn = pg8000.native.Connection(
            host=os.environ['DB_HOST'],
            database=os.environ['DB_NAME'],
            user=os.environ['DB_USER'],
            password=os.environ['DB_PASSWORD'],
            port=int(os.environ.get('DB_PORT', '5432')),
            ssl_context=True
        )
        
        # Create all database tables
        create_apartment_tables(conn)
        create_contact_tables(conn)
        create_application_tables(conn)
        
        # Insert demo data for testing
        insert_demo_data(conn)
        
        conn.close()
        
        return {
            'statusCode': 200,
            'body': json.dumps({'message': 'Schema migration completed successfully'})
        }
        
    except Exception as error:
        print(f"Migration error: {str(error)}")
        return {
            'statusCode': 500,
            'body': json.dumps({'error': str(error)})
        }

def create_apartment_tables(conn):
    """Create Apartment table"""
    conn.run("""
        CREATE TABLE IF NOT EXISTS Apartment (
            id SERIAL PRIMARY KEY,
            bedrooms INTEGER NOT NULL,
            bathrooms INTEGER NOT NULL,
            rent NUMERIC(10,2) NOT NULL,
            availability BOOLEAN NOT NULL,
            apartment_type VARCHAR(20) NOT NULL CHECK (apartment_type IN ('complex', 'building')),
            in_unit_laundry BOOLEAN NOT NULL,
            off_street_parking BOOLEAN NOT NULL
        )
    """)

def create_contact_tables(conn):
    """Create Contact table"""
    conn.run("""
        CREATE TABLE IF NOT EXISTS Contact (
            id SERIAL PRIMARY KEY,
            apartment_id INTEGER NOT NULL REFERENCES Apartment(id) ON DELETE CASCADE,
            name VARCHAR(100) NOT NULL,
            email VARCHAR(100),
            phone VARCHAR(20),
            role VARCHAR(50)
        )
    """)

def create_application_tables(conn):
    """Create Application table"""
    conn.run("""
        CREATE TABLE IF NOT EXISTS Application (
            id SERIAL PRIMARY KEY,
            apartment_id INTEGER NOT NULL REFERENCES Apartment(id) ON DELETE CASCADE,
            status VARCHAR(50) NOT NULL,
            submitted_at TIMESTAMP NOT NULL DEFAULT NOW(),
            notes TEXT
        )
    """)

def insert_demo_data(conn):
    """Insert demo/test data for Apartment and Contact tables"""
    # Insert multiple sample apartments if they do not exist
    apartments = [
        (2, 1, 1200.00, True, 'complex', True, True),
        (3, 2, 1800.00, True, 'building', False, True),
        (1, 1, 950.00, False, 'complex', False, False)
    ]
    for idx, (bedrooms, bathrooms, rent, availability, apartment_type, in_unit_laundry, off_street_parking) in enumerate(apartments, start=1):
        conn.run(f"""
            INSERT INTO Apartment (bedrooms, bathrooms, rent, availability, apartment_type, in_unit_laundry, off_street_parking)
            SELECT {bedrooms}, {bathrooms}, {rent}, {str(availability).upper()}, '{apartment_type}', {str(in_unit_laundry).upper()}, {str(off_street_parking).upper()}
            WHERE NOT EXISTS (SELECT 1 FROM Apartment WHERE id = {idx})
        """)

    # Insert multiple sample contacts for each apartment if they do not exist
    contacts = [
        (1, 'Jane Doe', 'jane@example.com', '555-1234', 'manager'),
        (1, 'John Smith', 'john.smith@example.com', '555-5678', 'owner'),
        (2, 'Alice Brown', 'alice.brown@example.com', '555-8765', 'manager'),
        (3, 'Bob White', 'bob.white@example.com', '555-4321', 'agent')
    ]
    for apartment_id, name, email, phone, role in contacts:
        conn.run(f"""
            INSERT INTO Contact (apartment_id, name, email, phone, role)
            SELECT {apartment_id}, '{name}', '{email}', '{phone}', '{role}'
            WHERE NOT EXISTS (SELECT 1 FROM Contact WHERE apartment_id = {apartment_id} AND name = '{name}')
        """)

    applications = [
        (1, 'pending', 'Looks promising'),
        (2, 'submitted', None),
        (3, 'rejected', 'Too expensive')
    ]
    for apartment_id, status, notes in applications:
        conn.run(
            """INSERT INTO Application (apartment_id, status, notes)
               SELECT :apartment_id, :status, :notes
               WHERE NOT EXISTS (SELECT 1 FROM Application WHERE apartment_id = :apartment_id)""",
            apartment_id=apartment_id, status=status, notes=notes
        )
