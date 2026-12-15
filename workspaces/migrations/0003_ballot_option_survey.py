from django.db import migrations


def add_checks(apps, schema_editor):
    if schema_editor.connection.vendor == 'postgresql':
        schema_editor.execute("""
            ALTER TABLE workspaces_option
            ADD CONSTRAINT option_survey_key UNIQUE (id, survey_id)
        """)
        schema_editor.execute("""
            ALTER TABLE workspaces_ballot
            ADD CONSTRAINT ballot_option_survey
            FOREIGN KEY (option_id, survey_id)
            REFERENCES workspaces_option (id, survey_id)
        """)
        return

    # SQLite cannot add a composite foreign key to an existing table.
    with schema_editor.connection.cursor() as cursor:
        cursor.execute("""
            SELECT 1 FROM workspaces_ballot b
            JOIN workspaces_option o ON o.id = b.option_id
            WHERE b.survey_id <> o.survey_id LIMIT 1
        """)
        if cursor.fetchone():
            raise ValueError('A ballot refers to another survey’s option.')

    for event in ('INSERT', 'UPDATE'):
        schema_editor.execute(f"""
            CREATE TRIGGER ballot_option_{event}
            BEFORE {event} ON workspaces_ballot
            WHEN NOT EXISTS (
                SELECT 1 FROM workspaces_option
                WHERE id = NEW.option_id AND survey_id = NEW.survey_id
            )
            BEGIN
                SELECT RAISE(ABORT, 'Choose an option from this survey.');
            END
        """)
        schema_editor.execute(f"""
            CREATE TRIGGER option_survey_{event}
            AFTER {event} ON workspaces_option
            WHEN EXISTS (
                SELECT 1 FROM workspaces_ballot
                WHERE option_id = NEW.id AND survey_id <> NEW.survey_id
            )
            BEGIN
                SELECT RAISE(ABORT, 'This option has ballots.');
            END
        """)


def remove_checks(apps, schema_editor):
    if schema_editor.connection.vendor == 'postgresql':
        schema_editor.execute("""
            ALTER TABLE workspaces_ballot DROP CONSTRAINT ballot_option_survey
        """)
        schema_editor.execute("""
            ALTER TABLE workspaces_option DROP CONSTRAINT option_survey_key
        """)
        return

    for event in ('INSERT', 'UPDATE'):
        schema_editor.execute(f'DROP TRIGGER option_survey_{event}')
        schema_editor.execute(f'DROP TRIGGER ballot_option_{event}')


class Migration(migrations.Migration):
    dependencies = [('workspaces', '0002_demo_identity')]
    operations = [migrations.RunPython(add_checks, remove_checks)]
