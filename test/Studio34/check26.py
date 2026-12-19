import core34 as f
from tempfile import TemporaryDirectory
from pathlib import Path
with TemporaryDirectory() as t:
    data=f.release('0.2.6')
    dst=f.export_drivers(data,Path(t))
    f.verify_drivers(dst,data)
    print('PAL 0.2.6 and SD driver validated',f.sha(data[f.IMG]))
    for version in ('0.2.4','0.2.5'):
        print(version, f.sha(f.release(version)[f.IMG]))
