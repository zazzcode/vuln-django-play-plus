import json

import yaml


READERS = {
    '.json': json.loads,
    '.yml': yaml.unsafe_load,
}
