"""My notebook (Buku Nota Saya): the student's own notes for the whole course, in course order.

A prototype at the lecturer's request (30 Nov 2026). The page is a shell: shared/mynotes.js (mode "page") reads the
notes from this browser's localStorage and renders them in #mnbook, with search, the ★/? filters, the backup file
and print. Nothing in the page depends on the notes, so it is the same file for every student.
"""
from sitelib import *

GUIDE = SCREEN_GUIDE[:SCREEN_GUIDE.index("  <h3>")] + SCREEN_GUIDE[SCREEN_GUIDE.index('  <div class="sgfoot">'):]
REGIONS_NB = [
    [".crumbs", "Where you are", "Di mana anda berada", "The way back to the SEAA 4243 course home.", "Jalan kembali ke laman kursus SEAA 4243."],
    [".prefs", "Settings", "Tetapan", "Language (BM/EN), light or dark theme, text size, and this guide. The choice is kept for every page of the course.", "Bahasa (BM/EN), tema cerah atau gelap, saiz teks, dan panduan ini. Pilihan disimpan untuk setiap halaman kursus."],
    [".mn-tools", "Search and filters", "Carian dan penapis", "Search the text of your notes, or show only the notes marked ★ Important or ? Not clear yet.", "Cari dalam teks nota anda, atau papar hanya nota bertanda ★ Penting atau ? Belum faham."],
    [".mn-acts", "Backup and print", "Backup dan cetak", "Save a backup file of your notes, import one (from another device or after the browser was cleared), or print the notebook or save it as a PDF.", "Simpan fail backup nota anda, import fail itu (dari peranti lain atau selepas pelayar dikosongkan), atau cetak buku nota ini atau simpan sebagai PDF."],
    ["#mnbook", "Your notes", "Nota anda", "One card per note, grouped by part, in course order. “Open there” goes back to the section, example or slide where you wrote it.", "Satu kad bagi setiap nota, dikumpulkan mengikut bahagian, mengikut susunan kursus. “Buka di sana” kembali ke seksyen, contoh atau slide tempat anda menulisnya."],
    ["footer.foot", "Credits and licence", "Kredit dan lesen", "Who made the pages and what you may reuse.", "Siapa yang menghasilkan halaman ini dan apa yang boleh digunakan semula."],
]

body = f'''
<div class="wrap">
<header class="top" id="hdr">
  <div class="hrow">
    {crumbs("index.html", B("My notebook", "Buku Nota Saya"))}
    {CONTACT}
  </div>
  <div class="hmain">
    <div class="htitle">
      {KICKER}
      {fold_h1(B("My notebook", "Buku Nota Saya"))}
      <p class="sub" id="hsub">{B("Your own notes for this course, in course order: what you wrote beside the notes sections, the worked examples and the slides. Use it for revision, print it, or save it as a PDF.", "Nota anda sendiri untuk kursus ini, mengikut susunan kursus: apa yang anda tulis di tepi seksyen nota, contoh dan slide. Guna untuk ulang kaji, cetak, atau simpan sebagai PDF.")}</p>
    </div>
    <div class="tools">{PREFS_BTNS.format(info=INFO_BTN)}</div>
  </div>
</header>
{GUIDE}
<main>
  <div class="vhead" style="margin-top:12px"><div class="vtxt"><h2>{B("All my notes", "Semua nota saya")}</h2>
    <p class="todo"><b>{B("What to do", "Apa perlu dibuat")}</b> {B("Write a note in a part with “+ My note”; it appears here. Before a test or the final examination, filter by ? Not clear yet to see what to ask in class, and by ★ Important to revise.", "Tulis nota dalam satu bahagian dengan “+ Nota saya”; ia akan muncul di sini. Sebelum ujian atau peperiksaan akhir, tapis mengikut ? Belum faham untuk melihat apa yang perlu ditanya dalam kelas, dan mengikut ★ Penting untuk ulang kaji.")}</p></div>
    <a class="btn ghost" href="index.html">⌂ {B("Course home", "Laman kursus")}</a></div>
  <div class="card" id="mnbook"><p class="lead">{B("Your notes appear here when JavaScript is on.", "Nota anda dipaparkan di sini apabila JavaScript dihidupkan.")}</p></div>
</main>
<footer class="foot"><p class="lect"><img class="fava" data-avsrc="head" alt="" width="40" height="40" decoding="async">{B("Lecturer: Assoc. Prof. Ts. Dr. Ahmad Razin Zainal Abidin · arazin@utm.my", "Pensyarah: Prof. Madya Ts. Dr. Ahmad Razin Zainal Abidin · arazin@utm.my")}</p>
{copyright_line()}</footer>
</div>
'''
cfg = {"title": "SEAA 4243 · My notebook", "description": "My own notes for SEAA 4243, gathered in course order, kept in this browser.",
       "course": {"part": 0, "prefix": "seaa4243", "key": "seaa4243-notebook-v1", "prefs": "seaa4243-prefs", "lang": "en", "avatarBase": "shared/avatar/",
                  "regions": REGIONS_NB, "mynotes": {"root": "", "mode": "page"}}}
html_out = page(cfg, body)
(SITE / "notebook.html").write_text(html_out)
print("notebook.html written:", len(html_out) // 1024, "KB")
