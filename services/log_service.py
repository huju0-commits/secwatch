from datetime import datetime
from random import choice, randint
from db import get_db_connection
from services.detection_service import EVENT_LEVELS, classify


def add_log(ip_address, username, event_type, description):
    conn = get_db_connection()
    try:
        conn.execute('INSERT INTO security_logs (timestamp, ip_address, username, event_type, risk_level, description) VALUES (?, ?, ?, ?, ?, ?)',
                     (datetime.now().isoformat(sep=' ', timespec='seconds'), ip_address, username, event_type, classify(event_type), description))
        conn.commit()
    finally:
        conn.close()


def generate_logs(count):
    for _ in range(count):
        event = choice(list(EVENT_LEVELS))
        add_log(f'192.0.2.{randint(1,254)}', choice(['admin','operator','guest']), event, '시뮬레이션 이벤트')


def get_logs(level='ALL', keyword=''):
    conn = get_db_connection()
    try:
        sql = 'SELECT * FROM security_logs WHERE 1=1'
        params = []
        if level != 'ALL':
            sql += ' AND risk_level = ?'
            params.append(level)
        if keyword:
            sql += ' AND (username LIKE ? OR ip_address LIKE ? OR event_type LIKE ? OR description LIKE ?)'
            params.extend([f'%{keyword}%'] * 4)
        return [dict(row) for row in conn.execute(sql + ' ORDER BY id DESC', params).fetchall()]
    finally:
        conn.close()


def build_summary(logs):
    return {'total': len(logs), **{level: sum(1 for log in logs if log['risk_level'] == level) for level in ['NORMAL','WARNING','DANGER']}}


def build_trend(logs):
    counts = {}
    for log in reversed(logs):
        minute = log['timestamp'][:16]
        counts[minute] = counts.get(minute, 0) + 1
    return [{'time': t, 'count': n} for t,n in sorted(counts.items())[-12:]]


def update_log(log_id, ip_address, username,
               event_type, description):
    conn = get_db_connection()

    try:
        cursor = conn.execute(
            """
            UPDATE security_logs
            SET ip_address = ?,
                username = ?,
                event_type = ?,
                risk_level = ?,
                description = ?
            WHERE id = ?
            """,
            (
                ip_address,
                username,
                event_type,
                classify(event_type),
                description,
                log_id
            )
        )

        conn.commit()
        return cursor.rowcount > 0

    finally:
        conn.close()

def delete_log(log_id):
    conn = get_db_connection()

    try:
        cursor = conn.execute(
            "DELETE FROM security_logs WHERE id = ?",
            (log_id,)
        )

        conn.commit()
        return cursor.rowcount > 0

    finally:
        conn.close()