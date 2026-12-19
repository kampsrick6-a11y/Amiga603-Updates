import tkinter as tk
from unittest.mock import patch
import panel34 as panel
root=tk.Tk()
root.withdraw()
with patch.object(panel.f,'detect',return_value=[]):
    w=panel.show(root)
    root.update()
    assert w.winfo_viewable()
    assert '0.2.6' in w.winfo_children()[0].cget('text')
    w.destroy()
root.destroy()
print('Panel OK')
