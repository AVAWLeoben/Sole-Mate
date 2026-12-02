from pathlib import Path
import hashlib, json, os
root = Path.cwd().resolve()
models = root / 'models'
requested = os.environ.get('REQUESTED_MODEL', '').strip()
candidates = sorted(models.rglob('*.pt'))
if requested:
    source = (root / requested).resolve()
elif candidates:
    assert len(candidates) == 1, 'Select one checkpoint explicitly'
    source = candidates[0].resolve()
else:
    source = None
if source:
    assert source.is_relative_to(models.resolve()) and source.is_file() and source.suffix == '.pt'
    classes = json.loads((root / 'web/config.json').read_text())['classes']
    assert classes and len({c['prompt'] for c in classes}) == len(classes), 'Configure unique checkpoint classes first'
    relative = source.relative_to(root).as_posix()
    assert '\n' not in relative and '\r' not in relative
    with open(os.environ['GITHUB_ENV'], 'a') as f:
        f.write(f'MODEL_PATH={relative}\nMODEL_SHA256={hashlib.sha256(source.read_bytes()).hexdigest()}\n')
with open(os.environ['GITHUB_OUTPUT'], 'a') as f:
    f.write(f'trained={str(source is not None).lower()}\n')
print('Trained export' if source else 'Preview deployment: no checkpoint')
