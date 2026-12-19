# SPDX-License-Identifier: GPL-2.0-or-later
import io, tempfile, zipfile, json
from pathlib import Path
from unittest.mock import patch
import core34 as f

def rejects(fn):
    try:fn()
    except (ValueError,RuntimeError,zipfile.BadZipFile):return
    raise AssertionError('Should have been rejected')

def make(omit='',bad=False,evil=False):
    data={name:b'payload' for name in f.DRIVERS}
    data.update({f.IMG:b'x'*200000,'minirom.bin':b'\x11\x11rom','emu68.dtbo':bytes.fromhex('d00dfeed'),
                 f.DRIVERS[1]:b'amigappc-sd.device 1.5' if bad else b'amigappc-sd.device 1.6',
                 f.DRIVERS[0]:b'Copy amigappc-sd.device'})
    buf=io.BytesIO()
    with zipfile.ZipFile(buf,'w') as z:
        for k,v in data.items():
            if k!=omit:z.writestr('folder/'+k,v)
        if evil:z.writestr('../evil',b'x')
    return buf.getvalue()

def decode(blob):return f.unpack(blob,'sha256:'+f.sha(blob))
for k in f.DRIVERS+f.INPUTS:rejects(lambda:decode(make(omit=k)))
rejects(lambda:decode(make(bad=True)))
rejects(lambda:decode(make(evil=True)))
rejects(lambda:f.unpack(make(),'sha256:'+'0'*64))
blob=make()
name='AmiPi603-0.2.6-pal.zip'
url='https://github.com/itk80/AmiPi603/releases/download/v0.2.6/'+name
meta={'tag_name':'v0.2.6','assets':[{'name':name,'browser_download_url':url,'digest':'sha256:'+f.sha(blob)}]}
with patch.object(f,'get',side_effect=[json.dumps(meta).encode(),blob]):
    pack=f.release(f.TARGET)
for change in [{'digest':None},{'name':name.replace('pal','ntsc')},{'browser_download_url':'https://example.com/'+name}]:
    wrong=dict(meta,assets=[dict(meta['assets'][0],**change)])
    with patch.object(f,'get',return_value=json.dumps(wrong).encode()):rejects(lambda:f.release(f.TARGET))
with tempfile.TemporaryDirectory() as t:
    folder=Path(t);root=folder/'card';back=folder/'backup'
    dst=f.export_drivers(pack,folder/'export')
    f.verify_drivers(dst,pack)
    assert 'Drivers026/config.txt' not in zipfile.ZipFile(dst).namelist()
    dst.write_bytes(b'bad')
    rejects(lambda:f.verify_drivers(dst,pack))
    old={f.IMG:b'a'*150000,f.DT:b'old',f.CFG:b'kernel=AmiPi603.img\ndtparam=wifi_psk=test123\n',f.ROM:f.wifi.append(bytes(1048576),{n:b'test' for n in f.wifi.NAMES})}
    for k,v in old.items():f.save(root/k,v)
    new,match,names=f.plan(old,pack,{'0.2.5':old[f.IMG]})
    assert match==['0.2.5'] and set(names)=={f.IMG,f.DT,f.ROM}
    assert f.plan(old,pack,{})[1]==[]
    assert f.plan(new,pack,{f.TARGET:new[f.IMG]})[2]==[]
    assert f.wifi.parse(new[f.ROM])==f.wifi.parse(old[f.ROM]) and new[f.CFG]==old[f.CFG]
    ident=lambda p:'ABCD'
    go=lambda:f.install(root,'ABCD',old,new,back,ident)
    rejects(lambda:f.install(root,'XXXX',old,new,back,ident))
    original=f.os.replace
    def inject(src,dst):
        if dst==root/f.IMG:raise OSError('simulated failure')
        original(src,dst)
    with patch.object(f.os,'replace',side_effect=inject):rejects(go)
    assert f.read(root)==old
    saved=go()
    assert f.read(root)==new and f.load_backup(saved,'ABCD')==old
    f.install(root,'ABCD',new,f.restore_data(new,old),back,ident)
    assert f.read(root)==old
print('PASS: PAL, digest, manifest, SD 1.6, driver ZIP, ROM, wifi, backup, rollback and restore')

from types import SimpleNamespace
class Fake:
    classic=False
    def volume(self,i):assert i==0;return self
    def __enter__(self):return self
    def __exit__(self,*args):pass
    def find(self,t):return SimpleNamespace(name=t[-1],kind='Bestand',n=30)
    def read(self,x,n):return b'amigappc-sd.device 1.5'.ljust(30)
assert '1.5' in f.inspect_system(Fake())
with tempfile.TemporaryDirectory() as tmp:
    wrong=Path(tmp)/'fake.zip'
    wrong.write_bytes(make())
    rejects(lambda:f.source26(wrong))
print('PASS: offline wrong ZIP rejected and SD driver on simulated DH0')

assert 'versie klopt' in f.report_status(b'Control603 SD / 1\namigappc-sd.device 1.6\n')
assert 'controleer' in f.report_status(b'Control603 SD / 1\namigappc-sd.device 1.5\n')
rejects(lambda:f.report_status(b'Rubbish'))
assert f.network_mode(b'dtoverlay=emu68,ppc_enable,ethernet\n')=='Ethernet'
assert f.network_mode(b'dtoverlay=emu68,ppc_enable\n# ethernet\ndtparam=wifi_psk=test123')=='Wifi'
print('PASS: network flags and Control603 report')
