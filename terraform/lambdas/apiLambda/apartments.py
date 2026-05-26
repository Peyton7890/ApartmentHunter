import json
from registry import action
from db import CORS_HEADERS

@action('create_apartment')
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

@action('get_apartments')
def handle_get_apartments(conn, body):
    rows = conn.run("SELECT id, bedrooms, bathrooms, rent, availability, apartment_type, in_unit_laundry, off_street_parking FROM Apartment")
    apartments = [
        {'id': r[0], 'bedrooms': r[1], 'bathrooms': r[2], 'rent': float(r[3]),
         'availability': r[4], 'apartment_type': r[5], 'in_unit_laundry': r[6], 'off_street_parking': r[7]}
        for r in rows
    ]
    return {'statusCode': 200, 'headers': CORS_HEADERS, 'body': json.dumps(apartments)}

@action('filter_apartments')
def handle_filter_apartments(conn, body):
    filters = []
    params = {}

    if 'max_rent' in body:
        filters.append("rent <= :max_rent")
        params['max_rent'] = body['max_rent']
    if 'min_rent' in body:
        filters.append("rent >= :min_rent")
        params['min_rent'] = body['min_rent']
    if 'bedrooms' in body:
        filters.append("bedrooms = :bedrooms")
        params['bedrooms'] = body['bedrooms']
    if 'bathrooms' in body:
        filters.append("bathrooms = :bathrooms")
        params['bathrooms'] = body['bathrooms']
    if 'availability' in body:
        filters.append("availability = :availability")
        params['availability'] = body['availability']
    if 'apartment_type' in body:
        filters.append("apartment_type = :apartment_type")
        params['apartment_type'] = body['apartment_type']
    if 'in_unit_laundry' in body:
        filters.append("in_unit_laundry = :in_unit_laundry")
        params['in_unit_laundry'] = body['in_unit_laundry']
    if 'off_street_parking' in body:
        filters.append("off_street_parking = :off_street_parking")
        params['off_street_parking'] = body['off_street_parking']

    where = ("WHERE " + " AND ".join(filters)) if filters else ""
    rows = conn.run(f"SELECT id, bedrooms, bathrooms, rent, availability, apartment_type, in_unit_laundry, off_street_parking FROM Apartment {where}", **params)
    apartments = [
        {'id': r[0], 'bedrooms': r[1], 'bathrooms': r[2], 'rent': float(r[3]),
         'availability': r[4], 'apartment_type': r[5], 'in_unit_laundry': r[6], 'off_street_parking': r[7]}
        for r in rows
    ]
    return {'statusCode': 200, 'headers': CORS_HEADERS, 'body': json.dumps(apartments)}

@action('get_apartment_details')
def handle_get_apartment_details(conn, body):
    if 'apartment_id' not in body:
        return {'statusCode': 400, 'headers': CORS_HEADERS, 'body': json.dumps({'error': 'apartment_id is required'})}

    apt = conn.run(
        "SELECT id, bedrooms, bathrooms, rent, availability, apartment_type, in_unit_laundry, off_street_parking FROM Apartment WHERE id = :id",
        id=body['apartment_id']
    )
    if not apt:
        return {'statusCode': 404, 'headers': CORS_HEADERS, 'body': json.dumps({'error': 'Apartment not found'})}

    contacts = conn.run(
        "SELECT id, name, email, phone, role FROM Contact WHERE apartment_id = :id",
        id=body['apartment_id']
    )
    applications = conn.run(
        "SELECT id, status, submitted_at, notes FROM Application WHERE apartment_id = :id",
        id=body['apartment_id']
    )

    result = {
        'id': apt[0][0], 'bedrooms': apt[0][1], 'bathrooms': apt[0][2], 'rent': float(apt[0][3]),
        'availability': apt[0][4], 'apartment_type': apt[0][5], 'in_unit_laundry': apt[0][6], 'off_street_parking': apt[0][7],
        'contacts': [{'id': r[0], 'name': r[1], 'email': r[2], 'phone': r[3], 'role': r[4]} for r in contacts],
        'applications': [{'id': r[0], 'status': r[1], 'submitted_at': str(r[2]), 'notes': r[3]} for r in applications]
    }
    return {'statusCode': 200, 'headers': CORS_HEADERS, 'body': json.dumps(result)}
