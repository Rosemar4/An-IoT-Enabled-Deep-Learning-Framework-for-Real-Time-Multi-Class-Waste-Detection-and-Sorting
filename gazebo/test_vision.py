"""Exercise decoding without a model download."""
import numpy as np
from PIL import Image
from types import SimpleNamespace
from vision import detect, COCO


class Output:
    def __init__(self, n, cls, confidence):
        self.raw = np.zeros((1, 4+n, 8400), dtype=np.float32)
        self.raw[0,:2,0] = 320
        self.raw[0,4+cls,0] = confidence
        self.raw[0,4,1] = 1  # higher score outside tray

    def get_inputs(self):
        return [SimpleNamespace(name='image')]

    def run(self, _, inputs):
        assert inputs['image'].shape == (1,3,640,640)
        return [self.raw]


im = Image.new('RGB', (480,480))
for cls, conf, expected in [(39,.8,0),(47,.7,3),(0,.9,-1),(39,.1,-1)]:
    assert detect(Output(80,cls,conf), im, COCO)==expected
for i in range(4):
    assert detect(Output(4,i,.8), im, dict(enumerate(['bottle','can','nylon','organic'])))==i
print('Synthetic YOLO output tests passed')
