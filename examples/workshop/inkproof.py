"""Preview one shared ink field on a black SVG from typeset.py. No plate edits."""

from xml.etree import ElementTree as ET
from pathlib import Path
import argparse, html, json, re


def build(source, dest, title, divide=None):
    root = ET.parse(source).getroot()
    x, y, w, h = map(float, root.attrib["viewBox"].split())
    shift = root[0].get("transform", "translate(0 0)")
    if x or y or len(root) != 1 or not re.fullmatch(r"translate\([-.0-9 ]+\)", shift):
        raise ValueError(
            "Supply a zero-origin typeset.py master with one translated layer"
        )
    if any("transform" in group.attrib for group in root[0]):
        raise ValueError("Unexpected run-level transform")
    # Clip paths contain the original rigid glyphs. The only color source is the ink field.
    paths = "".join(
        '<path d="{}" transform="{}"/>'.format(
            html.escape(p.get("d")), shift + " " + html.escape(p.get("transform"))
        )
        for p in root.iter("{http://www.w3.org/2000/svg}path")
    )
    if not paths:
        raise ValueError("No outlined glyphs")
    cfg = dict(
        w=w, h=h, width=root.get("width"), height=root.get("height"), divide=divide
    )
    Path(dest).write_text(
        TEMPLATE.replace("TITLE_HERE", html.escape(title))
        .replace("PATHS_HERE", paths)
        .replace("CONFIG_HERE", json.dumps(cfg))
    )


TEMPLATE = """<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>TITLE_HERE • Inking study</title>
<style>
*{box-sizing:border-box}body{background:#eee9de;color:#182f40;font:16px/1.5 system-ui;margin:0}main{margin:auto;max-width:1300px;display:grid;grid-template-columns:minmax(280px,400px) 1fr;gap:3vw;padding:24px}small{font-weight:700;letter-spacing:.12em;color:#8e3e21}h1,h2{font:normal 40px/1.08 Georgia;margin:12px 0}h2{font-size:23px}p{margin:10px 0}#sheet{max-height:94vh;display:block;max-width:100%;height:auto;width:100%;margin:auto}button{cursor:pointer;border:1px solid #a0a8a3;border-radius:5px;font:600 14px system-ui;color:inherit;background:none;padding:9px 11px;margin:0 5px 6px 0}button[aria-pressed=true],button:hover{color:white;background:#11384d}#strip{height:38px;border-radius:4px;margin-top:18px}label{display:block;font-weight:600;font-size:14px;margin:14px 0}input{width:100%;accent-color:#ad4027}output{float:right}#travel,.note{font-size:14px}hr{border:0;border-top:1px solid #c0bdad;margin:18px 0}figure{margin:0;align-self:start;position:sticky;top:16px}.note{color:#4e5d61}@media(max-width:760px){main{display:flex;flex-direction:column;padding:16px}figure{position:static;max-width:100%;width:100%}#sheet{max-height:72vh}h1{font-size:32px}}
</style>
<main><section><small>ONE BLOCK · ONE IMPRESSION</small><h1>TITLE_HERE</h1>
<div id="options"></div><h2 id="name"></h2><p id="desc"></p>
<div id="strip"></div><p id="travel"></p>
<div id="controls"><label>Blend center <output id="pct"></output><input type="range" id="at" min="12" max="88" value="42"></label>
<label>Blend span <output id="span"></output><input type="range" id="extent" min="8" max="98" value="45"></label>
<button id="axis">Turn the ink layout 90°</button></div>
<hr><button id="save">Download proof SVG</button><button id="reset">Reset</button>
<p class="note">The swatch follows the color change across the roller face. All percentages refer to the full sheet. The sliders illustrate placement and spread. A real roll will vary with mixing, roller width, stock and successive pulls. Use the separate black master for the block.</p></section>
<figure><svg id="sheet" xmlns="http://www.w3.org/2000/svg" preserveAspectRatio="xMidYMid meet"><defs><clipPath id="type">PATHS_HERE</clipPath><linearGradient id="ink" gradientUnits="userSpaceOnUse"></linearGradient></defs><rect width="100%" height="100%" fill="#faf4e6"/><rect width="100%" height="100%" fill="url(#ink)" clip-path="url(#type)"/></svg></figure></main>
<script>
const cfg=CONFIG_HERE,el=id=>document.getElementById(id),sheet=el('sheet'),ink=el('ink'),ns=sheet.namespaceURI;
sheet.setAttribute('viewBox','0 0 '+cfg.w+' '+cfg.h);
const modes=[
['One ink','Deep blue on warm paper','Establish the silhouette and counters with one consistent film before testing color.',['#12384e']],
['Depth','Ochre into deep water','Load gold ochre, muted green and deep teal side by side. Position the blend below the widest display line. Test that the lightest ink still carries small letters.',['#af6508','#c07b04','#507350','#11445a'],62,38],
['Band','A stripe across the hull','Place warm ochre between dark loads. Try the stripe across the largest words. Give it room to drift on either side.',['#12384e','#526645','#b16b06','#b16b06','#526645','#12384e'],46,47],
['Coast','A cool lateral blend','Place teal and deep blue side by side. Roll from top to bottom. The widest parts show the greatest range of color.',['#08736c','#164e64','#172e52'],50,76,true]];
if(cfg.divide!==null)modes.push(['Two zones','Separate the waves by hand','Ink the upper relief with ochre and the lower relief with deep blue using separate brayers. Work parallel to the clear channel. Verify actual brayer clearance on the block.',['#ae6800','#11384d']]);
let active=1,side=false;
function choose(i){
 active=i;const [label,title,desc,pal,center,spread,s]=modes[i]; side=!!s;
 el('name').textContent=title;el('desc').textContent=desc;
 el('at').value=center||50;el('extent').value=spread||46;
 el('controls').hidden=!center;
 Array.from(el('options').children).forEach((b,j)=>b.setAttribute('aria-pressed',i===j));paint()
}
function paint(){
 const at=+el('at').value,span=+el('extent').value,pal=modes[active][3],zones=active===4;
 const a=at-span/2,b=at+span/2;
 el('pct').textContent=at+'%';el('span').textContent=span+'%';
 let stops=pal.map((c,j)=>[j/Math.max(1,pal.length-1),c]);
 if(zones)stops=[[0,pal[0]],[cfg.divide,pal[0]],[cfg.divide,pal[1]],[1,pal[1]]];
 const start=zones?0:a/100,end=zones?1:b/100;
 for(const [k,v] of Object.entries({x1:side?cfg.w*start:0,y1:side?0:cfg.h*start,x2:side?cfg.w*end:0,y2:side?0:cfg.h*end}))ink.setAttribute(k,v);
 ink.replaceChildren();
 for(let [f,c] of stops){const t=document.createElementNS(ns,'stop');t.setAttribute('offset',f);t.setAttribute('stop-color',c);ink.append(t)}
 el('strip').style.background=pal.length===1?pal[0]:'linear-gradient(to right,'+stops.map(([f,c])=>c+' '+(100*(start+f*(end-start)))+'%').join(',')+')';
 el('travel').textContent=zones?'Two separate roller loads · clear channel at '+(cfg.divide*100).toFixed(1)+'% of page height':active===0?'One roller load · no preferred direction':side?'Color left to right · roll vertically ↕':'Color top to bottom · roll horizontally ↔';
}
modes.forEach((m,i)=>{const b=document.createElement('button');b.textContent=m[0];b.onclick=()=>choose(i);el('options').append(b)});
el('axis').onclick=()=>{side=!side;paint();el('desc').textContent=side===!!modes[active][6]?modes[active][2]:'The same roller load has turned a quarter turn. Check the new run direction and the available roller width.'};
el('reset').onclick=()=>choose(active);el('at').oninput=el('extent').oninput=paint;
el('save').onclick=()=>{const clone=sheet.cloneNode(true);clone.setAttribute('width',cfg.width);clone.setAttribute('height',cfg.height);const link=document.createElement('a');link.download=modes[active][0]+'-proof.svg';link.href=URL.createObjectURL(new Blob([new XMLSerializer().serializeToString(clone)],{type:'image/svg+xml'}));link.click();setTimeout(()=>URL.revokeObjectURL(link.href),1500)};
choose(1);
</script></html>"""
if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("master")
    p.add_argument("output")
    p.add_argument("--title", default="Ink on relief")
    p.add_argument(
        "--divide",
        type=float,
        help="Verified clear horizontal channel for separate brayers as a fraction of page height",
    )
    a = p.parse_args()
    if a.divide is not None and not 0 < a.divide < 1:
        p.error("Divide must be between 0 and 1")
    build(a.master, a.output, a.title, a.divide)
