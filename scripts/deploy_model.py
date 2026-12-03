"""Package a native CV Waste Studio LiteRT export without modifying it."""
import hashlib
import json
import shutil
import zipfile
from pathlib import Path
from model_config import ordered_names, generate_config

ROOT = Path(__file__).resolve().parents[1]

def require(condition, message):
    if not condition:
        raise ValueError(message)

def package(root=ROOT):
    models = root / 'models'
    candidates = sorted(models.glob('*.tflite'))
    require(len(candidates) <= 1, 'Keep exactly one TFLite model directly in models/')
    config = json.loads((root/'web/config.json').read_text(encoding='utf-8'))
    site = root/'site'
    if site.exists():
        shutil.rmtree(site)
    shutil.copytree(root/'web', site)
    (site/'.nojekyll').touch()
    if not candidates:
        config['classes'] = []
        (site/'config.json').write_text(json.dumps(config), encoding='utf-8')
        print('Preview: no TFLite model')
        return False
    source = candidates[0]
    names = ordered_names(json.loads((models/'classes.json').read_text(encoding='utf-8')))
    from ai_edge_litert.interpreter import Interpreter
    import numpy as np
    with zipfile.ZipFile(source) as z:
        metadata = json.loads(z.read('metadata.json'))
    require(metadata.get('task') == 'detect', 'Expected native Ultralytics detection export')
    require(ordered_names(metadata['names']) == names, 'Embedded class names differ from classes.json')
    require(metadata.get('imgsz') == [640,640], 'Expected metadata imgsz 640x640')
    interpreter = Interpreter(model_path=str(source), num_threads=2)
    interpreter.allocate_tensors()
    inputs, outputs = interpreter.get_input_details(), interpreter.get_output_details()
    require(len(inputs)==len(outputs)==1, 'Expected one input and output')
    inp, out = inputs[0], outputs[0]
    shape, output = inp['shape'].tolist(), out['shape'].tolist()
    require(shape == [1,3,640,640], f'Unsupported input layout: {shape}; expected native NCHW')
    require(inp['dtype']==out['dtype']==np.float32, 'Expected FP32 input and output')
    require(inp['shape_signature'].tolist()==shape and out['shape_signature'].tolist()==output, 'Dynamic tensors unsupported')
    end2end = bool(metadata.get('end2end',False))
    require(len(output)==3 and output[0]==1 and (output[2]==6 and output[1]>0 if end2end else output[1]==4+len(names) and output[2]>0), f'Unsupported output or class count: {output}')
    ops = sorted({x['op_name'] for x in interpreter._get_ops_details()})
    require(not any(x.startswith('Flex') or x=='CUSTOM' for x in ops), 'Unsupported custom operations')
    interpreter.set_tensor(inp['index'], np.zeros(shape,np.float32))
    interpreter.invoke()
    require(np.isfinite(interpreter.get_tensor(out['index'])).all(), 'Nonfinite smoke-test output')
    digest = hashlib.sha256(source.read_bytes()).hexdigest()
    target = site/'models'; target.mkdir()
    filename = f'model-{digest}.tflite'
    shutil.copyfile(source,target/filename)
    require(hashlib.sha256((target/filename).read_bytes()).hexdigest()==digest, 'Model copy checksum mismatch')
    manifest = dict(file=filename,mode='trained',pipeline='native-litert',inputSize=640,model=source.name,architecture='Ultralytics YOLO',end2end=end2end,outputLayout='xyxy-score-class' if end2end else 'xywh-class-scores',inputLayout='NCHW',prompts=names,sha256=digest)
    for path, data in [(site/'config.json',generate_config(config,names)),(target/'manifest.json',manifest),(target/'validation.json',dict(input=shape,output=output,ops=ops,sha256=digest,smokeTest=True,browserTested=False,mobileTested=False))]:
        path.write_text(json.dumps(data,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    print(json.dumps(manifest,indent=2))
    return True

if __name__=='__main__':
    import os
    trained=package()
    if os.environ.get('GITHUB_OUTPUT'):
        with open(os.environ['GITHUB_OUTPUT'],'a') as f:
            f.write(f'trained={str(trained).lower()}\n')
