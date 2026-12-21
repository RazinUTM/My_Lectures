# SEAA 4333 — Bahasa Melayu glossary

The Malay text of the Unit pages, the exercises, the Labs and the course home follows one rule, stated in the README:
explanations are in Malay, technical terms stay in English. This file records how that rule is applied, so a later edit
does not decide the grey zone again. Audit of 19 Nov 2026: 929 changes in the sources, listed by kind in `DECISIONS.md`.

## Technical terms kept in English (Tier 2)

A term stays in English when it would appear as it is in an English textbook or in EC2. A multi-word term stays whole
(*shear reinforcement*, not *tetulang shear*). No Malay gloss in brackets after an English term, and no English gloss
after a Malay word.

| English, as written in the Malay text | Malay form it replaced | Note |
| --- | --- | --- |
| shear, shear force, shear reinforcement, shear resistance, shear section, vertical shear | ricih, daya ricih, tetulang ricih, rintangan ricih, section ricih, ricih menegak | |
| bending, bending section, deflected shape, flexibility | lenturan, section lenturan, bentuk lenturan, kelenturan | the verbs *melentur*, *melenturkan*, *dilenturkan* stay |
| compression; compression bar, face, zone; axial compression | mampatan; bar, muka, zon mampatan; mampatan paksi | *termampat*, *mudah mampat* stay |
| tension; tension bar, face, side, steel | tegangan; bar, muka, sisi tegangan; keluli tegangan | the adjective *tegang* stays (*muka atas tegang*) |
| reinforcement, reinforced concrete, precast, prestressed | tetulang, konkrit bertetulang, pratuang, prategasan | |
| section, critical section, beam section | keratan, keratan kritikal, keratan beam | |
| member, bracing member, member stiffness | anggota, anggota bracing, kekukuhan anggota | |
| support, simply supported, simple (end, support) | sokongan, disokong mudah, mudah | *disokong oleh* (a verb) stays |
| continuous, discontinuous, continuity | selanjar, tak selanjar, keselanjaran | |
| steel, tie steel, minimum steel | keluli | |
| bearing, bearing failure, bearing area | galas, kegagalan galas, luas galas | |
| stress, stress ratio, punching stress, stressed zone | tegasan, nisbah tegasan, tegasan punching, zon bertegasan | |
| stiffness, relative stiffness | kekukuhan, kekukuhan relatif | |
| action, lateral action, vertical action, leading action, variable action, characteristic action, action effect, line of action | tindakan … | the EC term |
| load, axial load, lateral load, imposed load, load test, safe load, axial force | beban …, daya paksi | *terlebih beban* (overloaded) stays |
| characteristic value, characteristic load, characteristic thrust | nilai ciri, load ciri, thrust ciri | |
| design value, design force, design factor, design wind force | nilai rekabentuk, daya rekabentuk … | *reka bentuk*, *direka bentuk* (DBP spelling) stay for the activity and the verb |
| detailing, cracking, crack width, crack spacing, crack control, cracked concrete | perincian, retak, lebar retak, jarak retak, kawalan retak, konkrit retak | *retak* as a verb stays (*konkrit retak di tempat ia diregangkan*) |
| slender, slenderness, slenderness ratio | langsing, kelangsingan, nisbah kelangsingan | |
| cantilever, cantilever slab | julur, slab julur | |
| beam | rasuk | |
| static deflection, differential settlement, shrinkage, passive pressure | pesongan statik, enapan berbeza, pengecutan, tekanan pasif | |
| reversal, favourable, unfavourable | berbalik (reversal), membantu (favourable), memudaratkan | glosses removed |

## Everyday Malay words kept (Tier 1 and decided grey zone)

| Malay | English | Why it stays |
| --- | --- | --- |
| paksi | axis (*paksi z*, *kedua-dua paksi*) | school mathematics word; *axial* is English |
| tanah, tekanan, tekanan tanah | soil, pressure | everyday; English inside fixed terms (*bearing pressure*, *earth pressure coefficient*, *peak velocity pressure*, *passive pressure*) |
| konkrit | concrete | DBP loanword; English inside fixed terms (*plain concrete*, *concrete cover*) |
| tapak | the base of a footing | everyday; *footing* and *base* are also used |
| lapisan, lebar, tebal, ketebalan, putaran, kekuatan, kestabilan | layer, width, thick, thickness, rotation, strength, stability | everyday; *shear strength* is English |
| melentur, bergoyang, terbalik, menggelongsor, mendap, retak, disokong oleh | bend, sway, overturn, slide, settle, crack, supported by | everyday verbs; the nouns of design checks are English (*overturning*, *sliding*, *sway frame*) |

## Spelling and form

- DBP spelling: *reka bentuk*, *direka bentuk*; *tidak* in full (*tidak linear*), never *tak*.
- An English word takes Malay affixes with a hyphen: *shear-nya*, *bar-nya*, *di-design*, *di-anchor*, *meng-anchor*.
- Register: *anda* for the student and *saya* for Dr RJ, *kita* for a step done together; never *awak*, *kamu*, *engkau*;
  no clipped forms (*je*, *ni*, *tu*, *tak*, *nak*, *dah*).

## Calc sheets of the Examples view (13 Dec 2026)

The fixed words of a calc sheet (`shared/calcsheet.py`), so that every Unit that takes the format reads alike:

| English | Malay | Note |
| --- | --- | --- |
| Ref. · Output | Ref. · Output | column heads, as in the workbook; *Calculations* is *Pengiraan* |
| calc sheet (in running text) | helaian pengiraan reka bentuk | |
| Given data · given | Data yang diberi · diberi | |
| where | dengan | before the values a line uses; not *di mana* |
| Why | Mengapa | the chrome is formal: not *kenapa* |
| step 2.1 | langkah 2.1 | the Show-step button already says *langkah* |
| Limit reached. Use … · Limit not reached. Keep … | Had dicapai. Guna … · Had tidak dicapai. Kekalkan … | *had* is everyday Malay, so *hadnya*, without a hyphen |
| governs | menentukan | *End moment menentukan*, as in the notes |
| Summary · Verdict | Ringkasan · Keputusan | |

## Sub-tabs (14 Dec 2026)

| English | Malay | Note |
| --- | --- | --- |
| All | Semua | the button that shows the whole tab |
| Previous section · Next section | Seksyen sebelumnya · Seksyen seterusnya | with its noun, *sebelumnya* (the Unit navigation at the foot of the page has the bare label *Sebelum*) |
| Previous example · Next example | Contoh sebelumnya · Contoh seterusnya | |
| Sections of this tab (screen guide) | Seksyen tab ini | |

## Calculator view (14 Dec 2026)

| English | Malay | Note |
| --- | --- | --- |
| Calculator (the tab, a calculator) | Kalkulator, kalkulator | Kamus Dewan Edisi Keempat (PRPM, https://prpm.dbp.gov.my/Cari1?keyword=kalkulator) |
| Slenderness · Load on column | Slenderness · Load pada column | sub-tabs 1 and 2: the terms stay |
| Short column design · Slender column design · Biaxial design | Reka bentuk short column · Reka bentuk slender column · Reka bentuk biaxial | *reka bentuk* for the activity, as ruled above |
| Result | Hasil | the table above the working; *Keputusan* stays for the verdict |
| Start from | Mula daripada | the row of starting cases |
| Previous calculator · Next calculator | Kalkulator sebelumnya · Kalkulator seterusnya | |
| Fixed in this course | Ditetapkan dalam kursus ini | A = 0.7 and B = 1.1 |
| its size, without sign | saiznya, tanpa tanda | an end moment typed as a positive number |
| mechanism | mechanism | the term stays |
| loop (the K<sub>r</sub> loop) · round | gelung · pusingan | *Gelung K<sub>r</sub>*, as the heading of Unit 9 §4 |
| lever arm | lever arm | the term stays, as in the notes of Unit 7 |
| Condition · Here · Met · yes · no | Syarat · Di sini · Dipenuhi · ya · tidak | the tables of EC2 5.8.4(4) and 5.8.9(3) |
| screening | saringan | as the heading of Unit 9 §5 |
| Passes · Fails · Enough · Not enough | Lulus · Gagal · Cukup · Tidak cukup | verdicts of a check |
| Adequate · Not adequate | Memadai · Tidak memadai | the section with its bars, in the result table |
| corner bars · bars between the corners · face | bar penjuru · bar di antara penjuru · muka | |
| roof · 1st level · floor | bumbung · aras 1 · lantai | the starting cases of calculator 2 |
| found by repeated trials | dicari dengan mencuba berulang kali | the neutral axis and the area by strain compatibility |
| Coefficient β of the enhanced moment | Faktor β bagi enhanced moment | *faktor*, as for A, B and C |
