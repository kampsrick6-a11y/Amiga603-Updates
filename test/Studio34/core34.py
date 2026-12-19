# SPDX-License-Identifier: GPL-2.0-or-later
import os, re, ctypes, hashlib, io, json, zipfile, shutil, tempfile, time
from pathlib import Path
from urllib.request import Request, urlopen
import wifi34 as wifi
def new_rom(old,mini):
    kick=524288
    check(2<=len(mini)<kick and mini[:2]==b'\x11\x11','Onbekende minirom.')
    return wifi.append(old[:kick]+mini.ljust(kick,b'\xff'),wifi.parse(old))

IMG, DT, ROM, CFG = FILES = ('AmiPi603.img','overlays/emu68.dtbo','rom-bppc.bin','config.txt')
BASE = Path(os.environ.get('LOCALAPPDATA', str(Path.home()))) / 'AmiPi603-Studio' / 'Backups'
TARGET = '0.2.6'
def check(ok, text):
    if not ok: raise ValueError(text)
def sha(data): return hashlib.sha256(data).hexdigest()
def hashes(d): return {k:sha(d[k]) for k in FILES}
def volume(root):
    k=ctypes.windll.kernel32
    label=ctypes.create_unicode_buffer(256)
    fs=ctypes.create_unicode_buffer(64)
    serial=ctypes.c_uint32()
    check(k.GetVolumeInformationW(str(root),label,256,ctypes.byref(serial),None,None,fs,64),
          'Kan het volume niet lezen.')
    check(label.value.upper()=='AMIPI603' and fs.value.upper() in ('FAT','FAT32'), 'Geen AMIPI603 FAT-volume.')
    return '%08X'%serial.value
def detect():
    k=ctypes.windll.kernel32
    for letter in 'DEFGHIJKLMNOPQRSTUVWXYZAB':
        root=Path(letter+':\\')
        if k.GetDriveTypeW(str(root)) not in (2,3): continue
        try: volume(root)
        except (ValueError,OSError): continue
        yield root
def read(root):
    result={}
    for name in FILES:
        f=root/name
        check(not f.is_symlink() and f.is_file() and 0<f.stat().st_size<=32*1024**2,'Ontbreekt of ongeldig: '+name)
        result[name]=f.read_bytes()
    return result
def kernel(data):
    lines=data[CFG].decode('utf-8-sig').splitlines()
    return [s.split('#')[0].split('=',1)[1].strip() for s in lines if re.match(r'^\s*kernel\s*=',s,re.I)]
def get(url,limit):
    with urlopen(Request(url,headers={'User-Agent':'AmiPi603-Studio/3.4'}), timeout=12) as r:
        check(r.geturl().startswith('https://'),'Beveiligde verbinding vereist.')
        b=r.read(limit+1)
        check(0<len(b)<=limit,'Ongeldige downloadgrootte.')
        return b
VERSIONS=(TARGET,'0.2.5','0.2.4','0.2.3')
DRIVERS=('Update-AmiPi603','amigappc-sd.device','amigappc-net.device',
         'amigappc-usb.device','AmigaPPCRTG.card','W3D_AmigaPPC.library','wifistatus','AmiPi603Update')
INPUTS=(IMG,'emu68.dtbo','minirom.bin')
def asset(version):
    check(version in VERSIONS,'Onbekende versie.')
    tag='v'+version
    r=json.loads(get('https://api.github.com/repos/itk80/AmiPi603/releases/tags/'+tag,2000000))
    check(r['tag_name']==tag and not r.get('draft'),'Verkeerde of niet gepubliceerde release.')
    name='AmiPi603-'+version+'-pal.zip'
    items=[x for x in r['assets'] if x['name']==name]
    check(len(items)==1,'Officieel PAL-pakket ontbreekt in '+tag)
    a=items[0]
    url='https://github.com/itk80/AmiPi603/releases/download/'+tag+'/'+name
    check(a['browser_download_url']==url,'Verkeerde downloadbron.')
    digest=a.get('digest') or ''
    check(re.fullmatch(r'sha256:[a-f0-9]{64}',digest),'GitHub heeft geen bruikbare SHA-256.')
    return url,digest

def unpack(blob,digest,full=True):
    check('sha256:'+sha(blob)==digest,'ZIP wijkt af van GitHub.')
    with zipfile.ZipFile(io.BytesIO(blob)) as z:
        names=INPUTS+(DRIVERS if full else ())
        entries={}
        for m in z.infolist():
            parts=m.filename.split('/')
            check(not m.filename.startswith('/') and '..' not in parts and '\\' not in m.filename and ':' not in m.filename,'Ongeldig pad in pakket.')
            name=parts[-1]
            if name not in names:continue
            check(name not in entries and 0<m.file_size<=32*1024**2,'Dubbel of ongeldig pakketbestand: '+name)
            entries[name]=m
        for n in names:check(n in entries,'Pakket mist '+n)
        check(len({str(Path(m.filename).parent) for m in entries.values()})==1,'Bestanden uit verschillende mappen.')
        check(sum(m.file_size for m in entries.values())<=64*1024**2,'Uitgepakt pakket is te groot.')
        files={k:z.read(m) for k,m in entries.items()}
    if full:
        check(b'amigappc-sd.device 1.6' in files[DRIVERS[1]],'SD-driver 1.6 niet herkend.')
        check(b'amigappc-sd.device' in files[DRIVERS[0]],'Installatiescript niet herkend.')
    return files

def release(version):
    url,digest=asset(version)
    return unpack(get(url,64*1024**2),digest,version==TARGET)

def plan(old,target,known):
    new=prepare(old,tuple(target[n] for n in INPUTS))
    matches=[v for v,img in known.items() if old[IMG]==img]
    changed=[k for k in FILES if new[k]!=old[k]]
    return new,matches,changed

def export_drivers(files,base=None):
    if base is None:base=BASE.parent/'OS4'
    base.mkdir(parents=True,exist_ok=True)
    out=Path(tempfile.mkdtemp(prefix='PAL-026-',dir=base))
    dst=out/'Drivers026.zip'
    with zipfile.ZipFile(dst,'x',zipfile.ZIP_DEFLATED) as z:
        for name in DRIVERS:
            m=zipfile.ZipInfo('Drivers026/'+name)
            m.create_system=3
            m.external_attr=0o100755<<16
            z.writestr(m,files[name],compress_type=zipfile.ZIP_DEFLATED)
        z.writestr('Drivers026/Controle',b'Version amigappc-sd.device\nVersion amigappc-net.device\n')
    verify_drivers(dst,files)
    return dst

def verify_drivers(dst,files):
    with zipfile.ZipFile(dst) as z:
        check(z.testzip() is None,'Drivers026.zip beschadigd.')
        for name in DRIVERS:check(z.read('Drivers026/'+name)==files[name],'Drivercontrole mislukt: '+name)

def prepare(old,package):
    check([k.lower() for k in kernel(old)]==[IMG.lower()],'Controleer kernel= in config.txt. Geen eenduidige AmiPi603.img.')
    img,dt,mini=package
    check(dt[:4]==bytes.fromhex('d00dfeed') and len(img)>100000,'Ongeldige firmware of overlay.')
    new=old.copy()
    new[IMG],new[DT],new[ROM]=img,dt,new_rom(old[ROM],mini)
    check(old[ROM][:524288]==new[ROM][:524288] and wifi.parse(old[ROM])==wifi.parse(new[ROM]),'Kickstart of wifi wijkt af.')
    return new
def save(f,data):
    f.parent.mkdir(parents=True,exist_ok=True)
    with f.open('xb') as h:
        h.write(data); h.flush(); os.fsync(h.fileno())
    check(f.read_bytes()==data,'Schrijfcontrole mislukt: '+f.name)
def backup(old,identity,base=BASE):
    dest=base/identity
    dest.mkdir(parents=True,exist_ok=True)
    out=Path(tempfile.mkdtemp(prefix=time.strftime('%Y%m%d-%H%M%S-'),dir=dest))
    for k in FILES: save(out/k,old[k])
    save(out/'backup.json',json.dumps({'id':identity,'sha256':hashes(old)}).encode())
    check(load_backup(out,identity)==old,'Back-upcontrole mislukt.')
    return out
def load_backup(path,identity):
    m=json.loads((path/'backup.json').read_text())
    d=read(path)
    check(m=={'id':identity,'sha256':hashes(d)},'Verkeerde kaart of beschadigde back-up.')
    return d
def restore_data(old,b):
    check(old[CFG]==b[CFG] and old[ROM][:524288]==b[ROM][:524288],'Configuratie of Kickstart wijkt af.')
    return b
def install(root,identity,old,new,base=BASE,identify=volume):
    check(identify(root)==identity and read(root)==old,'Kaart gewijzigd. Scan opnieuw.')
    check(new[CFG]==old[CFG] and new[ROM][:524288]==old[ROM][:524288],'Configuratie of Kickstart gewijzigd.')
    names=[k for k in (DT,ROM,IMG) if old[k]!=new[k]]
    check(names,'Alle bestanden zijn al gelijk.')
    check(shutil.disk_usage(root).free>sum(len(new[k])+len(old[k]) for k in names)+1048576,'Onvoldoende vrije ruimte.')
    dest=backup(old,identity,base)
    staged={}; done=[]
    try:
        for k in names:
            check(identify(root)==identity,'Kaart verwisseld.')
            t=(root/k).with_suffix('.'+os.urandom(8).hex()+'.tmp')
            save(t,new[k]); staged[k]=t
        check(read(root)==old,'Bootbestanden gewijzigd.')
        for k in names:
            check(identify(root)==identity and (root/k).read_bytes()==old[k] and (root/CFG).read_bytes()==old[CFG] and staged[k].read_bytes()==new[k],'Kaart of bestand gewijzigd.')
            os.replace(staged[k],root/k); done.append(k)
        check(identify(root)==identity and read(root)==new,'Eindcontrole mislukt.')
    except Exception as err:
        try:
            for k in reversed(done):
                check(identify(root)==identity and (root/k).read_bytes()==new[k],'Kaart of bestand gewijzigd.')
                save(staged[k],old[k]); os.replace(staged[k],root/k)
            check(identify(root)==identity and read(root)==old,'Herstel niet bevestigd.')
        except Exception as rollback:
            raise RuntimeError(f'Stop. Herstel niet bevestigd. Back-up {dest}\n{rollback}') from err
        raise RuntimeError(f'{err}\nOrigineel gecontroleerd. Back-up {dest}') from err
    finally:
        for f in staged.values():
            try:
                if identify(root)==identity: f.unlink(missing_ok=True)
            except (OSError,ValueError): pass
    return dest

PAL_DIGEST='sha256:40f19aaa6084367d2dd60eb540fe5cecc48e124b2025dbe5a60bf25043a9bc58'
SD_HASH='145d437bdc57786ff4e55c5594c4ac0a13bf97dfda5b62ef24e24b6b65f15137'
FINGERPRINTS={
    '02bb46191d5d2c4c307b86c11a24951c9879c9b13c6a87be13fa1abfa34cffb4':'0.2.4',
    'ce392a6891731a1aaed5917e22204dca89dab09ff0a0e365e2eb34617149ea38':'0.2.5',
    '2e32a8ad79faafb91671204563cca9ed2e7059004d897a64f6c7e165d6790421':'0.2.6',
}
def source26(path=None):
    if path is None:
        url,digest=asset(TARGET)
        check(digest==PAL_DIGEST,'Release gewijzigd. Geen installatie. Controleer het nieuwe pakket afzonderlijk.')
        blob=get(url,64*1024**2)
    else:
        check(path.is_file() and 0<path.stat().st_size<=64*1024**2,'Geen geldig ZIP-bestand.')
        blob=path.read_bytes()
    target=unpack(blob,PAL_DIGEST)
    check(FINGERPRINTS.get(sha(target[IMG]))==TARGET and sha(target[DRIVERS[1]])==SD_HASH,'Onbekende firmware of SD-driver.')
    return target

def driver_status(data):
    if sha(data)==SD_HASH:return 'SD 1.6   /   exacte overeenkomst met PAL 0.2.6'
    m=re.search(rb'amigappc-sd\.device (\d{1,3}\.\d{1,3})\b',data)
    return ('SD '+m[1].decode() if m else 'Onbekende SD-driver')+'   /   geen overeenkomst met de geteste versie'

def inspect_system(im):
    check(not im.classic,'Kies een OS4-image of SD-kaart.')
    with im.volume(0) as v:
        full=()
        for name in ('Kickstart','amigappc-sd.device'):
            item=v.find(full+(name,))
            check(item,'Kickstart/amigappc-sd.device ontbreekt op DH0.')
            full+=(item.name,)
        check(item.kind=='Bestand' and 0<item.n<=2*1024**2,'Onverwacht driverbestand.')
        data=v.read(item,item.n+1)
        check(len(data)==item.n,'SD-driver niet volledig gelezen.')
    return driver_status(data)

def network_mode(cfg):
    lines=cfg.decode('utf-8-sig').splitlines()
    rows=[row.split('#',1)[0].split('=',1)[1].lower().split(',') for row in lines
          if re.match(r'^\s*dtoverlay\s*=\s*emu68\s*(?:,|$)',row,re.I)]
    if len(rows)!=1:return 'Onbekend'
    options={x.strip() for x in rows[0]}
    if 'wifi-fake' in options:return 'Simulatie'
    return 'Ethernet' if 'ethernet' in options else 'Wifi'

def report_status(data):
    check(len(data)<4096 and data.startswith(b'Control603 SD / 1'),'Ongeldig rapport.')
    m=re.search(rb'(?im)^\s*amigappc-sd\.device\s+(\d+\.\d+)\b',data)
    check(m,'Geen geladen SD-driver in het rapport herkend.')
    return 'OS4-rapport   /   SD '+m[1].decode()+('   /   versie klopt' if m[1]==b'1.6' else '   /   controleer de OS4-update')
