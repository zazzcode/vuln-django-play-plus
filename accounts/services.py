EDITABLE = ('display_name', 'bio', 'website', 'theme', 'phone')


def apply_changes(instance, data):
    for key, value in data.items():
        setattr(instance, key, value)
    instance.save()


def sync_profile(profile, payload):
    profile.__dict__.update(payload)
    profile.save()


def apply_preferences(instance, data):
    for key in EDITABLE:
        if key in data:
            setattr(instance, key, data[key])
    instance.save()
