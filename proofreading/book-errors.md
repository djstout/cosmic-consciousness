# The book's own mistakes, and the readings checked

Every row was checked against the scan (`original/Cosmic Consciousness (1905) - page images.zip`, the Internet
Archive's copy of the 1905 first edition).

## Corrected

Misprints in the 1905 edition. The Reader's Edition corrects obvious typographical errors, and lists every one here so
that the book's own text can be recovered. The OCR had corrected most of them without saying so. `MISPRINTS` in
`scripts/build_epub.py` records them, and setting `KEEP_MISPRINTS` to `True` there prints them as the book has them.
(The note on p. 234 is retyped in `DROPPED_FOOTNOTES`, so its misprint has to be put back there by hand.) Many of
these were also corrected in the 1923 printing.

| Page | Printed | Corrected to |
| --- | --- | --- |
| p. xv | `Sutta. Translalated from` | *Translated* |
| p. 1 | `Cosmic Conciousness, then` | *Consciousness* |
| p. 5 | `milleniums` | *millenniums* |
| p. 9 | `accomo-dated` | *accommodated* |
| p. 33 | `Knoweledge` | *Knowledge* |
| p. 36 | `analagous` | *analogous* |
| p. 54 | `occured` | *occurred* |
| p. 54 | `rega rd` | *regard* |
| p. 64 | `Mahabbharata` | *Mahabharata* |
| p. 71 | `enternal` | *eternal* |
| p. 77 | `That new individval` | *individual* |
| p. 79 | `the Sanskirt Parinirvâna` | *Sanskrit* |
| p. 93 | `usualy` | *usually* |
| p. 96 | `which utterences,` | *utterances* |
| p. 101 | `alreads` | *already* |
| p. 108 | `selt` | *self* |
| p. 112 | `then` | *than* |
| p. 112 | `Seakespeare` | *Shakespeare* |
| p. 115 | `origin, dscended from` | *descended* |
| p. 116 | `hohorable` | *honorable* |
| p. 131 | `(epecially the` | *especially* |
| p. 164 | `altimately` | *ultimately* |
| p. 173 | `toujour` | *toujours* |
| p. 176 | `Bnt` | *But* |
| p. 186 | `illlumination` | *illumination* |
| p. 199 | `is onlly the` | *only* |
| p. 220 | `cemplications` | *complications* |
| p. 224 | `twlight` | *twilight* |
| p. 229 | `philsophy` | *philosophy* |
| p. 234 | `Less than a drachm of bloodre mains in me` | *blood remains*, in the note |
| p. 268 | `ineviteble` | *inevitable* |
| p. 272 | `attemps` | *attempts* |
| p. 273 | `impresson` | *impression* |
| p. 277 | `the Biblcal record` | *Biblical* |
| p. 279 | `weakenesses` | *weaknesses* |
| p. 281 | `delirum` | *delirium* |
| p. 282 | `shodow` | *shadow* |
| p. 287 | `second experence (April` | *experience* |
| p. 303 | `the pressent, who` | *present* |
| p. 306 | `felt myselt going` | *myself* |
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
