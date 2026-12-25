<p align="center">
  <img src="artwork/cover.jpg" alt="Cover of the Anamnesis Edition: Cosmic Consciousness, by Richard Maurice Bucke, 1905" width="260">
</p>

<h1 align="center">Cosmic Consciousness</h1>

<p align="center">
  <em>A Study in the Evolution of the Human Mind, by Richard Maurice Bucke<br>
  1905 edition (Philadelphia: Innes &amp; Sons), printed from the plates of the first edition of 1901</em><br>
  An Anamnesis Edition for phones, e-readers and print
</p>

<p align="center">
  <a href="https://github.com/djstout/cosmic-consciousness/releases/latest/download/Cosmic.Consciousness.epub"><b>Anamnesis Edition EPUB</b></a> ·
  <a href="https://github.com/djstout/cosmic-consciousness/releases/latest/download/Cosmic.Consciousness.pdf"><b>Anamnesis Edition PDF</b></a> ·
  <a href="https://github.com/djstout/cosmic-consciousness/releases/latest/download/Cosmic.Consciousness.mobi"><b>Kindle MOBI</b></a><br>
  <a href="https://archive.org/download/cosmicconsciousn01buck/cosmicconsciousn01buck.pdf">Original book (PDF)</a> ·
  <a href="https://github.com/djstout/cosmic-consciousness/releases">All releases</a>
</p>

---

*Cosmic Consciousness* is the Canadian psychiatrist Richard Maurice Bucke's study of a sudden, lasting illumination he
believed to be the next step in the evolution of the mind. He traces it through some fifty cases, from Gautama, Jesus,
Paul and Plotinus to Dante, Bacon, Blake, Balzac, Whitman (his friend) and people he knew. It has been in print ever
since it appeared in 1901, and William James drew on it in *The Varieties of Religious Experience*. This edition
rebuilds it from a scan of the 1905 printing, so you can read it comfortably on a phone or e-reader, or print it.

## Downloads

### The Anamnesis Edition

| File | Description |
|---|---|
| [**EPUB**](https://github.com/djstout/cosmic-consciousness/releases/latest/download/Cosmic.Consciousness.epub) | For a phone, tablet or e-reader: Apple Books, KOReader, Kobo, Moon+ Reader, ReadEra, Thorium and others. This is the edition at its best: footnotes pop up, and every reference to the List of Works is a link. |
| [**PDF**](https://github.com/djstout/cosmic-consciousness/releases/latest/download/Cosmic.Consciousness.pdf) | For a computer, or for printing: 476 pages at 6 × 9 inches, with every link working. |
| [**MOBI**](https://github.com/djstout/cosmic-consciousness/releases/latest/download/Cosmic.Consciousness.mobi) | For a Kindle: its web browser downloads this file straight to the Kindle (a Kindle's browser will not download an EPUB). It reads like the EPUB, with the same links and notes. |

### The original book

| File | Description |
|---|---|
| [**PDF**](https://archive.org/download/cosmicconsciousn01buck/cosmicconsciousn01buck.pdf) | The 1905 printing as scanned, page by page. Use it to check anything in this edition. |

It comes from the [Internet Archive's copy](https://archive.org/details/cosmicconsciousn01buck), from Duke University
Libraries. The AI OCR text this edition is built from (made with ScanRead.AI) and the Archive's own OCR are in
[`original/`](original/).

## Why this edition

The 1905 printing carries Bucke's own text: it was printed from the plates of the 1901 first edition, and Bucke died
in 1902. The 1923 Dutton edition, "corrected and entirely re-set", is the text most free copies follow. Here it was used
only as a second witness.

The book isn't on Project Gutenberg, Standard Ebooks or Wikisource. The free transcriptions we found have no page
numbers. They also lose the book's three sizes of type, and with them the difference between Bucke's own words, the
passages he quotes, and his comments on those passages. That difference is the key to reading the book.

## What the edition adds

- **The three types.** As the book's Notice explains, Bucke's text, the passages he quotes and his comments on them are
  set in three sizes. Here the quotations are set a little smaller and the comments smaller still, under a rule in
  the margin. A comment that runs over the page, or past the passage it sits beside, is joined up whole.
- **Footnotes that pop up.** All 84, linked both ways, including 21 the OCR left out. Pascal's amulet, which Lelut's
  facsimile prints in a footnote, is laid out line by line as he gives it, cross and all.
- **The List of Works, linked.** Bucke cites his sources by number ("[193 : 291]"). Every such reference is a link to
  the List of Works, and each work in the List links back to the places it is cited.
- **The book's typography.** The voices from heaven in the accounts of Jesus, Paul and Mohammed are in blackletter,
  as printed (UnifrakturMaguntia, SIL Open Font License). The verse, from Whitman's long lines to Shakespeare's sonnets,
  is set line by line and stanza by stanza.
- **The missing dedication.** The scanned copy has lost pp. v–vi, Bucke's dedication to his son Maurice. It is given
  as the Dutton printings reprint it, "from the first edition".
- **The pictures and tables.** The portrait, the tables of descent and the diagram of the colour sense are cropped
  from the full-resolution scan, each with a description for screen readers. The table of faculties and the table of
  the 43 cases are set as tables.
- **The 1905 page numbers.** Each original page is marked, and "go to page" in your reader uses the printed numbers.
  The contents are built from the pages themselves, because the book's own contents page gives some wrong numbers.
- **A layout that adapts.** Your reader's font, size and day, sepia and dark modes are respected.

## How accurate is it?

The text comes from an AI reading (OCR) of the scan, made with ScanRead.AI. Every word has then been compared with two
independent readings of the same scan, the Internet Archive's OCR and Apple Vision. Every place where both disagreed
with the edition was checked against the scan, and so was every word that neither a dictionary nor the 1923 edition
knows.

- The corrections live in `scripts/build_epub.py`: 157 corrections checked against the scan in `PROOFREADING`.
  Among them are passages the OCR had repeated, run together or left out, and side comments it had run into the text
  beside them. The OCR also changed some words into commoner ones, such as *receipts* for Bucke's *recepts*.
- Obvious misprints are corrected: *Guatama*, *Bathlehem*, *etenrty*, *knashing* and others. Every one is listed in
  [`proofreading/book-errors.md`](proofreading/book-errors.md) with the word as printed, so the book as printed can
  be recovered. Bucke's own spellings, such as *Ramadhan*, are kept. The same file notes the mistakes in the book's
  apparatus, such as contents page numbers and references to works the List doesn't have.
- [`proofreading/worklist.md`](proofreading/worklist.md), the word-by-word comparison, has no disagreements left. Its
  "missing" and "only in the edition" lists are words that sit elsewhere in the edition than on the page: comments
  joined up over a page break, and footnotes given whole.
- The word-by-word comparison can't see a passage the OCR skipped when the same words occur elsewhere on the page,
  so `scripts/find_dropped_text.py` also looks for runs of the scan's words that appear nowhere in the edition. It
  found the end of a long footnote on Nirvâna, four side comments, a clause, and lines of St. Paul that run across
  the page beside a note, which the OCR had read only as far as the note. All are restored.
- The italics were found by measuring the slant of every word on the scan
  ([`proofreading/italics.md`](proofreading/italics.md)), checked on samples rather than row by row, so an occasional
  italic may be missing or wrong.

A misreading that all three readings share can still slip through. Before you quote the book, check the scan: every
page is marked.

### Found a mistake?

[Open an issue](https://github.com/djstout/cosmic-consciousness/issues) with the page number, what the edition says,
and what the scan says. Corrections confirmed against the scan go into the next release.

## Building it yourself

Everything is built from the ScanRead.AI OCR file in `original/`, which is never edited. All corrections live in the
scripts and the lists in `proofreading/`, so every change to the text can be traced.

You'll need Python 3. The EPUB needs nothing else. The PDF needs [WeasyPrint](https://weasyprint.org), and checking
needs [EPUBCheck](https://www.w3.org/publishing/epubcheck/). Remaking the readings of the scan needs macOS (for Apple
Vision), Pillow, OpenJPEG and the scan's page images (see `scripts/read_scan.py`).

```sh
python3 scripts/build_epub.py       # the EPUB, in a few seconds
python3 scripts/check_epub.py       # XML errors, broken links and leftovers
python3 scripts/build_pdf.py        # the PDF (brew install weasyprint)
python3 scripts/find_ocr_errors.py  # the proofreading worklist
python3 scripts/find_dropped_text.py  # passages the OCR may have skipped
epubcheck "build/Cosmic Consciousness.epub"   # the official validator (brew install epubcheck)
```

### What's where

```
original/        the 1905 scan's OCR texts (ScanRead.AI and the Internet Archive's), the 1923 edition's OCR, and
                 the dedication as the 1967 Dutton printing reprints it
artwork/         the cover, the figures cropped from the scan (figures/) and the blackletter font (fonts/)
scripts/
  build_epub.py        turns the OCR into the EPUB: every correction is here
  layout.py            reads the page layout from the Archive's hOCR: columns, sizes of type, verse
  build_pdf.py         typesets the EPUB as a PDF
  check_epub.py        checks a build and counts known problems
  find_ocr_errors.py   the proofreading worklist: the edition against two other readings of the scan
  find_dropped_text.py text on the scan that the edition may have lost
  read_scan.py         those two readings (the Internet Archive's OCR and Apple Vision)
  read_slant.py        measures how much every word on the scan leans
  find_italics.py      turns that into the list of italics
  make_release.py      builds, checks and publishes a GitHub release
  tools/               the Apple Vision helpers the scripts compile
proofreading/    the worklist, the book's own mistakes, the italics list, the dedication, the note on the text,
                 and the scan readings
docs/            the plan
build/           the EPUB (the PDF is attached to releases instead)
```

## Copyright and sources

**This edition is in the public domain everywhere.** The book was published in 1901 and 1905, and Bucke died in 1902.

The scan comes from the [Internet Archive](https://archive.org/details/cosmicconsciousn01buck), from Duke University
Libraries. The dedication comes from the Archive's scan of the 1967 Dutton printing.
