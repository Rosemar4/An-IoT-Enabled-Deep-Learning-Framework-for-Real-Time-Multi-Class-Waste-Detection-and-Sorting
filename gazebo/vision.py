"""Run one CPU inference per sample from the simulated camera."""
import hashlib
import os
from pathlib import Path
import time
import urllib.request

import numpy as np
from PIL import Image

URL = 'https://huggingface.co/webml/yolov8n/resolve/main/onnx/yolov8n.onnx'
SHA = '190ba5f1e61411a001683e349d6b2cdb0804c0dc67a5e34cd8ff6fd00ee54b4d'
ROUTES = {'bottle': 0, 'can': 1, 'nylon': 2, 'organic': 3, 'organic wastes': 3}
COCO = {39: 'bottle', **dict.fromkeys(range(46, 56), 'organic')}


def weights():
    if os.getenv('SORTIFY_MODEL'):
        labels = os.environ['SORTIFY_LABELS'].lower().split(',')
        return os.environ['SORTIFY_MODEL'], {i: x.strip() for i,x in enumerate(labels)}
    model = Path('build/yolov8n.onnx')
    if not model.exists() or hashlib.sha256(model.read_bytes()).hexdigest() != SHA:
        print('Fetching YOLOv8n (12.8 MB)...')
        with urllib.request.urlopen(URL, timeout=90) as response:
            data = response.read(16000000)
        if hashlib.sha256(data).hexdigest() != SHA:
            raise ValueError('Unexpected model checksum')
        model.write_bytes(data)
    return str(model), COCO


def detect(session, image, labels):
    tensor = np.asarray(image.convert('RGB').resize((640,640)), dtype=np.float32)
    tensor = tensor.transpose(2,0,1)[None] / 255.
    rows = session.run(None, {session.get_inputs()[0].name: tensor})[0][0]
    if rows.shape[0] < rows.shape[1]:
        rows = rows.T
    if rows.shape[1] != (84 if labels is COCO else 4+len(labels)):
        raise ValueError('Expected raw YOLOv8 detection output, no NMS')
    # Only one item on the tray. Ignore detections in the surrounding tub.
    rows = rows[(abs(rows[:,0]-320)<165) & (abs(rows[:,1]-320)<165)]
    if not len(rows):
        return -1
    scores = rows[:,4:]
    index, cls = np.unravel_index(scores.argmax(), scores.shape)
    score = float(scores[index,cls])
    name = labels.get(cls, 'unsupported')
    print(f'YOLO | class {cls} ({name}), confidence {score:.3f}')
    return ROUTES.get(name,-1) if score >= .30 else -1


if __name__ == '__main__':
    import onnxruntime as ort
    folder = Path(os.environ['SORTIFY_RUN'])
    path, labels = weights()
    options = ort.SessionOptions()
    options.intra_op_num_threads = 2
    model = ort.InferenceSession(path, options, providers=['CPUExecutionProvider'])
    (folder/'ready').touch()
    while True:
        for frame in folder.glob('*.ppm'):
            with Image.open(frame) as image:
                route = detect(model,image,labels)
            frame.unlink()
            temp = frame.with_suffix('.part')
            temp.write_text(str(route))
            temp.replace(frame.with_suffix('.txt'))
        time.sleep(.1)
