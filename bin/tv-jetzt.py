#!/usr/bin/env python3
"""TV jetzt: Was läuft gerade auf den öffentlich-rechtlichen Sendern?

Lädt freie XMLTV-Programmdaten (max. alle 6 h), baut eine HTML-Seite
und öffnet sie im Browser. Kein Hintergrunddienst.
"""
import gzip, html, json, os, re, sys, time, urllib.request, webbrowser
import xml.etree.ElementTree as ET
from datetime import datetime, timezone, timedelta

URL = "https://epgshare01.online/epgshare01/epg_ripper_DE1.xml.gz"
CACHE = os.path.expanduser("~/.cache/tv-jetzt")
EPG = os.path.join(CACHE, "epg.xml.gz")
OUT = os.path.join(CACHE, "jetzt.html")
MAX_AGE = 6 * 3600

# (XMLTV-ID, Anzeigename, Name in den Hypnotix-Favoriten oder None) in Anzeigereihenfolge
SENDER = [
    ("Das.Erste.de", "Das Erste", "Das Erste"), ("ZDF.de", "ZDF", "ZDF"),
    ("3sat.de", "3sat", "3sat"), ("ARTE.de", "arte", "ARTE"), ("PHOENIX.de", "phoenix", "Phoenix"),
    ("ZDFneo.de", "ZDFneo", "ZDFneo"), ("ZDFinfo.de", "ZDFinfo", "ZDFinfo"), ("ONE.de", "ONE", "ONE"),
    ("tagesschau24.de", "tagesschau24", "Tagesschau24"), ("ARD.alpha.de", "ARD alpha", "ARD Alpha"),
    ("KIKA.de", "KiKA", None),
    ("BR.de", "BR", "BR Nord"), ("HR.de", "hr", "HR"), ("MDR.de", "MDR", "MDR Sachsen"),
    ("NDR.de", "NDR", "NDR Hamburg"), ("RBB.de", "rbb", "RBB Berlin"),
    ("SWR/SR.de", "SWR", "SWR Rheinland-Pfalz"), ("WDR.de", "WDR", "WDR"),
    ("SWR/SR.de", "SR", "SR"),  # epgshare01 führt SR nur zusammen mit SWR
]
FAVORITEN = os.path.expanduser("~/.cache/hypnotix/favorites/list")


def norm(name):
    return name.replace("Ⓖ", "").strip().casefold()


def auswahl():
    """Nur Sender, die in Hypnotix Favorit sind, in deren Reihenfolge.
    Ohne Favoritendatei: alle Sender aus SENDER."""
    try:
        with open(FAVORITEN, encoding="utf-8", errors="ignore") as f:
            favs = [m.group(1) for m in map(re.compile(r'tvg-name="([^"]*)"').search, f) if m]
    except OSError:
        return SENDER
    nach_name = {norm(s[2]): s for s in SENDER if s[2]}
    return [nach_name[norm(n)] for n in favs if norm(n) in nach_name]


def laden():
    os.makedirs(CACHE, exist_ok=True)
    if os.path.exists(EPG) and time.time() - os.path.getmtime(EPG) < MAX_AGE:
        return
    tmp = EPG + ".tmp"
    try:
        req = urllib.request.Request(URL, headers={"User-Agent": "tv-jetzt"})
        with urllib.request.urlopen(req, timeout=60) as r, open(tmp, "wb") as f:
            f.write(r.read())
        os.replace(tmp, EPG)
    except Exception as e:
        if not os.path.exists(EPG):
            sys.exit(f"Programmdaten konnten nicht geladen werden: {e}")
        print(f"Warnung: nutze alte Daten ({e})", file=sys.stderr)


def zeit(s):
    return int(datetime.strptime(s, "%Y%m%d%H%M%S %z").timestamp())


def lesen(sender):
    IDS = {s[0] for s in sender}
    jetzt = time.time()
    von, bis = jetzt - 6 * 3600, jetzt + 30 * 3600
    daten = {s: [] for s in IDS}
    with gzip.open(EPG) as f:
        for _, el in ET.iterparse(f):
            if el.tag != "programme":
                continue
            ch = el.get("channel")
            if ch in IDS:
                a, b = zeit(el.get("start")), zeit(el.get("stop"))
                if b > von and a < bis:
                    daten[ch].append({
                        "a": a, "b": b,
                        "t": el.findtext("title") or "",
                        "u": el.findtext("sub-title") or "",
                        "k": el.findtext("category") or "",
                        "d": (el.findtext("desc") or "").replace("\\n", "\n"),
                    })
            el.clear()
    for v in daten.values():
        v.sort(key=lambda p: p["a"])
    return [{"n": hyp or name, "h": hyp, "p": daten[sid]} for sid, name, hyp in sender]


SEITE = r"""<!DOCTYPE html>
<html lang="de"><head><meta charset="utf-8">
<title>TV jetzt – Öffentlich-Rechtliche</title>
<style>
:root{--bg:#16181d;--card:#20232a;--fg:#e8e8ea;--mut:#9a9ca3;--acc:#4f9cf9;--line:#2c3038}
@media (prefers-color-scheme:light){:root{--bg:#f3f4f6;--card:#fff;--fg:#1d1f23;--mut:#666a73;--acc:#1f6fd6;--line:#e2e4e8}}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--fg);font:15px/1.4 system-ui,sans-serif}
header{display:flex;align-items:baseline;gap:16px;padding:16px 24px 4px}
h1{font-size:20px;margin:0}
#uhr{color:var(--mut);font-variant-numeric:tabular-nums}
#tabs{display:flex;gap:6px;margin-left:auto}
#tabs button{background:var(--card);color:var(--fg);border:1px solid var(--line);border-radius:6px;padding:4px 10px;cursor:pointer;font:inherit}
#tabs button.on{background:var(--acc);color:#fff;border-color:var(--acc)}
main{display:grid;grid-template-columns:repeat(auto-fill,minmax(330px,1fr));gap:12px;padding:12px 24px 24px}
.k{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:12px 14px}
.s{font-weight:700;color:var(--acc);font-size:13px;text-transform:none;letter-spacing:.02em}
.s a{color:inherit;text-decoration:none}
.s a:hover{text-decoration:underline}
.j{margin-top:4px;cursor:pointer}
.j .t{font-size:17px;font-weight:600}
.u,.m{color:var(--mut);font-size:13px}
.bar{height:4px;background:var(--line);border-radius:2px;margin:8px 0 6px;overflow:hidden}
.bar i{display:block;height:100%;background:var(--acc)}
.d{display:none;white-space:pre-line;font-size:13px;color:var(--mut);margin-top:6px;max-height:220px;overflow:auto}
.j.open .d{display:block}
.n{border-top:1px solid var(--line);margin-top:8px;padding-top:6px;font-size:13px}
.n div{display:flex;gap:8px}
.n b{font-weight:500;font-variant-numeric:tabular-nums;color:var(--mut);min-width:42px}
footer{color:var(--mut);font-size:12px;padding:0 24px 16px}
</style></head><body>
<header><h1>Was läuft gerade?</h1><span id="uhr"></span>
<div id="tabs"><button data-o="0" class="on">Jetzt</button><button data-o="n">Danach</button><button data-o="20:15">20:15</button><button data-o="22:00">22:00</button></div></header>
<main id="m"></main>
<footer>Programmdaten: epgshare01 (XMLTV), Stand __STAND__ · Klick auf eine Sendung zeigt die Beschreibung, ▶ Sender öffnet ihn in Hypnotix</footer>
<script>
const D=__DATEN__;
let modus="0";const offen=new Set();
const hm=t=>new Date(t*1000).toLocaleTimeString("de-DE",{hour:"2-digit",minute:"2-digit"});
const kopf=s=>s.h?`<a href="hypnotix://${encodeURIComponent(s.h)}" title="In Hypnotix öffnen">▶ ${esc(s.n)}</a>`:esc(s.n);
const esc=s=>s.replace(/[&<>"]/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]));
function zeitpunkt(){
  if(modus==="0"||modus==="n")return Date.now()/1000;
  const [h,m]=modus.split(":").map(Number);const d=new Date();d.setHours(h,m,0,0);
  if(d.getTime()<Date.now()-3*3600e3)d.setDate(d.getDate()+1);
  return d.getTime()/1000+1;
}
function zeichnen(){
  const t=zeitpunkt(),jetzt=Date.now()/1000;
  document.getElementById("uhr").textContent=new Date().toLocaleString("de-DE",{weekday:"long",hour:"2-digit",minute:"2-digit"})+" Uhr";
  document.getElementById("m").innerHTML=D.map((s,si)=>{
    let i=s.p.findIndex(p=>p.a<=t&&p.b>t);
    if(modus==="n"&&i>=0)i=i+1<s.p.length?i+1:-1;
    if(i<0)return `<div class="k"><div class="s">${kopf(s)}</div><div class="u">keine Daten</div></div>`;
    const p=s.p[i],pct=Math.min(100,Math.max(0,(jetzt-p.a)/(p.b-p.a)*100));
    const rest=Math.round((p.b-jetzt)/60);
    const info=modus==="0"?`${hm(p.a)}–${hm(p.b)} · noch ${rest} Min.`:modus==="n"?`${hm(p.a)}–${hm(p.b)} · in ${Math.max(0,Math.round((p.a-jetzt)/60))} Min.`:`${hm(p.a)}–${hm(p.b)}`;
    const nx=s.p.slice(i+1,i+4).map(q=>`<div><b>${hm(q.a)}</b><span>${esc(q.t)}</span></div>`).join("");
    const key=si+":"+p.a;
    return `<div class="k"><div class="s">${kopf(s)}</div>
      <div class="j${offen.has(key)?" open":""}" data-k="${key}"><div class="t">${esc(p.t)}</div>
      ${p.u?`<div class="u">${esc(p.u)}</div>`:""}
      ${modus==="0"?`<div class="bar"><i style="width:${pct}%"></i></div>`:""}
      <div class="m">${info}${p.k?" · "+esc(p.k):""}</div>
      ${p.d?`<div class="d">${esc(p.d)}</div>`:""}</div>
      <div class="n">${nx}</div></div>`;
  }).join("");
}
document.getElementById("m").addEventListener("click",e=>{
  const j=e.target.closest(".j");if(!j)return;
  offen.has(j.dataset.k)?offen.delete(j.dataset.k):offen.add(j.dataset.k);j.classList.toggle("open");
});
document.getElementById("tabs").addEventListener("click",e=>{
  const b=e.target.closest("button");if(!b)return;modus=b.dataset.o;
  document.querySelectorAll("#tabs button").forEach(x=>x.classList.toggle("on",x===b));zeichnen();
});
zeichnen();setInterval(zeichnen,30000);
</script></body></html>"""


def main():
    laden()
    daten = lesen(auswahl())
    stand = datetime.fromtimestamp(os.path.getmtime(EPG)).strftime("%d.%m. %H:%M")
    seite = (SEITE.replace("__DATEN__", json.dumps(daten, ensure_ascii=False).replace("</", "<\\/"))
                  .replace("__STAND__", stand))
    with open(OUT, "w", encoding="utf-8") as f:
        f.write(seite)
    if "--nur-erzeugen" not in sys.argv:
        webbrowser.open("file://" + OUT)


if __name__ == "__main__":
    main()
