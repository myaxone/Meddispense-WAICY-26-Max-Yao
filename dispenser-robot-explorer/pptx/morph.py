# Adds a Morph transition to every slide after the first. Shapes that share an objectName starting with "!!"
# are matched across slides, so the model, titles, cards and counters glide between positions the way the site
# animates them on scroll. Older PowerPoint versions fall back to a fade.
import re, sys, zipfile, shutil
src = sys.argv[1]; tmp = src + ".tmp"
MC = 'xmlns:mc="http://schemas.openxmlformats.org/markup-compatibility/2006"'
def trans(ms):
    return (f'<mc:AlternateContent {MC}><mc:Choice xmlns:p159="http://schemas.microsoft.com/office/powerpoint/2015/09/main" '
            f'xmlns:p14="http://schemas.microsoft.com/office/powerpoint/2010/main" Requires="p159">'
            f'<p:transition spd="slow" p14:dur="{ms}"><p159:morph option="byObject"/></p:transition></mc:Choice>'
            f'<mc:Fallback><p:transition spd="slow"><p:fade/></p:transition></mc:Fallback></mc:AlternateContent>')
# slower glides where the 3D model or the AI drawing moves, a quick one between sections
def dur(xml):
    if '!!model' in xml or '!!pipeline' in xml or '!!hero-photo' in xml: return 1400
    if '!!gcard' in xml: return 1000
    return 700
with zipfile.ZipFile(src) as zi, zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as zo:
    for it in zi.infolist():
        if it.is_dir(): continue
        data = zi.read(it.filename)
        m = re.fullmatch(r"ppt/slides/slide(\d+)\.xml", it.filename)
        if m and int(m.group(1)) > 1:
            x = data.decode("utf-8"); x = re.sub(r"<p:transition.*?</p:transition>|<mc:AlternateContent.*?</mc:AlternateContent>", "", x, flags=re.S)
            t = trans(dur(x))
            x = x.replace("</p:clrMapOvr>", "</p:clrMapOvr>" + t, 1) if "</p:clrMapOvr>" in x else x.replace("</p:cSld>", "</p:cSld>" + t, 1)
            data = x.encode("utf-8")
        zo.writestr(it, data)
shutil.move(tmp, src); print("morph added")
