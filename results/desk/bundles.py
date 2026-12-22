import subprocess

from django.utils.text import slugify


def pack_folder(folder, label, pattern):
    subprocess.run(
        f'tar -cf {label}.tar {pattern}', shell=True, cwd=folder,
        timeout=30,
    )
    return label


def pack_folder_named(folder, label, pattern):
    name = slugify(label) or 'results'
    subprocess.run(
        f'tar -cf {name}.tar {pattern}', shell=True, cwd=folder,
        timeout=30,
    )
    return name
