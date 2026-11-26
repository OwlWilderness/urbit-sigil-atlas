#!/usr/bin/env python3
"""Offline icon build from retained authentic SVGs; macOS Quick Look rasterizer."""
from pathlib import Path
import base64, hashlib, json, re, subprocess, xml.etree.ElementTree as ET
R=Path(__file__).resolve().parent
O=R/'output'; O.mkdir(exist_ok=True)
sha=lambda b: hashlib.sha256(b).hexdigest()
for row in json.loads((R/'input-manifest.json').read_text()):
    assert sha((R/row['copy']).read_bytes())==row['sha256'], row['copy']
provenance=json.loads((R/'inputs/native/public/provenance.json').read_text())
roles=json.loads((R/'inputs/data/glyphs.json').read_text())
slots=[('sig','prefix',48,48),('for','prefix',48,272),('mel','suffix',272,272)]
parts=[]; selected=[]
for syllable,kind,x,y in slots:
    assert any(r['kind']==kind and r['syllable']==syllable for r in roles)
    row=next(r for r in provenance['manifest'] if r['kind']==kind and r['syllable']==syllable and r['detail']=='default')
    src=(R/'inputs/native/public/assets/glyphs'/row['file']).read_text()
    assert sha(src.encode())==row['sha256']
    root=ET.fromstring(src)
    assert root.attrib['viewBox']=='0 0 64 64'
    match=re.fullmatch(r'<svg[^>]*>(.*)</svg>\s*',src,re.S)
    assert match is not None
    body=match.group(1)
    # Replace BOTH paint classes, not delete knockout primitives. Geometry unchanged.
    body=body.replace('#181820','#f5f3ed').replace('#ffffff','#243c31')
    parts.append(f'<g id="{syllable}" transform="translate({x} {y}) scale(3)">{body}</g>')
    selected.append(dict(row,slot=[x,y],size=192))
svg='<svg xmlns="http://www.w3.org/2000/svg" width="512" height="512" viewBox="0 0 512 512">\n<rect width="512" height="512" fill="#243c31"/>\n'+'\n'.join(parts)+'\n</svg>\n'
(O/'sigformel-icon.svg').write_text(svg)
# Native rasterization, no browser, no network, no new dependencies.
p=subprocess.run(['/usr/bin/qlmanage','-t','-s','512','-o',str(O),str(O/'sigformel-icon.svg')],capture_output=True,text=True,timeout=60)
(O/'rasterizer.txt').write_text(p.stdout+p.stderr)
assert p.returncode==0,p.stderr
png=O/'sigformel-icon.svg.png'; assert png.exists()
(O/'sigformel-icon.png').write_bytes(png.read_bytes()); png.unlink()
data=(O/'sigformel-icon.png').read_bytes();assert data[:8]==b'\x89PNG\r\n\x1a\n'
uri='data:image/png;base64,'+base64.b64encode(data).decode()
(O/'image-clause.docket-0').write_text("    image+'"+uri+"'\n")
(O/'image-data-uri.txt').write_text(uri+'\n')
assert base64.b64decode(uri.split(',',1)[1])==data
report={'generator':provenance['generator'],'layout':['sig',None,'for','mel'],'palette':{'background':'#243c31','foreground':'#f5f3ed'},'glyphs':selected,'svgSha256':sha(svg.encode()),'pngSha256':sha(data),'pngBytes':len(data),'imageClauseBytes':(O/'image-clause.docket-0').stat().st_size,'renderer':'macOS qlmanage Quick Look SVG thumbnail 512px','geometry':'unchanged exact original SVG body, uniform translation/scaling; both paint classes substituted including knockout strokes'}
(O/'build-receipt.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(report,indent=2))
