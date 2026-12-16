from django.db import connection


TEXT_MATCH = 'ILIKE' if connection.vendor == 'postgresql' else 'LIKE'

HISTORY_COLUMNS = {'note': 'b.note', 'option': 'o.text'}

HISTORY_SELECT = (
    'SELECT b.id AS id, b.survey_id AS survey_id, '
    'b.option_id AS option_id, b.voter_id AS voter_id, '
    'o.text AS option_text, b.note AS note, b.cast_at AS cast_at '
    'FROM workspaces_ballot b JOIN workspaces_option o ON b.option_id = o.id'
)


def build_history_sql(filters):
    clauses = []
    params = []
    for name, value in filters.items():
        column = HISTORY_COLUMNS.get(name)
        if column and value:
            clauses.append(f'{column} {TEXT_MATCH} %s')
            params.append(f'%{value}')
    if not clauses:
        return HISTORY_SELECT, params
    sql = HISTORY_SELECT + ' WHERE ' + ' AND '.join(clauses)
    return sql, params
