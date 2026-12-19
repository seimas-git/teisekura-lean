# Lietuvos įstatymai Lean kalba

Šis projektas paverčia Lietuvos įstatymų tekstus Lean 4 kodu, kad kompiuteris galėtų patikrinti, ar įstatymų nuorodos veda ten, kur turi vesti. Pavyzdžiui, ar straipsnis, kurį nurodo „šio įstatymo 5 straipsnis“, iš tikrųjų yra.

Tekstai imami iš [`seimas-git/teisekura`][teisekura] `main` šakos: [Konstitucija][konst], konstituciniai įstatymai, [kodeksai][kodeksai-main] ir [įstatymai][istatymai-main]. Metodas ir struktūra paimti iš [richardsondx/lean-canadian-law](https://github.com/richardsondx/lean-canadian-law), o tas projektas remiasi [lexifina/lean-us-law](https://github.com/lexifina/lean-us-law).

Lean pusėje saugoma tik **struktūra ir nuorodos**. Pilni tekstai lieka `teisekura` Markdown failuose.

## Skaičiai

Skaičius sugeneruoja `tools/generate.py` ir įrašo į [`results/counts.json`](results/counts.json). Jie atitinka `teisekura` įrašą [`83a87468`][commit]. Saugyklą ir įrašą rasite [`results/source.json`](results/source.json) ir `LtLaw/Source.lean`.

| | |
|---|---|
| Aktai | 958: 11 [konstitucijos ir konstitucinių įstatymų][konst-dir], 15 [kodeksų][kodeksai], 932 [įstatymai][istatymai] |
| Straipsniai | 25 234. 523 netekę galios. 165 straipsnių antraštėse trūko numerio, jis atstatytas (žr. [Apribojimai](#apribojimai)) |
| Dalys / punktai | 100 699 / 66 605 |
| Vidinės nuorodos į straipsnius („šio įstatymo N straipsnis“) | 9986. 2 veda į neegzistuojantį straipsnį ([peržiūra](results/REVIEW.md)) |
| Nuorodos į dalis, punktus ir papunkčius („šio straipsnio 3 dalies 2 punkto a papunktis“ ir pan.) | 27 338. 38 veda į neegzistuojančią dalį ar punktą ([peržiūra](results/REVIEW.md)) |
| Nuorodos į kitus aktus pagal pavadinimą („Civilinio kodekso 6.923 straipsnio 2 dalis“) | 2772 susietos su vienu aktu. 46 veda į neegzistuojantį straipsnį, dalį ar punktą ([`results/cross-faults.md`](results/cross-faults.md)). Iš viso rasta 3861 citata, likusių netikrinome (žr. [Apribojimai](#apribojimai)) |
| Nuorodos į pakeitimų aprašus („[Nr. …](…/pakeitimai/<metai>/<failas>.md)“, pvz. [`pakeitimai/2022/XIV-1001.md`][amend-example]) | 32 148 |
| Pakeitimų aprašai [`pakeitimai/<metai>/`][pakeitimai] | 13 454 |

## Kaip tikrinama

1. **Struktūra.** Generatorius perskaito kiekvieną `.md` failą ir kiekvienam aktui sukuria vieną Lean reikšmę (`Instr`) su straipsniais (numeris, pavadinimas, ar netekęs galios, dalys ir punktai) bei nuorodomis. Straipsnį atpažįsta pora `(ctx, numeris)`. Kai faile po patvirtinimo įstatymo eina pats kodeksas, numeracija prasideda iš naujo, todėl failas turi kelias dalis (`body`, `doc2`).
2. **Įrodymai.** Kiekvienam aktui sugeneruojamos teoremos, kurias Lean įrodo komanda `decide`. Kiekviena nurodo tikslų sąrašą, o ne tik „yra klaidų“:
   * `iN_internal`: vidinės nuorodos į straipsnį, kurio akte nėra;
   * `iN_sub`: nuorodos į dalį ar punktą, kurio nurodytame straipsnyje nėra;
   * `iN_ext` (`LtLaw/Cross/*`): nuorodos į **kitą** aktą, kurių tikslo nėra. Nuoroda saugo akto numerį sąraše `registry`, straipsnio vietą ir cituojamą dalį, punktą ar papunktį;
   * `iN_amend`: pakeitimų nuorodos, kurių aprašo faile `pakeitimai/<metai>/` nėra;
   * `iN_count`: straipsnių skaičius.

   Kiekviena nuoroda saugo tikslo vietą sąraše, todėl Lean atlieka vieną paiešką ir vieną eilučių palyginimą.
3. **Patikrinimas ne Lean.** Pasikartojantys straipsnių numeriai surašyti [`results/duplicates.md`](results/duplicates.md).

Rastos klaidos: [`results/faults.md`](results/faults.md). Prie kiekvieno akto yra nuoroda į failą `teisekura` saugykloje. Kuris `iN` yra kuris aktas, rodo [`results/instruments.tsv`](results/instruments.tsv).

## Naudojimas

```sh
python3 tools/generate.py                  # atsisiunčia teisekura `main` į .cache/teisekura (git clone --depth 1) ir perrašo
                                           # LtLaw/Index.lean, LtLaw/Gen/*.lean, LtLaw/Constitution.lean, LtLaw/Source.lean, results/
python3 tools/generate.py --ref <įrašas>   # tam tikras teisekura įrašas ar šaka
python3 tools/generate.py ../teisekura     # jau atsisiųstas egzempliorius (arba $LT_LAWS); nuorodos results/ tada veda į `main`
lake build                                 # patikrina visas teoremas
lake build LtLaw.Gen.Shard01               # tik vieną dalį
```

Reikia [elan](https://github.com/leanprover/elan) (Lean `v4.23.0`, žr. `lean-toolchain`). Mathlib nenaudojama. `LtLaw/Gen/*.lean`, `LtLaw/Index.lean`, `LtLaw/Source.lean` ir `results/` yra sugeneruoti, todėl redaguokite tik generatorių.

## Apribojimai

* **Kompiliavimas.** Visas projektas kompiliuojasi su Lean `v4.23.0` (`lake build`, 35 darbai, apie 18 min procesoriaus laiko, nėra `sorry`). Straipsnių skaičiaus teoremos naudoja `decide +kernel`, nes didžiausias aktas, [Civilinis kodeksas][civ] (2064 straipsniai), viršija `decide` rekursijos gylį.
* **Kokias nuorodas atpažįsta.** Didžiosios ir mažosios raidės nesvarbios („šio Įstatymo“, „Šio straipsnio“). Pirmoje versijoje jos svarbios buvo, todėl tikrinta tik 7733 vidinės nuorodos vietoj 9986. Atpažįstamos tik aiškios: „šio įstatymo / šio kodekso / šios Konstitucijos N straipsnis“ (Konstitucijoje ir be „šios“), „šio straipsnio N dalis“ ir „šios dalies N punktas“. Po straipsnio gali eiti „N dalis“, „M punktas“ ir „a papunktis“. Žodžiais parašytos dalys („pirmoji“, „antroji“) netikrinamos. Jei sakinyje „šios dalies“ eina po kitos dalies nuorodos, ji praleidžiama, nes neaišku, kurią dalį turima omenyje.
* **Tekstas prieš pirmą straipsnį** (registro pastabos „TAR pastaba“, antraštės) netikrinamas: jame „šio įstatymo N straipsnis“ dažniausiai reiškia keičiantį aktą.
* **„Šio kodekso“ paprastame įstatyme** reiškia kitą kodeksą, todėl netikrinama.
* **Nuorodos į kitus aktus.** Aktas atpažįstamas pagal pavadinimo pagrindinį žodį („pelno mokesčio įstatymo“, „Civilinio kodekso“) arba pagal numerį, pvz. `Nr. IX-751`. Tikrinama tik tada, kai pavadinimas tinka vienam saugyklos aktui. Praleista:
  * 542: akto nerasta (jo nėra saugykloje arba pavadinimas parašytas kitaip);
  * 97: pavadinimas tinka keliems aktams;
  * 24: pavadinimo pradžia neaiški (nėra „Lietuvos Respublikos…“ ir nepradedama didžiąja raide);
  * 15: nurodytas `Nr.`, kurio nėra.

  Senesnis įstatymas dažnai cituoja aktą jo senuoju pavadinimu (pvz. „valstybinės kontrolės“, dabar „valstybinės priežiūros“), todėl pavadinimas ieškomas ir pagal failo vardą, be diakritikų. Kai cituojamas sąrašas („145 straipsnio 2 dalyje, 146 straipsnio 3 dalyje“), akto pavadinimą turi tik pirmoji citata, todėl likusios netikrinamos.

  Frazės „… straipsnio pakeitimo įstatymas“ ir „… straipsnis (Žin., …)“ yra aktų pavadinimai, ne nuorodos, todėl irgi praleidžiamos.
* **Skirtingos redakcijos.** Saugykloje yra tik galiojanti redakcija, o senesni įstatymai cituoja tuometinį tekstą. Jei citata nepavyksta, o cituojantis įstatymas priimtas anksčiau nei cituojamas aktas (kodeksui: anksčiau nei jis įsigaliojo), laikome, kad cituojamas ankstesnis to paties pavadinimo aktas, ir nuorodą praleidžiame. Taip praleisti 119 atvejų. Jei cituojantis įstatymas buvo keistas jau po cituojamo akto priėmimo, citata galėjo atsirasti vėliau, todėl tokie atvejai nepraleidžiami. Pavyzdžiui, amnestijos įstatymai cituoja iki 2003 m. galiojusį baudžiamąjį kodeksą. Datą imame iš akto antraštės. 60 įstatymų jos neturi, todėl jiems šis filtras neveikia. Dalis likusių 46 trūkumų gali būti to paties kilmės, žr. [`results/REVIEW.md`](results/REVIEW.md).
* **Dalys ir punktai.** Nenumeruotos pastraipos skaičiuojamos kaip dalys pagal eilę. Taip daroma straipsniuose be numeruotų dalių ir tuose, kur visos numeruotos dalys panaikintos. Lentelės ir priedų sąrašai gali būti suskaičiuoti netiksliai. `tools/audit.py` rado 0,5 % straipsnių su netvarkinga numeracija; jie peržiūrėti, žr. [`results/REVIEW.md`](results/REVIEW.md).
* **Pasikartojantys numeriai.** Kai straipsnio numeris kartojasi (panaikintas straipsnis ir galiojantis tekstas arba `18¹` ir `181`), nuoroda į dalį ar punktą laikoma teisinga, jei tinka bent vienas variantas. Taip išspręsta 300 nuorodų (`part_point_refs_ambiguous_label`). Todėl kai kurios tikros klaidingos nuorodos į pasikartojančius numerius gali likti nepastebėtos.
* **Viršutiniai indeksai.** Šaltinyje jie užrašyti trimis būdais: `18(1)`, `18¹`, `181`. Visi suvedami į `181`, todėl `21¹` ir tikras `211` nesiskiria. Tokie atvejai surašyti [`results/duplicates.md`](results/duplicates.md).
* **Trūkstami numeriai.** 62 neoficialių tekstų antraštėse numerio nėra (`straipsnis. Pavadinimas`). Numeris išvedamas kaip ankstesnis plius 1 ([`results/inferred.md`](results/inferred.md)). 3 atvejai prieštarauja kitam numeriui, greičiausiai dėl suplokštintų indeksų. Jie pažymėti sąraše.
* **„Netekęs galios“** nustatomas pagal straipsnio pavadinimą.
* **Tik `main`.** Šakų `pakeitimai/…` skirtumai ir balsavimai neįtraukti.
* **Šaltinis neoficialus.** Tai ne oficialus teisės aktų šaltinis.

[teisekura]: https://github.com/seimas-git/teisekura
[konst]: https://github.com/seimas-git/teisekura/blob/main/konstitucija/konstitucija.md
[kodeksai-main]: https://github.com/seimas-git/teisekura/tree/main/kodeksai
[istatymai-main]: https://github.com/seimas-git/teisekura/tree/main/istatymai
[commit]: https://github.com/seimas-git/teisekura/commit/83a874686fbfbe51d3d36c9021cd6264e517c35fe47a87c3e3dbfe41dc71fb26
[konst-dir]: https://github.com/seimas-git/teisekura/tree/83a874686fbfbe51d3d36c9021cd6264e517c35fe47a87c3e3dbfe41dc71fb26/konstitucija
[kodeksai]: https://github.com/seimas-git/teisekura/tree/83a874686fbfbe51d3d36c9021cd6264e517c35fe47a87c3e3dbfe41dc71fb26/kodeksai
[istatymai]: https://github.com/seimas-git/teisekura/tree/83a874686fbfbe51d3d36c9021cd6264e517c35fe47a87c3e3dbfe41dc71fb26/istatymai
[pakeitimai]: https://github.com/seimas-git/teisekura/tree/83a874686fbfbe51d3d36c9021cd6264e517c35fe47a87c3e3dbfe41dc71fb26/pakeitimai
[amend-example]: https://github.com/seimas-git/teisekura/blob/83a874686fbfbe51d3d36c9021cd6264e517c35fe47a87c3e3dbfe41dc71fb26/pakeitimai/2022/XIV-1001.md
[civ]: https://github.com/seimas-git/teisekura/blob/83a874686fbfbe51d3d36c9021cd6264e517c35fe47a87c3e3dbfe41dc71fb26/kodeksai/civilinio-kodekso-patvirtinimo-isigaliojimo-ir-igyvendinimo-istatymas-viii-1864.md
