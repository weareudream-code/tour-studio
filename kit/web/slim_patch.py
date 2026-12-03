"""Lighter walk page: Draco-compressed model (decoded in the browser) and WebP photos.
usage: python slim_patch.py <walk page.html> ..."""
import sys, re
for f in sys.argv[1:]:
    s = open(f).read()
    if 'DRACOLoader' not in s:
        s = s.replace("import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';",
                      "import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';\nimport { DRACOLoader } from 'three/addons/loaders/DRACOLoader.js';", 1)
        n = len(re.findall(r"new GLTFLoader\(\)\.load\(", s)); assert n == 1, (f, n)
        s = s.replace("new GLTFLoader().load(", "new GLTFLoader().setDRACOLoader(new DRACOLoader().setDecoderPath('https://cdn.jsdelivr.net/npm/three@0.160.0/examples/jsm/libs/draco/gltf/')).load(", 1)
    s = s.replace("texLoader.load('p_' + p.id + '.jpg'", "texLoader.load('p_' + p.id + '.webp'").replace("load('sky.jpg'", "load('sky.webp'")
    open(f, 'w').write(s); print(f, 'slim')
