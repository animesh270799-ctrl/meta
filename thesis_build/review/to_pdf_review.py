import uno, sys, time, subprocess, os
from com.sun.star.beans import PropertyValue
def P(n, v): p = PropertyValue(); p.Name = n; p.Value = v; return p
src, dst = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2])
proc = subprocess.Popen(['soffice', '--headless', '--invisible', '--norestore', '--accept=socket,host=localhost,port=2002;urp;'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
ctx = None
for _ in range(60):
    try:
        local = uno.getComponentContext(); res = local.ServiceManager.createInstanceWithContext('com.sun.star.bridge.UnoUrlResolver', local)
        ctx = res.resolve('uno:socket,host=localhost,port=2002;urp;StarOffice.ComponentContext'); break
    except Exception: time.sleep(1)
desktop = ctx.ServiceManager.createInstanceWithContext('com.sun.star.frame.Desktop', ctx)
doc = desktop.loadComponentFromURL(uno.systemPathToFileUrl(src), '_blank', 0, (P('Hidden', True),))
st = doc.getStyleFamilies().getByName('ParagraphStyles')
for n, lv in [('Heading 1', 1), ('Heading 2', 2), ('Heading 3', 3)]:
    if st.hasByName(n) and st.getByName(n).OutlineLevel == 0: st.getByName(n).OutlineLevel = lv
# Word does not number header and footer lines; switch them off here too so the PDF matches the Word file
ps = doc.getStyleFamilies().getByName('PageStyles')
for i in range(ps.getCount()):
    pg = ps.getByIndex(i)
    for on, names in (('HeaderIsOn', ('HeaderText', 'HeaderTextFirst', 'HeaderTextLeft', 'HeaderTextRight')), ('FooterIsOn', ('FooterText', 'FooterTextFirst', 'FooterTextLeft', 'FooterTextRight'))):
        if not pg.getPropertyValue(on): continue
        for nm in names:
            try: txt = pg.getPropertyValue(nm)
            except Exception: txt = None
            if txt is None: continue
            en = txt.createEnumeration()
            while en.hasMoreElements():
                par = en.nextElement()
                try: par.setPropertyValue('ParaLineNumberCount', False)
                except Exception: pass
for _ in range(2):  # twice so page numbers settle after the TOC is filled in
    idx = doc.getDocumentIndexes()
    for i in range(idx.getCount()): idx.getByIndex(i).update()
    doc.getTextFields().refresh(); doc.refresh()
filt = uno.Any('[]com.sun.star.beans.PropertyValue', tuple([P('ExportBookmarks', True), P('ExportNotes', False), P('UseLosslessCompression', True), P('ReduceImageResolution', False), P('SelectPdfVersion', 1)]))
doc.storeToURL(uno.systemPathToFileUrl(dst), (P('FilterName', 'writer_pdf_Export'), P('FilterData', filt)))
doc.close(True)
try: desktop.terminate()
except Exception: pass
proc.wait(timeout=30); print('saved', dst)
