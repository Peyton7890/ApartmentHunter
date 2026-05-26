import json
from registry import action
from db import CORS_HEADERS

@action('create_application')
def handle_create_application(conn, body):
    if 'apartment_id' not in body or 'status' not in body:
        return {'statusCode': 400, 'headers': CORS_HEADERS, 'body': json.dumps({'error': 'apartment_id and status are required'})}

    result = conn.run(
        """INSERT INTO Application (apartment_id, status, notes)
           VALUES (:apartment_id, :status, :notes)
           RETURNING id""",
        apartment_id=body['apartment_id'],
        status=body['status'],
        notes=body.get('notes')
    )
    return {'statusCode': 201, 'headers': CORS_HEADERS, 'body': json.dumps({'id': result[0][0]})}

@action('get_applications')
def handle_get_applications(conn, body):
    rows = conn.run("SELECT id, apartment_id, status, submitted_at, notes FROM Application")
    applications = [
        {'id': r[0], 'apartment_id': r[1], 'status': r[2], 'submitted_at': str(r[3]), 'notes': r[4]}
        for r in rows
    ]
    return {'statusCode': 200, 'headers': CORS_HEADERS, 'body': json.dumps(applications)}

@action('get_applications_by_status')
def handle_get_applications_by_status(conn, body):
    if 'status' not in body:
        return {'statusCode': 400, 'headers': CORS_HEADERS, 'body': json.dumps({'error': 'status is required'})}

    rows = conn.run(
        "SELECT id, apartment_id, status, submitted_at, notes FROM Application WHERE status = :status",
        status=body['status']
    )
    applications = [
        {'id': r[0], 'apartment_id': r[1], 'status': r[2], 'submitted_at': str(r[3]), 'notes': r[4]}
        for r in rows
    ]
    return {'statusCode': 200, 'headers': CORS_HEADERS, 'body': json.dumps(applications)}

@action('update_application_status')
def handle_update_application_status(conn, body):
    if 'id' not in body or 'status' not in body:
        return {'statusCode': 400, 'headers': CORS_HEADERS, 'body': json.dumps({'error': 'id and status are required'})}

    result = conn.run(
        "UPDATE Application SET status = :status WHERE id = :id RETURNING id",
        status=body['status'],
        id=body['id']
    )
    if not result:
        return {'statusCode': 404, 'headers': CORS_HEADERS, 'body': json.dumps({'error': 'Application not found'})}

    return {'statusCode': 200, 'headers': CORS_HEADERS, 'body': json.dumps({'id': result[0][0]})}
