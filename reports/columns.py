def select_columns(fields):
    chosen = [part.strip() for part in fields.split(',') if part.strip()]
    listing = ', '.join(chosen) if chosen else 'id'
    return f'SELECT {listing} FROM workspaces_option'
