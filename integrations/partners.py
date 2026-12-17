import os


def partner_key():
    return os.environ.get('PARTNER_KEY', 'desk-partner-sample')
