#!/usr/bin/env python3
"""Prepare an IMAGE-ONLY local successor from freshly retrieved owner metadata.
Never writes back to source, and refuses an existing output. No network.
"""
from pathlib import Path
import re,sys
R=Path(__file__).resolve().parent
def merge(source,clause):
    assert clause.strip().startswith("image+'data:image/png;base64,")
    assert clause.count('\n')==1
    lines=source.splitlines(keepends=True)
    matches=[i for i,l in enumerate(lines) if re.match(r'^\s*image\+',l)]
    assert len(matches)<=1,'Multiple image fields; inspect manually'
    if matches:
        i=matches[0]
        assert re.fullmatch(r"[ \t]*image\+'[^'\r\n]*'\r?\n?",lines[i]),'Multiline or unsupported image clause; inspect manually'
        lines[i]=clause
    else:
        end=[i for i,l in enumerate(lines) if l.strip()=='==']
        assert len(end)==1,'Expected a single top-level descriptor terminator'
        lines.insert(end[0],clause)
    merged=''.join(lines)
    strip=lambda s: ''.join(l for l in s.splitlines(keepends=True) if not re.match(r'^\s*image\+',l))
    assert strip(merged)==strip(source),'Non-image metadata changed'
    return merged
if __name__=='__main__':
    assert len(sys.argv)==3,'Usage: python3 merge-image.py CURRENT-OWNER.docket-0 NEW-LOCAL.docket-0'
    source=Path(sys.argv[1]);dest=Path(sys.argv[2]);assert source.resolve()!=dest.resolve()
    data=merge(source.read_text(),(R/'output/image-clause.docket-0').read_text())
    with dest.open('x') as f:f.write(data)
    print('Prepared local image-only successor:',dest.resolve())
    print('No upload/commit/install performed. Preserve current native publisher and glob; owner suspension diagnosis remains separate.')
