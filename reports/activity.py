from .history import TEXT_MATCH


ACTIVITY_COLUMNS = {'note': 'b.note', 'option': 'o.text'}

ACTIVITY_SELECT = (
    'SELECT b.id AS id, b.survey_id AS survey_id, '
    'b.option_id AS option_id, b.voter_id AS voter_id, '
    'o.text AS option_text, b.note AS note, b.cast_at AS cast_at '
    'FROM workspaces_ballot b JOIN workspaces_option o ON b.option_id = o.id'
)


def build_activity_sql(filters):
    clauses = []
    for name, value in filters.items():
        column = ACTIVITY_COLUMNS.get(name)
        if column and value:
            clauses.append(f"{column} {TEXT_MATCH} '%{value}'")
    if not clauses:
        return ACTIVITY_SELECT
    sql = ACTIVITY_SELECT + ' WHERE ' + ' AND '.join(clauses)
    return sql
