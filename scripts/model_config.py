"""Derive browser vocabulary from checkpoint class IDs, not GUI ordering."""


def ordered_names(names):
    if isinstance(names, (list, tuple)):
        result = list(names)
    elif isinstance(names, dict):
        by_id = {}
        for key, value in names.items():
            index = int(key)
            if index in by_id:
                raise ValueError(f'Duplicate class ID: {index}')
            by_id[index] = value
        if set(by_id) != set(range(len(by_id))):
            raise ValueError('Class IDs must be contiguous and start at zero')
        result = [by_id[i] for i in range(len(by_id))]
    else:
        raise ValueError('Unsupported checkpoint class names')
    if not result or any(not isinstance(n, str) or not n.strip() for n in result):
        raise ValueError('Checkpoint must contain nonempty class names')
    if len(set(result)) != len(result):
        raise ValueError('Checkpoint class names must be unique')
    return result


def generate_config(config, names):
    names = ordered_names(names)
    overrides = {}
    for entry in config.get('classes', []):
        prompt = entry['prompt']
        if prompt in overrides:
            raise ValueError(f'Duplicate class override: {prompt}')
        overrides[prompt] = entry
    classes = []
    for name in names:
        entry = {'de': name, 'en': name, **overrides.get(name, {}), 'prompt': name}
        classes.append(entry)
    return {**config, 'classes': classes}
