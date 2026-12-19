# SPDX-License-Identifier: GPL-2.0-or-later
import sys
from pathlib import Path
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here))
import tkinter as tk
import panel34

def launch():
    root=tk.Tk()
    if (here/'Studio.py').is_file() and (here/'bootcheck.py').is_file():
        import Studio
        import types
        sys.modules['fwpanel']=types.SimpleNamespace(show=lambda parent:panel34.show(parent,app))
        app=Studio.App(root)
        root.title('AmiPi603 Studio 3.4   /   PAL   /   CM4')
        def display(parent):
            for widget in parent.winfo_children():
                if isinstance(widget,tk.Label) and '3.3   BOOT603' in widget.cget('text'):
                    widget.configure(text='3.4   /   CM4   /   PAL')
                display(widget)
        display(root)
    else:
        root.withdraw()
        win=panel34.show(root)
        win.update_idletasks()
        win.lift()
    if '--smoke' in sys.argv:
        root.update()
        assert any(isinstance(c,tk.Toplevel) and c.winfo_viewable() for c in root.winfo_children())
        root.destroy()
        return
    root.mainloop()
if __name__=='__main__':launch()
