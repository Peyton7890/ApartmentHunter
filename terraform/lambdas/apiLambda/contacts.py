import json
from registry import action
from db import CORS_HEADERS

@action('create_contact')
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

@action('get_contacts')
def handle_get_contacts(conn, body):
    rows = conn.run("SELECT id, apartment_id, name, email, phone, role FROM Contact")
    contacts = [
        {'id': r[0], 'apartment_id': r[1], 'name': r[2], 'email': r[3], 'phone': r[4], 'role': r[5]}
        for r in rows
    ]
    return {'statusCode': 200, 'headers': CORS_HEADERS, 'body': json.dumps(contacts)}

@action('get_contacts_by_apartment')
def handle_get_contacts_by_apartment(conn, body):
    if 'apartment_id' not in body:
        return {'statusCode': 400, 'headers': CORS_HEADERS, 'body': json.dumps({'error': 'apartment_id is required'})}

    rows = conn.run(
        "SELECT id, name, email, phone, role FROM Contact WHERE apartment_id = :apartment_id",
        apartment_id=body['apartment_id']
    )
    contacts = [
        {'id': r[0], 'name': r[1], 'email': r[2], 'phone': r[3], 'role': r[4]}
        for r in rows
    ]
    return {'statusCode': 200, 'headers': CORS_HEADERS, 'body': json.dumps(contacts)}
