from pathlib import Path
import re, sys
if len(sys.argv) != 3:
    raise SystemExit('Usage: python copy_vanilla_gfx.py "STELLARIS_INSTALL" "ACTIVE_MOD_ROOT"')
game, mod = map(Path, sys.argv[1:])
if not (game/'interface').is_dir() or not (mod/'common').is_dir():
    raise SystemExit('Invalid game or mod path')
# Match native sprite declarations; handle quoted braces and comments.
rx = re.compile(r'(?m)^\s*(\w*[Ss]prite\w*|spriteType)\s*=\s*\{')
lex = re.compile(r'"(?:\\.|[^"\\])*"|#[^\n]*|[{}]')
blocks = {}
for p in (game/'interface').rglob('*.gfx'):
    s = p.read_text(encoding='utf-8-sig',errors='replace')
    for m in rx.finditer(s):
        n=1
        for t in lex.finditer(s,m.end()):
            if t.group()=='{': n+=1
            elif t.group()=='}':
                n-=1
                if n==0:
                    b=s[m.start():t.end()].strip()
                    name=re.search(r'\bname\s*=\s*"([^"\n]+)"',b)
                    if name: blocks[name.group(1)]=b
                    break
mapping={f'GFX_crisis_defender_level_{i}_btn':f'GFX_crisis_rhodes_level_{i}_btn' for i in range(1,6)}
mapping.update({f'GFX_defender_path_{s}':f'GFX_rhodes_new_home_path_{s}' for s in ['level_boxes','progressbar','levels_frame','title_box','bg']})
mapping['GFX_ap_defender_of_the_galaxy']='GFX_ap_rhodes_new_home'
missing=[k for k in mapping if k not in blocks]
if missing:
    print('Missing vanilla sprite(s):', *missing, sep='\n')
    print('Available defender sprites:', *sorted(k for k in blocks if 'defender' in k.lower()), sep='\n')
    raise SystemExit('No file written. Send this output and the original .gfx files.')
result=[]
for old,new in mapping.items():
    b=blocks[old]
    b=re.sub(r'(\bname\s*=\s*")'+re.escape(old)+r'(")',lambda m:m[1]+new+m[2],b,count=1)
    result.append(b)
target=mod/'interface/rhodes_new_home.gfx'; target.parent.mkdir(parents=True,exist_ok=True)
target.write_text('spriteTypes = {\n'+'\n'.join(result)+'\n}\n',encoding='utf-8')
print('Created',target)
