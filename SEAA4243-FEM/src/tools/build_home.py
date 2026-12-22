"""Course home: the six parts, the Explorers with their Python code, progress export/import."""
from sitelib import *
import sitelib

MAN = code_manifest()

# the screen guide of the course home: the areas only, no symbols list
HOME_GUIDE = SCREEN_GUIDE[:SCREEN_GUIDE.index("  <h3>")] + SCREEN_GUIDE[SCREEN_GUIDE.index('  <div class="sgfoot">'):]
HOME_REGIONS = [
    [".crumbs", "Where you are", "Di mana anda berada", "The way back to For My Students and My Lectures.", "Jalan kembali ke For My Students dan My Lectures."],
    ["#hcontact", "Your lecturer", "Pensyarah anda", "Questions about the course go to this email.", "Soalan tentang kursus dihantar ke e-mel ini."],
    [".prefs", "Settings", "Tetapan", "Language (BM/EN), light or dark theme, text size (AA: four sizes in turn), a QR code that opens this page on a phone, and this guide. The choice is kept for every page of the course.", "Bahasa (BM/EN), tema cerah atau gelap, saiz teks (AA: empat saiz bergilir), kod QR untuk membuka halaman ini di telefon, dan panduan ini. Pilihan disimpan untuk setiap halaman kursus."],
    ["#homehead", "Continue", "Sambung", "Your overall progress, and a button to the part you used last.", "Kemajuan keseluruhan anda, dan butang ke bahagian yang terakhir anda gunakan."],
    ["#parts", "Parts", "Bahagian", "One card per part, grouped by topic, with its progress. Parts not yet released are marked coming.", "Satu kad bagi setiap bahagian, dikumpulkan mengikut topik, dengan kemajuannya. Bahagian yang belum dikeluarkan ditanda akan datang."],
    ["#byhand", "Worked solutions by hand", "Penyelesaian by hand", "The worked examples, short questions and practice problems of the companion book, as calculation sheets.", "Worked example, soalan pendek dan practice problem dalam buku pendamping, sebagai helaian pengiraan."],
    ["#explorers", "Explorers and Python code", "Explorer dan kod Python", "The interactive labs used in class, each with the Python code that solves the same problems.", "Makmal interaktif yang digunakan dalam kelas, setiap satu dengan kod Python yang menyelesaikan masalah yang sama."],
    ["#myink", "My notebook", "Buku Nota Saya", "The slides you wrote on with “✎ My ink”, part by part; each link opens the first of them.", "Slide yang anda conteng dengan “✎ Conteng saya”, mengikut bahagian; setiap pautan membuka slide pertama daripadanya."],
    ["#progress", "Your progress", "Kemajuan anda", "Export your progress to a file, import it on another device, or erase it.", "Export kemajuan anda ke fail, import pada peranti lain, atau padamkannya."],
    ["footer.foot", "Credits and licence", "Kredit dan lesen", "Who made the pages and what you may reuse.", "Siapa yang menghasilkan halaman ini dan apa yang boleh digunakan semula."],
]


def card(n, slug, topic, part, desc, built):
    tag = "a" if built else "div"; href = f' href="{slug}/index.html"' if built else ""
    return (f'<{tag} class="partcard{"" if built else " soon"}"{href} data-part="{n}"><span class="k">{topic} · {part}</span><b>{topic} — {part.split(" of ")[0].split(" ·")[0]}</b><span class="d">{B(*desc)}</span>'
            + (f'<div class="pb"><i style="width:0"></i></div><span class="pp"><span class="pct">0 %</span> · <span class="last"></span></span><span class="go">{B("Open", "Buka")} →</span>' if built
               else f'<span class="pp">{B("coming", "akan datang")}</span>') + f'</{tag}>')


def excard(k, name, desc, where, pack):
    p = MAN[pack]
    return (f'<div class="partcard excard"><span class="k">Explorer · {B(*where)}</span><b>{name}</b><span class="d">{B(*desc)}</span>'
            f'<div class="cardacts"><a class="btn" href="labs/{k}.html">{B("Open", "Buka")}</a>'
            f'{zip_btn(pack, "code/", "Python code", "Kod Python", "btn ghost")}<span class="savemsg" aria-live="polite"></span></div>'
            f'<span class="pp">{", ".join(p["files"])} · .zip · {kb(p["bytes"])}</span></div>')


groups = {}
for p in COURSE_PARTS: groups.setdefault(p[2], []).append(p)
# two halves of the course: the 1D parts (slugs 1d-…, Weeks 1-7) and the 2D parts (Weeks 9-15)
HALF = {True: ("One-dimensional problems · Weeks 1–7", "Masalah satu dimensi · Minggu 1–7", "Bar, beam, truss, frame, buckling and vibration (text: Mohd Yassin et al., MSNM 2018).", "Bar, beam, truss, frame, buckling dan vibration (teks: Mohd Yassin et al., MSNM 2018)."),
        False: ("Two-dimensional problems · Weeks 9–15", "Masalah dua dimensi · Minggu 9–15", "Heat transfer and plane stress, then ANSYS (text: Mohd Yassin et al., MSNM 2020).", "Heat transfer dan plane stress, kemudian ANSYS (teks: Mohd Yassin et al., MSNM 2020).")}
cards, seen = "", set()
for t, ps in groups.items():
    one = ps[0][1].startswith("1d-")
    if one not in seen:
        seen.add(one); h = HALF[one]
        cards += f'<h2 class="half" style="font-size:20px;margin:26px 0 2px">{B(h[0], h[1])}</h2><p class="lead" style="margin:0 0 4px">{B(h[2], h[3])}</p>'
    cards += f'<div class="topic">{t}</div><div class="parts">' + "".join(card(*p) for p in ps) + '</div>'

labs = "".join(excard(*e) for e in EXPLORERS)


# the optional, layered Explorers around each part's core one (PART["more_labs"] of its content file; src/EXPLORER_PLAN.md):
# one row per part, three small cards; the count "done/total" is this browser's own record of each Explorer
import importlib, re
LEVEL = {1: "1 · Foundation", 2: "2 · Derivation", 3: "3 · Beyond the text"}


def more_rows():
    rows = ""
    for n, slug, topic, part, *_ in COURSE_PARTS:
        try: more = importlib.import_module(f"content_p{n}").PART.get("more_labs", [])
        except ModuleNotFoundError: more = []
        if not more: continue
        cs = ""
        for x in more:
            ntask = len(re.findall(r'<li data-ms="', (HERE.parent / "mj" / "labs" / "out" / f'{x["id"]}.html').read_text()))
            cs += (f'<a class="xhc" href="labs/{x["id"]}.html" data-xlab="{x["id"]}" data-n="{ntask}"><span class="xlv l{x["level"]}">{LEVEL[x["level"]]}</span><b>{x["name"]}</b>'
                   f'<span class="xm">~{x["min"]} min · {B("Notes", "Nota")} {x["secs"]} · <span class="xn">0/{ntask}</span></span></a>')
        rows += f'<div class="xhrow"><a class="xhw" href="{slug}/index.html#lab">{topic} · {part.split(" ·")[0]}</a><div class="xhl">{cs}</div></div>'
    return rows


MORE_ROWS = more_rows()
MORE_LEAD = B("Around the core Explorer of each week there are three more, for your own time outside class. <b>1 · Foundation</b> if a section of the notes went too fast: one idea, one thing to drag. <b>2 · Derivation</b> to see where every term of the derivation comes from. <b>3 · Beyond the text</b> for questions the text does not ask. They are optional and do not change your progress; each keeps its own ticks.",
              "Di sekeliling Explorer teras setiap minggu ada tiga lagi, untuk masa anda sendiri di luar kelas. <b>1 · Foundation</b> jika satu seksyen nota terasa terlalu laju: satu idea, satu benda untuk diseret. <b>2 · Derivation</b> untuk melihat dari mana datangnya setiap term dalam derivation. <b>3 · Beyond the text</b> untuk soalan yang tidak ditanya oleh teks. Semuanya pilihan dan tidak mengubah kemajuan anda; setiap satu menyimpan tandanya sendiri.")
more_block = "" if not MORE_ROWS else (
    '\n  <div class="topic" id="xmore" style="margin-top:22px">' + B("Optional Explorers, in three layers", "Explorer pilihan, dalam tiga lapisan") + '</div>'
    '\n  <p class="lead" style="margin:0 0 6px">' + MORE_LEAD + '</p>'
    '\n  <div class="xhome">' + MORE_ROWS + '</div>')
allp = MAN["all"]

body = f'''
<div class="wrap">
<header class="top" id="hdr">
  <div class="hrow">
    {crumbs("", None)}
    {CONTACT}
  </div>
  <div class="hmain">
    <div class="htitle">
      {KICKER}
      {fold_h1("Finite Element Method")}
      <p class="sub" id="hsub">{B("One-dimensional elements in the first half (bar, beam, truss, frame, buckling, vibration), two-dimensional problems in the second (heat transfer, plane stress, then ANSYS). Each part has notes, slides, worked examples in answer-scheme form, exercises and an interactive Explorer.", "Element satu dimensi pada separuh pertama (bar, beam, truss, frame, buckling, vibration), masalah dua dimensi pada separuh kedua (heat transfer, plane stress, kemudian ANSYS). Setiap bahagian ada nota, slides, worked example dalam bentuk skema jawapan, latihan dan Explorer interaktif.")}</p>
    </div>
    <div class="tools">{PREFS_BTNS.format(info=INFO_BTN)}</div>
  </div>
</header>
{HOME_GUIDE}
<main>
  <div class="vhead" style="margin-top:12px" id="homehead"><div class="vtxt"><h2>{B("Course home", "Laman kursus")}</h2>
    <p class="todo"><b>{B("What to do", "Apa perlu dibuat")}</b> {B("Open a part and start from its Start tab; every part page has a ⌂ button that brings you back here. Continue opens the part you used last.", "Buka satu bahagian dan mula dari tab Mula; setiap halaman bahagian ada butang ⌂ untuk kembali ke sini. Sambung membuka bahagian yang terakhir anda gunakan.")}</p>
    <p class="counts"><span class="cl">{B("Progress:", "Kemajuan:")}</span> <b id="overall">0 %</b> {B("overall: the mean over the parts that are available.", "keseluruhan: purata bahagian yang tersedia.")}</p></div>
    <a class="btn" id="contbtn" href="1d-01-bar-1/index.html">{B("Continue", "Sambung")} →</a></div>
  <div id="parts">{cards}</div>
  <div id="byhand"><div class="topic">{B("Worked solutions by hand", "Penyelesaian by hand")}</div>
  <p class="lead" style="margin:0 0 10px">{B("For the tests and the final examination: every worked example, short question and practice problem of the companion book, set as a calculation sheet with its working step by step. It works on a phone, and Try first checks your own numbers before it shows the book's.", "Untuk ujian dan peperiksaan akhir: setiap worked example, soalan pendek dan practice problem dalam buku pendamping, disusun sebagai helaian pengiraan dengan jalan kerja langkah demi langkah. Ia berfungsi pada telefon, dan Cuba dulu menyemak nombor anda sendiri sebelum memaparkan nombor buku.")}</p>
  <div class="parts"><div class="partcard excard"><span class="k">{B("Book · Chapters 1–10", "Buku · Bab 1–10")}</span><b>FEM by Hand: Worked Solutions</b><span class="d">{B("From <i>Finite Element Method: Solving Problems by Hand, Step by Step</i> (Ahmad Razin Zainal Abidin, Yip Bao Fang, Airil Yasreen Mohd Yassin), shown with the authors’ consent for the students of this course.", "Daripada <i>Finite Element Method: Solving Problems by Hand, Step by Step</i> (Ahmad Razin Zainal Abidin, Yip Bao Fang, Airil Yasreen Mohd Yassin), dipaparkan dengan izin pengarang untuk pelajar kursus ini.")}</span>
  <div class="cardacts"><a class="btn" href="by-hand/index.html">{B("Open", "Buka")}</a></div></div></div></div>
  <div id="explorers"><div class="topic">{B("Explorers and Python code", "Explorer dan kod Python")}</div>
  <p class="lead" style="margin:0 0 10px">{B("Each Explorer runs in the browser, on a phone too. The Python code solves the same problems in the same notation: use it to check hand calculations, and for assignments and projects.", "Setiap Explorer berjalan dalam pelayar, termasuk telefon. Kod Python menyelesaikan masalah yang sama dengan notasi yang sama: guna untuk menyemak pengiraan tangan, dan untuk assignment serta projek.")}</p>
  <div class="parts">{labs}</div>
  <div class="recbar" style="margin-top:12px">{zip_btn("all", "code/", "All Python code in one zip (" + kb(allp["bytes"]) + ")", "Semua kod Python dalam satu zip (" + kb(allp["bytes"]) + ")", "btn ghost")}<span class="savemsg" aria-live="polite"></span></div>{more_block}</div>
  <div id="myink"><div class="topic">{B("My notebook", "Buku Nota Saya")}</div>
  <div class="card">
    <p class="lead">{B("On the Slides tab of Heat Transfer Parts 1–2 (for now), “✎ My ink” lets you write on the slides as you used to on the PDF; the ink is kept, slide by slide, in this browser. “My notebook” under the slide shows the slides you wrote on, ready to print or save as a PDF for revision.", "Pada tab Slides bagi Heat Transfer Bahagian 1–2 (buat masa ini), “✎ Conteng saya” membolehkan anda menconteng atas slide seperti atas PDF dahulu; conteng itu disimpan, slide demi slide, dalam pelayar ini. “Buku Nota Saya” di bawah slide memaparkan slide yang anda conteng, sedia untuk dicetak atau disimpan sebagai PDF untuk ulang kaji.")}</p>
    <p class="lead" style="margin:6px 0 0" id="ikhome"></p>
  </div></div>
  <div id="progress"><div class="topic">{B("Your progress", "Kemajuan anda")}</div>
  <div class="card">
    <p class="lead">{B("Progress is kept in this browser only. Export it to a file to move it to another device or to keep a copy; import that file on the other device. It is your own record, not a gradebook.", "Kemajuan disimpan dalam pelayar ini sahaja. Export ke fail untuk memindahkannya ke peranti lain atau menyimpan salinan; import fail itu pada peranti lain. Ia rekod anda sendiri, bukan buku gred.")}</p>
    <div class="recbar"><button class="btn ghost" id="expbtn" type="button"><span class="dl" aria-hidden="true">⤓</span> {B("Export progress (JSON)", "Export kemajuan (JSON)")}</button><button class="btn ghost" id="impbtn" type="button">{B("Import progress…", "Import kemajuan…")}</button><input id="impfile" type="file" accept="application/json,.json" hidden><span class="savemsg" id="impmsg" aria-live="polite"></span></div>
    <p class="lead" style="margin:10px 0 0"><button class="linkbtn" id="resetall" type="button">{B("Erase all progress", "Padam semua kemajuan")}</button> {B("(your ink on the slides is kept)", "(conteng anda atas slide dikekalkan)")}</p>
  </div></div>
  <div class="topic">{B("Text and sources", "Teks dan sumber")}</div>
  <div class="card"><p class="lead" style="margin:0">{B("Texts: Mohd Yassin et al., <i>Finite Element Formulations for Statics and Dynamics of Plane Structures (with Matlab)</i>, MSNM 2018 (Weeks 1–7), and <i>Two-Dimensional Finite Element Formulations for Heat, Solids and Fluids (with Matlab)</i>, MSNM 2020 (Weeks 9–15). Third-party images are credited where they appear (MIT, BSD, LGPL and CC BY licences). Python code: MIT licence.", "Teks: Mohd Yassin et al., <i>Finite Element Formulations for Statics and Dynamics of Plane Structures (with Matlab)</i>, MSNM 2018 (Minggu 1–7), dan <i>Two-Dimensional Finite Element Formulations for Heat, Solids and Fluids (with Matlab)</i>, MSNM 2020 (Minggu 9–15). Imej pihak ketiga dikreditkan di tempat ia muncul (lesen MIT, BSD, LGPL dan CC BY). Kod Python: lesen MIT.")}</p></div>
</main>
<footer class="foot"><p class="lect"><img class="fava" data-avsrc="head" alt="" width="40" height="40" decoding="async">{B("Lecturer: Assoc. Prof. Ts. Dr. Ahmad Razin Zainal Abidin · arazin@utm.my", "Pensyarah: Prof. Madya Ts. Dr. Ahmad Razin Zainal Abidin · arazin@utm.my")}</p>
{copyright_line()}</footer>
</div>
'''
script = r'''
<script>
(function(){
  var $=function(s){return document.querySelector(s);}, $$=function(s){return Array.prototype.slice.call(document.querySelectorAll(s));};
  var API=window.COURSE_API||{}, bi=API.bi||function(e){return e;};
  function ld(k){try{var v=localStorage.getItem(k);return v?JSON.parse(v):null;}catch(e){return null;}}
  var lang=function(){return document.documentElement.getAttribute("data-lang")==="ms";};
  function paint(){
    var sum=0,n=0,latest=null;
    $$(".partcard[data-part] .pb").forEach(function(pb){var card=pb.closest(".partcard"),p=card.getAttribute("data-part"),st=ld("seaa4243-p"+p+"-v1");
      var pct=st&&st.pct?st.pct:0; pb.firstElementChild.style.width=pct+"%"; card.querySelector(".pct").textContent=pct+" %";
      card.querySelector(".last").textContent=st&&st.last?(lang()?"dibuka ":"opened ")+new Date(st.last).toLocaleDateString(undefined,{day:"numeric",month:"short"}):(lang()?"belum dibuka":"not opened yet");
      sum+=pct;n++; if(st&&st.last&&(!latest||st.last>latest.t))latest={t:st.last,href:card.getAttribute("href")};});
    $("#overall").textContent=(n?Math.round(sum/n):0)+" %"; if(latest)$("#contbtn").setAttribute("href",latest.href);
  }
  /* the optional Explorers: tasks done in this browser, from each Explorer's own record */
  function xpaint(){ $$(".xhc[data-xlab]").forEach(function(a){var rec=ld("seaa4243-lab-"+a.getAttribute("data-xlab"))||{},n=Object.keys(rec).filter(function(k){return rec[k];}).length,m=+a.getAttribute("data-n");
    n=Math.min(n,m); a.querySelector(".xn").textContent=n+"/"+m+(n>=m&&m?" ✓":""); a.classList.toggle("xdone",n>=m&&m>0);}); }
  xpaint(); window.addEventListener("focus",xpaint);
  paint(); window.addEventListener("focus",paint); var lb=$("#btn-lang"); if(lb)lb.addEventListener("click",function(){setTimeout(paint,0);});
  $("#expbtn").addEventListener("click",function(){var o={};try{for(var i=0;i<localStorage.length;i++){var k=localStorage.key(i);if(k&&k.indexOf("seaa4243-")===0){try{o[k]=JSON.parse(localStorage.getItem(k));}catch(e){}}}}catch(e){}
    var blob=new Blob([JSON.stringify({exported:new Date().toISOString(),course:"SEAA4243",data:o},null,1)],{type:"application/json"});
    var sp=API.saveFile(blob,"seaa4243-progress-"+new Date().toISOString().slice(0,10)+".json",$("#impmsg"),this);
    /* the file carries the slide ink too: once it is saved, My notebook counts it as a backup */
    if(o["seaa4243-slideink-v1"]&&window.RZInk&&sp&&sp.then)sp.then(function(){var en=document.querySelector("#impmsg .en");if(en&&/^(Saved|Download started)/.test(en.textContent))RZInk.markBackup();},function(){});});
  $("#impbtn").addEventListener("click",function(){$("#impfile").click();});
  $("#impfile").addEventListener("change",function(){var f=this.files[0];this.value="";if(!f)return;var r=new FileReader();r.onload=function(){try{var j=JSON.parse(r.result);
    /* an ink backup file from My notebook: merged slide by slide, as the notebook's own import does */
    if(j&&window.RZInk&&(j.format==="rz-slideink"||(j.s&&typeof j.s==="object"))){var nd=RZInk.dataOfFile(j);if(!nd)throw 0;var m=RZInk.merge(nd);
      $("#impmsg").innerHTML=m.ok?bi("Slide ink imported: "+m.added+" new, "+m.updated+" updated, "+m.same+" already up to date.","Conteng slide diimport: "+m.added+" baharu, "+m.updated+" dikemas kini, "+m.same+" sudah terkini."):bi("Not imported: this browser's storage is full or blocked.","Tidak diimport: storan pelayar ini penuh atau disekat.");return;}
    var d=j.data||j,n=0;Object.keys(d).forEach(function(k){if(k.indexOf("seaa4243-")!==0)return;if(k==="seaa4243-slideink-v1"&&window.RZInk){if(RZInk.merge(d[k]).ok)n++;return;}localStorage.setItem(k,JSON.stringify(d[k]));n++;});
    $("#impmsg").innerHTML=n?bi("Imported: "+n+" records.","Diimport: "+n+" rekod."):bi("Nothing to import from this file.","Tiada apa-apa untuk diimport daripada fail ini.");paint();}catch(e){$("#impmsg").innerHTML=bi("Not a valid progress file.","Bukan fail kemajuan yang sah.");}};r.readAsText(f);});
  var armed=false,rb=$("#resetall"),RB=rb.innerHTML;rb.addEventListener("click",function(){if(!armed){armed=true;rb.innerHTML=bi("Tap again to erase all progress","Tekan sekali lagi untuk memadam semua kemajuan");setTimeout(function(){armed=false;rb.innerHTML=RB;},4000);return;}
    var ks=[];try{for(var i=0;i<localStorage.length;i++){var k=localStorage.key(i);if(k&&k.indexOf("seaa4243-")===0&&k!=="seaa4243-prefs"&&k.indexOf("seaa4243-slideink-")!==0)ks.push(k);}ks.forEach(function(k){localStorage.removeItem(k);});}catch(e){}armed=false;rb.innerHTML=RB;paint();});
})();
</script>'''
cfg = {"title": "SEAA 4243 Finite Element Method", "description": "Course home: one-dimensional elements (bar, beam, truss, frame, buckling, vibration) and two-dimensional problems (heat transfer, plane stress) by finite elements, with notes, slides, exercises, Explorers and Python code.",
       "course": {"part": 0, "prefix": "seaa4243", "key": "seaa4243-home-v1", "prefs": "seaa4243-prefs", "lang": "en", "avatarBase": "shared/avatar/", "regions": HOME_REGIONS,
                  "slideink": {"mode": "home", "parts": slideink_parts()}}}
(SITE / "index.html").write_text(page(cfg, body, script_extra=script))
print("home written")
