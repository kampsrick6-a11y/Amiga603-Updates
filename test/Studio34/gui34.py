import tkinter as tk
from unittest.mock import patch
from tempfile import TemporaryDirectory
import time
from pathlib import Path
import panel34 as panel,core34 as f
def widgets(w):
    for child in w.winfo_children():
        yield child
        yield from widgets(child)
def waitjob(w):
    limit=time.monotonic()+15
    while True:
        root.update()
        if str(actions['Controleer online']['state'])=='normal':return
        assert time.monotonic()<limit
        time.sleep(.04)
root=tk.Tk()
root.withdraw()
with patch.object(panel.f,'detect',return_value=[]):
    w=panel.show(root)
    root.update()
    assert w.winfo_viewable()
    assert '0.2.6' in w.winfo_children()[0].cget('text')
    w.destroy()
with TemporaryDirectory() as t:
    card=Path(t)/'card'
    src={f.IMG:b'a'*150000,f.DT:b'old',f.CFG:b'kernel=AmiPi603.img\ndtparam=wifi_psk=test123\n',f.ROM:f.wifi.append(bytes(1048576),{n:b'test' for n in f.wifi.NAMES})}
    for k,v in src.items():f.save(card/k,v)
    pack={k:b'x' for k in f.DRIVERS}
    pack.update({f.IMG:b'b'*200000,'minirom.bin':b'\x11\x11rom','emu68.dtbo':bytes.fromhex('d00dfeed')})
    real=f.install
    with patch.object(f,'detect',return_value=[card]),patch.object(f,'volume',return_value='CAFE'),patch.object(f,'source26',return_value=pack),patch.dict(f.FINGERPRINTS,{f.sha(src[f.IMG]):'0.2.5',f.sha(pack[f.IMG]):'0.2.6'}),patch.object(f,'BASE',Path(t)/'backup'),patch.object(f,'install',lambda *args:real(*args,Path(t)/'backup',lambda p:'CAFE')),patch.object(panel.mb,'showinfo') as done,patch.object(panel.mb,'askyesno',side_effect=[False,True]):
        w=panel.show(root);root.update()
        actions={x.cget('text'):x for x in widgets(w) if isinstance(x,tk.Button)}
        step=next(v for k,v in actions.items() if k.startswith('Stap 1'))
        assert str(step['state'])=='disabled'
        actions['Controleer online'].invoke();waitjob(w)
        assert str(step['state'])=='normal'
        step.invoke()
        assert f.read(card)==src
        step.invoke();waitjob(w)
        assert f.read(card)[f.IMG]==pack[f.IMG] and done.called
        assert str(step['state'])=='disabled' and str(actions['Driverpakket']['state'])=='normal'
        log=next(x for x in widgets(w) if isinstance(x,tk.Text))
        assert 'test123' not in log.get('1.0','end')
        w.destroy()
root.destroy()
print('Panel OK, dry-run, cancel, install, privacy and driver handoff')
