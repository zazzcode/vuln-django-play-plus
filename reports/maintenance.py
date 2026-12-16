from django.db import DataError, connection, transaction


def clear_options(ids):
    if not ids:
        return 0
    statement = (
        'DELETE FROM workspaces_option WHERE id IN ('
        + ','.join(ids) + ')'
    )
    with connection.cursor() as cursor:
        cursor.execute(statement)
        return cursor.rowcount


def reset_options(ids):
    if not ids:
        return 0
    placeholders = ','.join(['%s'] * len(ids))
    statement = (
        'UPDATE workspaces_option SET votes = 0 WHERE id IN ('
        + placeholders + ')'
    )
    try:
        with transaction.atomic():
            with connection.cursor() as cursor:
                cursor.execute(statement, list(ids))
                return cursor.rowcount
    except DataError:
        return None
