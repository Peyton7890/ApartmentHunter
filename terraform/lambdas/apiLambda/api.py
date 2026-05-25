import json
import traceback
from db import get_db_connection, CORS_HEADERS

def lambda_handler(event, context):
    if event.get('httpMethod') == 'OPTIONS':
        return {'statusCode': 200, 'headers': CORS_HEADERS}

    conn = None
    try:
        conn = get_db_connection()
        body_data = json.loads(event.get('body', '{}'))
        action = body_data.get('action')

        if action == 'create_apartment':
            return handle_create_apartment(conn, body_data)
        elif action == 'create_contact':
            return handle_create_contact(conn, body_data)
        elif action == 'get_apartments':
            return handle_get_apartments(conn)
        elif action == 'get_contacts':
            return handle_get_contacts(conn)
        else:
            return {'statusCode': 400, 'headers': CORS_HEADERS, 'body': json.dumps({'error': 'Unknown action'})}

    except Exception as error:
        traceback.print_exc()
        return {'statusCode': 500, 'headers': CORS_HEADERS, 'body': json.dumps({'error': str(error)})}
    finally:
        if conn:
            conn.close()

def handle_create_apartment(conn, body):
    required = ['bedrooms', 'bathrooms', 'rent', 'availability', 'apartment_type', 'in_unit_laundry', 'off_street_parking']
    missing = [f for f in required if f not in body]
    if missing:
        return {'statusCode': 400, 'headers': CORS_HEADERS, 'body': json.dumps({'error': f'Missing fields: {missing}'})}

    result = conn.run(
        """INSERT INTO Apartment (bedrooms, bathrooms, rent, availability, apartment_type, in_unit_laundry, off_street_parking)
           VALUES (:bedrooms, :bathrooms, :rent, :availability, :apartment_type, :in_unit_laundry, :off_street_parking)
           RETURNING id""",
        bedrooms=body['bedrooms'],
        bathrooms=body['bathrooms'],
        rent=body['rent'],
        availability=body['availability'],
        apartment_type=body['apartment_type'],
        in_unit_laundry=body['in_unit_laundry'],
        off_street_parking=body['off_street_parking']
    )
    return {'statusCode': 201, 'headers': CORS_HEADERS, 'body': json.dumps({'id': result[0][0]})}

def handle_get_apartments(conn):
    rows = conn.run("SELECT id, bedrooms, bathrooms, rent, availability, apartment_type, in_unit_laundry, off_street_parking FROM Apartment")
    apartments = [
        {'id': r[0], 'bedrooms': r[1], 'bathrooms': r[2], 'rent': float(r[3]),
         'availability': r[4], 'apartment_type': r[5], 'in_unit_laundry': r[6], 'off_street_parking': r[7]}
        for r in rows
    ]
    return {'statusCode': 200, 'headers': CORS_HEADERS, 'body': json.dumps(apartments)}

def handle_get_contacts(conn):
    rows = conn.run("SELECT id, apartment_id, name, email, phone, role FROM Contact")
    contacts = [
        {'id': r[0], 'apartment_id': r[1], 'name': r[2], 'email': r[3], 'phone': r[4], 'role': r[5]}
        for r in rows
    ]
    return {'statusCode': 200, 'headers': CORS_HEADERS, 'body': json.dumps(contacts)}

def handle_create_contact(conn, body):
    if 'apartment_id' not in body or 'name' not in body:
        return {'statusCode': 400, 'headers': CORS_HEADERS, 'body': json.dumps({'error': 'apartment_id and name are required'})}

    result = conn.run(
        """INSERT INTO Contact (apartment_id, name, email, phone, role)
           VALUES (:apartment_id, :name, :email, :phone, :role)
           RETURNING id""",
        apartment_id=body['apartment_id'],
        name=body['name'],
        email=body.get('email'),
        phone=body.get('phone'),
        role=body.get('role')
    )
    return {'statusCode': 201, 'headers': CORS_HEADERS, 'body': json.dumps({'id': result[0][0]})}
