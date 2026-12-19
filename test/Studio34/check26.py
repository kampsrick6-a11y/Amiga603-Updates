import core34 as f
from tempfile import TemporaryDirectory
from pathlib import Path
with TemporaryDirectory() as t:
    data=f.release('0.2.6')
    dst=f.export_drivers(data,Path(t))
    f.verify_drivers(dst,data)
    print('PAL 0.2.6 and SD driver validated',f.sha(data[f.IMG]))
    print('PAL verified asset',f.asset('0.2.6')[1])
    print('SD hash',f.sha(data['amigappc-sd.device']))
    for version in ('0.2.4','0.2.5'):
        prev=f.release(version)
        print(version, f.sha(prev[f.IMG]))
        folder=Path(t)/version
        old={f.IMG:prev[f.IMG],f.DT:prev['emu68.dtbo'],f.CFG:b'kernel=AmiPi603.img\ndtparam=wifi_psk=test123\n',f.ROM:f.wifi.append(bytes(1048576),{n:b'test' for n in f.wifi.NAMES})}
        old[f.ROM]=f.new_rom(old[f.ROM],prev['minirom.bin'])
        for k,v in old.items():f.save(folder/k,v)
        new,match,names=f.plan(old,data,{version:prev[f.IMG]})
        assert match==[version]
        print('Update',version,names)
        back=f.install(folder,'00000000',old,new,Path(t)/'backup',lambda p:'00000000')
        assert f.read(folder)==new and f.load_backup(back,'00000000')==old
        assert f.plan(new,data,{'0.2.6':data[f.IMG]})[2]==[]
        assert f.wifi.parse(new[f.ROM])==f.wifi.parse(old[f.ROM]) and new[f.CFG]==old[f.CFG]
        print('Real PAL migration passed',version)
