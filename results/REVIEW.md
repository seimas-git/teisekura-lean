# Nuorodų į dalis ir punktus klaidų peržiūra

Peržiūra atlikta pagal [`seimas-git/teisekura`][teisekura] `main` @ [`83a87468`][commit]. Turinys toks pats kaip ankstesniame vietiniame egzemplioriuje @ `a7665540f`; įrašų maišos skiriasi, nes `teisekura` naudoja SHA-256.

Generatorius rado 27 338 nuorodas į dalis ir punktus. Teorema `iN_sub` nurodo 38 atvejus, kai nurodytos dalies ar punkto cituojamame straipsnyje nėra. Dalių trūkumai patikrinti ieškant eilučių `N.` šaltinio tekste. Punktų trūkumai daugiausia patikrinti pagal išanalizuotą struktūrą.

**Išvada: 25 atvejai yra tikros „kabančios“ nuorodos pačiame suvestiniame tekste, 13 nėra (modelio ar šaltinio formato riba arba pereinamosios nuostatos).** Pirmieji 28 atvejai peržiūrėti pirmiausia, dar 10 atsirado pataisius didžiųjų raidžių klaidą (žr. žemiau).

„Tikra“ čia reiškia: citata tekste yra, bet cituojamoje vietoje tokios dalies ar punkto suvestinėje nėra. Dažniausiai nuoroda liko nepakeista po vėlesnių pakeitimų. Tai ne teisinis vertinimas.

Sutrumpinimai: str. – straipsnis, d. – dalis, p. – punktas.

## Trūksta dalies

| Aktas | Citata → tikslas | Pastaba |
|---|---|---|
| [Civilinio kodekso patvirtinimo įstatymas][civ] | 3.38 str. → 3.21 str. 3 d. | 3.21 str. netekęs galios nuo 2017-01-01, teksto nėra |
| [Muitinės įstatymas][muit] | 20 str. → 19 str. 3 d. | 19 str. turi tik 1–2 d. |
| [Pluoštinių kanapių įstatymas][kanap] | 12 str. → 4 str. 11 d. | 4 str. turi 1–7 d. |
| [Vilniaus universiteto statutas][vu] | 44 str. → 44 str. 23 d. | 44 str. turi 1–22 d. |
| ES valstybių narių sprendimų vykdymo įstatymas | 60 str. → 59 str. 8 d. | 59 str. turi 1–7 d. |
| [Pašarų įstatymas][pasar] | 3 str. → 5 str. 4 d. (2 vietos) | 5 str. turi 1–3 d. |
| [Valstybės garantuojamos teisinės pagalbos įstatymas][pagalba] | 18 str. → 4 str. 4 d. | 4 str. yra viena pastraipa su 5 punktais, dalių nėra (galbūt turėtas omenyje 4 punktas) |
| [Klimato kaitos valdymo įstatymas][klimat] | 29 str. → 23 str. 1 d. 1 p. | 23 str. pirmoji pastraipa be numerio, 2 d. turi 3 punktus. Mažiausiai tikras atvejis |

## Dalis yra, bet punkto joje nėra

| Aktas | Citata → tikslas | Pastaba |
|---|---|---|
| [Kelių transporto kodeksas][keliu] | 8¹ str. → 8 str. 4 d. 4, 5 p. | 4 d. punktų neturi. Tame pačiame sakinyje kitur rašoma „2 dalies 4 ir 5 punktuose“, todėl greičiausiai tai klaida |
| [Elektros energetikos įstatymas][elektros] | 21¹ str. → 21¹ str. 4 d. 3 p. | 4 d. punktų neturi |
| [Pakuočių ir pakuočių atliekų tvarkymo įstatymas][pakuoc] | 3 str. → 2 str. 20 d. 1 p. | 20 d. punktų neturi |
| [Strateginių prekių kontrolės įstatymas][strat] | 10 str. → 10 str. 3 d. 1, 4, 5, 8 p. | 3 d. punktų neturi |
| [Finansinio tvarumo įstatymas][tvarum] | 99 str. → 1 str. 2 d. 4¹ p. | 2 d. turi punktus 1–6, 4¹ nėra |
| [Socialinės paramos mokiniams įstatymas][mokiniai] | 5 str. → 15 str. 4 d. 4 p. | 4 d. tokio punkto neturi |
| [Viešojo administravimo įstatymas][vaist] | 34 str. → 33 str. 2 d. 1, 2 p. | 2 d. punktų neturi (3 d. turi 3) |

## Ne tikros klaidos

| Aktas | Kodėl |
|---|---|
| Valstybinio socialinio draudimo fondo biudžeto rodiklių įstatymai (6 atvejai) | 3 str. sudarytas iš lentelių, o dalių numeracija lentelėse atpažįstama netinkamai |
| Akcinės bendrovės Lietuvos akcinio inovacinio banko … įstatymai (2 atvejai: [VIII-191][akc191], [VIII-581][akc581]) | Tai neoficiali seno teksto versija su įterptomis ankstesnėmis redakcijomis („3 dalies redakcija iki 2006 m.:“) |

## Nauji atvejai po didžiųjų raidžių pataisymo

Generatorius nematė nuorodų „šio **Į**statymo N straipsnis“ ir sakinio pradžioje „**Š**io straipsnio …“ (didžiosios raidės). Po pataisymo nuorodų daugiau (vidinių 9986, į dalis ir punktus 27 338), o trūkumų atsirado:

| Aktas | Citata → tikslas | Pastaba |
|---|---|---|
| Bankų įstatymas | 24 str. → 72 str. 11 d. | 72 str. tokios dalies neturi |
| Bankų įstatymas | 70 str. → 88 str. 1 d. | Straipsnio 88 nėra (po 87 eina 95) |
| Bankų įstatymas | 75² str. → 67 str. 3 d. 5 p. | 3 d. turi 3 punktus |
| Akcinių bendrovių įstatymas | 78 str. → 41¹ str. 2 d. 2, 6 p. | 41¹ str. 2 d. punktų neturi |
| Atsinaujinančių išteklių energetikos įstatymas | 67 str. → 41 str. | Straipsnio 41 tekste nėra (40–43 nėra). Reikia patikrinti šaltinyje |
| Pridėtinės vertės mokesčio įstatymas (5 atvejai) | 126 str. → 19 str. 3 d. 4–7 p. ir 90 str. 6 d. | **Ne klaida.** 126 str. yra pirminės redakcijos įsigaliojimo nuostata, kuri cituoja tuometinę 19 str. 3 d. su 7 punktais. |

Dar 2 radiniai tekste prieš pirmą straipsnį (registro pastabos) buvo klaidingi: jame „šio įstatymo N straipsnis“ reiškia keičiantį aktą. Tokio teksto dabar netikriname.

## Kaip tikrintas analizatorius (`tools/audit.py`)

Dalys turi eiti 1, 2, 3 …, o kiekvienos dalies punktai taip pat 1, 2, 3 …. Kiekvienas pažeidimas rodo analizatoriaus klaidą arba šaltinio ypatumą. Pirmą kartą paleidus, 3,3 % straipsnių numeracija buvo netvarkinga. Ištaisius klaidas liko 0,5 % (121 straipsnis). Juos peržiūrėjome: tai šaltinio ypatumai, pavyzdžiui, dalis „14.“ vietoje „4.“.

Rastos ir ištaisytos klaidos:

* priedai ir pasirašymo blokas po paskutinio straipsnio buvo priskiriami to straipsnio dalims;
* dalis, kurios tekstas baigiasi `:` ir turi žodį „pakeitimas“, buvo laikoma pakeitimų žyma ir išmetama;
* `7 )` (tarpas prieš skliaustą) nebuvo atpažįstamas kaip punktas;
* kai straipsnis panaikintas („Neteko galios“ + „Straipsnio naikinimas:“), o to paties numerio galiojantis tekstas yra kitur, nuorodos vesdavo į tuščią panaikinto straipsnio įrašą;
* straipsniuose su nenumeruotomis pastraipomis dalys dabar skaičiuojamos pagal eilę;
* skirsnių ir skyrių antraštės buvo laikomos pastraipomis.

## Nuorodos į kitus aktus

46 nuorodos į kitus aktus ([`results/cross-faults.md`](cross-faults.md)) nurodo straipsnį, dalį ar punktą, kurio cituojamame akte nėra. Patikrinta pagal citatą ir cituojamo akto struktūrą. Ne visi atvejai perskaityti šaltinyje.

* **Tikri pasenę ar klaidingi nurodymai.**
  * [Valstybinių pensijų įstatymo][pensij] 1 str. 1 d. turi 4 punktus, o cituojami „1–5“.
  * [Fiskalinės sutarties įgyvendinimo konstitucinio įstatymo][fisk] 4 str. turi 3 dalis, o cituojama 4 dalis.
  * [Lietuvos banko įstatymo][bankas] 437 str. dalys punktų neturi, o cituojami 2–4 punktai.
  * [Koncesijų įstatymo][koncesij] 22 str. 1 d. punktų neturi, o cituojami 3, 13 ir 17.
* **Greičiausiai nuorodos į ankstesnę redakciją.**
  * [Kultūros centrų įstatymo][kultura] 9 str. 3 d. „1–3 punktuose“: pačiame tekste sakoma „iki 2023-04-01 galiojusio“ įstatymo.
  * [Probacijos įstatymo][probacija] 22 str. → Baudžiamojo kodekso 75 str. 5 d. 10 p.
  * Amnestijos įstatymai → Baudžiamasis kodeksas, 246 str. 4–6 d. ir 146 str. 3 d.
* **Nauji po pataisymų:**
  * Aplinkos apsaugos įstatymo 8 str. cituoja „aplinkos apsaugos valstybinės kontrolės įstatymo 12¹ straipsnį“. Įstatymas dabar vadinasi „valstybinės priežiūros“, 12¹ straipsnio jame nėra.
  * Architektų rūmų įstatymo 11 str. → Reglamentuojamų profesinių kvalifikacijų pripažinimo įstatymo 6 str. 27 d.; 6 str. turi 9 dalis.
  * Valstybės ir savivaldybės įmonių įstatymo 10 str. → Valstybės ir savivaldybių turto valdymo, naudojimo ir disponavimo juo įstatymo 23¹ str.; tokio straipsnio nėra. Šis įstatymas buvo priimtas anksčiau už cituojamą, bet vėliau keistas, todėl citata galėjo atsirasti vėliau.
  * Žemės įstatymo 9 str. ir Piliečių nuosavybės teisių į išlikusį nekilnojamąjį turtą atkūrimo įstatymo 4 str. cituoja viena kitą ir Žemės ūkio paskirties žemės įsigijimo įstatymą.
  * Lietuvos banko įstatymo 8 str. → Viešojo administravimo įstatymo 15 str. 5 d., ir Narkotinių ir psichotropinių medžiagų prekursorių įstatymo 14 str. → 36⁴ str.
* **Galimi analizatoriaus artefaktai.** Citatose straipsnio numeris su viršutiniu indeksu (`241`, `211`, `363`) gali būti `24¹`, `21¹`, `36³`. Šaltinyje tokios žymos nesiskiria nuo tikrų `241` ir pan. (žr. [`duplicates.md`](duplicates.md)).

Ne kiekvienas atvejis perskaitytas atskirai, todėl 46 yra kandidatai peržiūrai, o ne patvirtinti teisės aktų trūkumai.

[teisekura]: https://github.com/seimas-git/teisekura
[commit]: https://github.com/seimas-git/teisekura/commit/83a874686fbfbe51d3d36c9021cd6264e517c35fe47a87c3e3dbfe41dc71fb26
[civ]: https://github.com/seimas-git/teisekura/blob/83a874686fbfbe51d3d36c9021cd6264e517c35fe47a87c3e3dbfe41dc71fb26/kodeksai/civilinio-kodekso-patvirtinimo-isigaliojimo-ir-igyvendinimo-istatymas-viii-1864.md
[muit]: https://github.com/seimas-git/teisekura/blob/83a874686fbfbe51d3d36c9021cd6264e517c35fe47a87c3e3dbfe41dc71fb26/istatymai/kiti/muitines-istatymas-ix-2183.md
[kanap]: https://github.com/seimas-git/teisekura/blob/83a874686fbfbe51d3d36c9021cd6264e517c35fe47a87c3e3dbfe41dc71fb26/istatymai/kiti/pluostiniu-kanapiu-istatymas-xii-336.md
[vu]: https://github.com/seimas-git/teisekura/blob/83a874686fbfbe51d3d36c9021cd6264e517c35fe47a87c3e3dbfe41dc71fb26/istatymai/svietimas-kultura/vilniaus-universiteto-statuto-patvirtinimo-istatymas-i-281.md
[pasar]: https://github.com/seimas-git/teisekura/blob/83a874686fbfbe51d3d36c9021cd6264e517c35fe47a87c3e3dbfe41dc71fb26/istatymai/zemes-ukis-miskai/pasaru-istatymas-viii-1610.md
[pagalba]: https://github.com/seimas-git/teisekura/blob/83a874686fbfbe51d3d36c9021cd6264e517c35fe47a87c3e3dbfe41dc71fb26/istatymai/teisingumas/valstybes-garantuojamos-teisines-pagalbos-istatymas-viii-1591.md
[klimat]: https://github.com/seimas-git/teisekura/blob/83a874686fbfbe51d3d36c9021cd6264e517c35fe47a87c3e3dbfe41dc71fb26/istatymai/valstybes-valdymas/klimato-kaitos-valdymo-istatymas-xi-329.md
[keliu]: https://github.com/seimas-git/teisekura/blob/83a874686fbfbe51d3d36c9021cd6264e517c35fe47a87c3e3dbfe41dc71fb26/kodeksai/keliu-transporto-kodeksas-i-1628.md
[elektros]: https://github.com/seimas-git/teisekura/blob/83a874686fbfbe51d3d36c9021cd6264e517c35fe47a87c3e3dbfe41dc71fb26/istatymai/energetika-aplinka/elektros-energetikos-istatymas-viii-1881.md
[pakuoc]: https://github.com/seimas-git/teisekura/blob/83a874686fbfbe51d3d36c9021cd6264e517c35fe47a87c3e3dbfe41dc71fb26/istatymai/energetika-aplinka/pakuociu-ir-pakuociu-atlieku-tvarkymo-istatymas-ix-517.md
[strat]: https://github.com/seimas-git/teisekura/blob/83a874686fbfbe51d3d36c9021cd6264e517c35fe47a87c3e3dbfe41dc71fb26/istatymai/kiti/strateginiu-prekiu-kontroles-istatymas-i-1022.md
[tvarum]: https://github.com/seimas-git/teisekura/blob/83a874686fbfbe51d3d36c9021cd6264e517c35fe47a87c3e3dbfe41dc71fb26/istatymai/mokesciai-finansai/finansinio-tvarumo-istatymas-xi-393.md
[mokiniai]: https://github.com/seimas-git/teisekura/blob/83a874686fbfbe51d3d36c9021cd6264e517c35fe47a87c3e3dbfe41dc71fb26/istatymai/socialine-apsauga/socialines-paramos-mokiniams-istatymas-x-686.md
[vaist]: https://github.com/seimas-git/teisekura/blob/83a874686fbfbe51d3d36c9021cd6264e517c35fe47a87c3e3dbfe41dc71fb26/istatymai/valstybes-valdymas/viesojo-administravimo-istatymas-viii-1234.md
[akc191]: https://github.com/seimas-git/teisekura/blob/83a874686fbfbe51d3d36c9021cd6264e517c35fe47a87c3e3dbfe41dc71fb26/istatymai/mokesciai-finansai/akcines-bendroves-lietuvos-akcinio-inovacinio-banko-prievoliu-banko-kr-viii-191.md
[akc581]: https://github.com/seimas-git/teisekura/blob/83a874686fbfbe51d3d36c9021cd6264e517c35fe47a87c3e3dbfe41dc71fb26/istatymai/mokesciai-finansai/akcines-bendroves-lietuvos-akcinio-inovacinio-banko-prievoliu-banko-kr-viii-581.md
[pensij]: https://github.com/seimas-git/teisekura/blob/83a874686fbfbe51d3d36c9021cd6264e517c35fe47a87c3e3dbfe41dc71fb26/istatymai/socialine-apsauga/valstybiniu-pensiju-istatymas-i-730.md
[fisk]: https://github.com/seimas-git/teisekura/blob/83a874686fbfbe51d3d36c9021cd6264e517c35fe47a87c3e3dbfe41dc71fb26/konstitucija/fiskalines-sutarties-igyvendinimo-konstitucinis-istatymas-xii-1289.md
[bankas]: https://github.com/seimas-git/teisekura/blob/83a874686fbfbe51d3d36c9021cd6264e517c35fe47a87c3e3dbfe41dc71fb26/istatymai/mokesciai-finansai/lietuvos-banko-istatymas-i-678.md
[koncesij]: https://github.com/seimas-git/teisekura/blob/83a874686fbfbe51d3d36c9021cd6264e517c35fe47a87c3e3dbfe41dc71fb26/istatymai/verslas/koncesiju-istatymas-i-1510.md
[kultura]: https://github.com/seimas-git/teisekura/blob/83a874686fbfbe51d3d36c9021cd6264e517c35fe47a87c3e3dbfe41dc71fb26/istatymai/svietimas-kultura/kulturos-centru-istatymas-ix-2395.md
[probacija]: https://github.com/seimas-git/teisekura/blob/83a874686fbfbe51d3d36c9021cd6264e517c35fe47a87c3e3dbfe41dc71fb26/istatymai/teisingumas/probacijos-istatymas-xi-1860.md
