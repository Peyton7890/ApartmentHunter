import json
import traceback
import apartments
import contacts
import applications
from registry import ACTIONS
from db import get_db_connection, CORS_HEADERS

def lambda_handler(event, context):
    if event.get('httpMethod') == 'OPTIONS':
        return {'statusCode': 200, 'headers': CORS_HEADERS}

    conn = None
    try:
        conn = get_db_connection()
        body_data = json.loads(event.get('body', '{}'))
        action_name = body_data.get('action')

        if action_name not in ACTIONS:
            return {'statusCode': 400, 'headers': CORS_HEADERS, 'body': json.dumps({'error': 'Unknown action'})}

        return ACTIONS[action_name](conn, body_data)

    except Exception as error:
        traceback.print_exc()
        return {'statusCode': 500, 'headers': CORS_HEADERS, 'body': json.dumps({'error': str(error)})}
    finally:
        if conn:
            conn.close()
