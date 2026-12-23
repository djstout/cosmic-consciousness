# The book's own mistakes, and the readings checked

Every row was checked against the scan (`original/Cosmic Consciousness (1905) - page images.zip`, the Internet
Archive's copy of the 1905 first edition).

## Corrected

Misprints in the 1905 edition. The Anamnesis Edition corrects obvious typographical errors, and lists every one here so
that the book's own text can be recovered. The OCR had corrected most of them without saying so. `MISPRINTS` in
`scripts/build_epub.py` records them, and setting `KEEP_MISPRINTS` to `True` there prints them as the book has them.
(The note on p. 234 is retyped in `DROPPED_FOOTNOTES`, so its misprint has to be put back there by hand.) Many of
these were also corrected in the 1923 printing.

| Page | Printed | Corrected to |
| --- | --- | --- |
| p. x | `Deuziene` | *Deuxième* |
| p. xv | `Sutta. Translalated from` | *Translated* |
| p. 1 | `Cosmic Conciousness, then` | *Consciousness* |
| p. 2 | `self cosciousness is built` | *consciousness* |
| p. 5 | `milleniums` | *millenniums* |
| p. 9 | `accomo-dated` | *accommodated* |
| p. 24 | `circumstrnces` | *circumstances* |
| p. 24 | `eleborately` | *elaborately* |
| p. 31 | `assersion` | *assertion* |
| p. 31 | `Hohngren’s` | *Holmgren’s* |
| p. 33 | `Knoweledge` | *Knowledge* |
| p. 36 | `analagous` | *analogous* |
| p. 40 | `Thouands of years` | *Thousands* |
| p. 54 | `occured` | *occurred* |
| p. 54 | `rega rd` | *regard* |
| p. 54 | `occurred iis` | *is* |
| p. 55 | `delares` | *declares* |
| p. 57 | `Shake-peare` | *Shakespeare* |
| p. 64 | `Mahabbharata` | *Mahabharata* |
| p. 71 | `enternal` | *eternal* |
| p. 75 | `Guatama had` | *Gautama* |
| p. 75 | `withold` | *withhold* |
| p. 75 | `copius` | *copious* |
| p. 77 | `That new individval` | *individual* |
| p. 79 | `the Sanskirt Parinirvâna` | *Sanskrit* |
| p. 82 | `Bathlehem` | *Bethlehem* |
| p. 86 | `knashing` | *gnashing* |
| p. 87 | `arbitor` | *arbiter* |
| p. 91 | `gathering were` | *where* |
| p. 92 | `of Guatama, were` | *Gautama* |
| p. 92 | `towards Cosmic Consciouness` | *Consciousness* |
| p. 93 | `usualy` | *usually* |
| p. 94 | `occurence` | *occurrence* |
| p. 95 | `there shown from` | *shone* |
| p. 96 | `which utterences,` | *utterances* |
| p. 97 | `forordained` | *foreordained* |
| p. 98 | `For the wisnom of this` | *wisdom* |
| p. 99 | `saith nct ‘Ye dead` | *not* |
| p. 101 | `alreads` | *already* |
| p. 102 | `will agee with` | *agree* |
| p. 102 | `whose steam flows` | *stream* |
| p. 108 | `selt` | *self* |
| p. 108 | `of etenrty!` | *eternity* |
| p. 109 | `Boccacchio` | *Boccaccio* |
| p. 112 | `then` | *than* |
| p. 112 | `Seakespeare` | *Shakespeare* |
| p. 115 | `dscended` | *descended* |
| p. 115 | `Hispanolia` | *Hispaniola* |
| p. 116 | `hohorable` | *honorable* |
| p. 130 | `Balac` | *Balzac* |
| p. 131 | `(epecially the` | *especially* |
| p. 136 | `Macauley` | *Macaulay* |
| p. 159 | `Rothchilds` | *Rothschilds* |
| p. 164 | `altimately` | *ultimately* |
| p. 164 | `I do not behold out- / behold outward creation` | ** |
| p. 167 | `the pseudonymn of` | *pseudonym* |
| p. 173 | `toujour` | *toujours* |
| p. 176 | `Bnt` | *But* |
| p. 186 | `illlumination` | *illumination* |
| p. 194 | `Optomist` | *Optimist* |
| p. 196 | `vickar` | *vicar* |
| p. 199 | `is onlly the` | *only* |
| p. 200 | `seemep` | *seemed* |
| p. 203 | `fourth-dimentional` | *dimensional* |
| p. 203 | `uncerimoniously` | *unceremoniously* |
| p. 220 | `cemplications` | *complications* |
| p. 220 | `and whosever would be first` | *whosoever* |
| p. 224 | `twlight` | *twilight* |
| p. 229 | `philsophy` | *philosophy* |
| p. 234 | `Less than a drachm of bloodre mains in me` | *blood remains*, in the note |
| p. 238 | `wept alound like` | *aloud* |
| p. 261 | `bossibly` | *possibly* |
| p. 266 | `acceticism` | *asceticism* |
| p. 266 | `Gautaman` | *Gautama* |
| p. 268 | `ineviteble` | *inevitable* |
| p. 270 | `of Guatama, the` | *Gautama* |
| p. 271 | `joyus` | *joyous* |
| p. 272 | `attemps` | *attempts* |
| p. 273 | `impresson` | *impression* |
| p. 274 | `Ningara` | *Niagara* |
| p. 277 | `the Biblcal record` | *Biblical* |
| p. 279 | `weakenesses` | *weaknesses* |
| p. 280 | `and inevitabe end` | *inevitable* |
| p. 281 | `delirum` | *delirium* |
| p. 282 | `shodow` | *shadow* |
| p. 286 | `Horace Trubel` | *Traubel* |
| p. 287 | `second experence (April` | *experience* |
| p. 296 | `derison` | *derision* |
| p. 303 | `the pressent, who` | *present* |
| p. 306 | `felt myselt going` | *myself* |
| p. 310 | `of Guatama or` | *Gautama* |
| p. 314 | `anesthesis` | *anesthesia* |

## Mistakes in the book's apparatus

Left as printed; the edition's own contents and links are built from the pages themselves.

| Where | What |
| --- | --- |
| Contents | Several page numbers are wrong (Dante is on p. 109, not 108; Bacon on p. 128, not 130; *Twilight* on p. 211, not 212). The edition's contents lists the pages where the chapters begin. |
| List of Works | There are no entries numbered 13 and 118. |
| p. 81 | The reference *143a* names no work in the List (Sutherland, the work cited, is 171). Not linked. |
| p. 235 | *76a*, twice: no such work in the List. Not linked. |
| p. 257 | *125a*: no such work in the List. Not linked. |

## Readings checked

Places where both readings of the scan (`proofreading/readings/`) disagree with the edition, and the edition is
right. `scripts/find_ocr_errors.py` does not list them again.

| Reading | Note |
| --- | --- |
| Reading: acquisition, p. 14 | *acquisition*, as printed. |
| Reading: sufficiently, p. 31 | *sufficiently*, as printed. |
| Reading: 1st, p. 46 | *1st*, with an old-style figure one. |
| Reading: i, p. 98 | *I*. |
| Reading: ray, p. 105 | Blackletter, which the readings garble. |
| Reading: him, p. 105 | The same. |
| Reading: merely, p. 108 | A side heading, *Insignificance of the merely selt conscious life*, which the readings set elsewhere. |
| Reading: self, p. 108 | The same. |
| Reading: conscious, p. 108 | The same. |
| Reading: life, p. 108 | The same. |
| Reading: i, p. 112 | *I*. |
| Reading: iago, p. 147 | *Iago*. |
| Reading: cosmic, p. 176 | The running head. |
| Reading: blood, p. 234 | *bloodre mains*, corrected in the note (above). |
| Reading: remains, p. 234 | The same. |
| Reading: pioneer, p. 284 | *pio-neer*, broken at the line end. |
| Reading: significant, p. 286 | *significant*, as printed. |
| Reading: 110a, p. xii | *110a*, which the readings take for *iioa*. |
| Reading: of, p. 220 | *of*, its *f* lost in the gutter of the scan. |
| Reading: deuxieme, p. x | *Deuxième*: printed *Deuziene*, corrected. |
| Reading: fourthdimensional, p. 203 | *fourth-dimensional*: printed *fourth-dimentional*, corrected. |
