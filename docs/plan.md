# Plan: Cosmic Consciousness — Anamnesis Edition

Folder: `~/Projects/Anamnesis Editions/Bucke - Cosmic Consciousness (1905)`. Modelled on Tertium Organum (also an
Internet Archive scan with hOCR).

## Decisions
- Edition: the 1905 printing (Philadelphia: Innes & Sons, "1905 Edition", "Copyright, 1901, by Innes & Sons"). It is
  printed from the plates of the 1901 first edition (the same 318 pages and the same contents page), so it carries
  Bucke's own text; he died in 1902 and revised nothing later. Its misprints are kept as printed.
- The 1923 fourth edition (New York: E. P. Dutton, "corrected and entirely re-set") is used only as a second witness:
  set afresh, its misprints and OCR errors fall in different places. Its corrections are recorded, not applied: a
  word-by-word comparison of the two OCR texts found mostly spelling fixes ("Guatama" → "Gautama", "Ramadhan" →
  "Ramadan", "there shown from heaven" → "shone", "gathering were" → "where", "larger" → "largest" type in the Notice).
- Left out: George Moreby Acklom's later introduction to the Dutton printings, which may still be in copyright.
- Repo: djstout/cosmic-consciousness, private until the first release.

## Why do it: the existing editions
- Not on Project Gutenberg (its "Cosmic Consciousness", #14002, is a different book by A. J. McIvor-Tyndall), Standard
  Ebooks or Wikisource.
- Free: sacred-texts.com's transcription (2009), labelled "[1901]" but taken from a Dutton printing, so it follows the
  1923 corrected text; Global Grey's EPUB is built from such a transcription. Neither has page numbers, and neither
  keeps the book's three sizes of type, so the reader cannot tell Bucke from the people he quotes (see 3).
- Internet Archive's own EPUBs are raw OCR.

## 1. Sources and rights
- Scan: Internet Archive `cosmicconsciousn01buck` (Duke University copy, 350 ppi): 346 leaves, with the Archive's OCR,
  hOCR and full-resolution page images (gitignored).
- Second witness: Internet Archive `cosmicconsciousn0000buck_r0n1` (University of Toronto copy of the 1923 edition):
  its OCR in `original/`, its scan gitignored.
- Rights: published 1901 and 1905, and Bucke died in 1902, so public domain everywhere.

## 2. The scan, page by page
- Scan 1–8: covers, bookplate, Archive notice, blanks, half-title (scan 5). Scan 8: frontispiece, Bucke's photograph,
  signed "Faithfully yours, R. M. Bucke". Scan 9: title page (with the epigraph "Verily, verily I say unto thee, except a
  man be born anew he cannot see the kingdom of God"). Scan 10: "Copyright, 1901, by Innes & Sons".
- **Missing: the dedication, pp. v–vi.** The contents list "Dedication v", but this copy goes from p. iv (scan 10) to the
  Notice on p. vii (scan 11). The 1923 edition drops the dedication; Dutton's later printings reprint it as "Dedication
  from the first edition". It is supplied from the 1967 Dutton printing (Internet Archive `cosmicconsciousn0000rich`,
  scans 11–12, kept in `original/`), and the note on the text says so. Wording to be checked against sacred-texts.
- Scan 11: Notice (vii). Scans 13–20: "A List of Some of the Works Quoted and Referred to in this Volume" (ix–xvi), 208
  numbered works. Scans 21–22: Table of Contents (xvii–xviii).
- Scans 25–342: pp. 1–318, complete; the blank pages (scans 40, 74, 234) are the backs of pages before Parts II, III
  and V. Scans 343–346: endpapers and covers.
- Parts: I First Words (1); II Evolution and Devolution (17–), 3 chapters; III From Self to Cosmic Consciousness (51);
  IV Instances of Cosmic Consciousness (69–), 14 chapters (Gautama, Jesus, Paul, Plotinus, Mohammed, Dante, Las Casas,
  John Yepes, Francis Bacon, Behmen, Blake, Balzac, Whitman, Carpenter); V Additional — Some of Them Lesser, Imperfect,
  and Doubtful Instances (212–), 36 chapters, many under initials only; VI Last Words (303–318). No index.

## 3. Text
- The user runs the scan through ScanRead.AI (compacted with `tools/compact_for_ocr.py`). Compare it word by word with
  the Archive's OCR and Apple Vision (find_ocr_errors.py), then with sacred-texts (compare_retyped.py), keeping in mind
  that sacred-texts follows the 1923 text: its differences that match the 1923 OCR are Dutton's corrections, not errors.
- **Three sizes of type** (the Notice, p. vii): large for Bucke; medium for extracts from people with cosmic
  consciousness and writers about them, deliberately *without* quotation marks; small for parallel passages and comment.
  This is the book's main structural device and what the transcriptions lose. Find both smaller sizes by line pitch
  (find_small_print.py, from the hOCR) and set them as two distinct styles, explained in the note on the text.
- **References**: about 600 bracketed references such as "[67: 289]" (work 67 in the List of Works, page 289), and Bible
  ones by book, chapter and verse. Link each work number to its entry in the List, and the entry back.
- Footnotes (about 40): keep on their page and link both ways.
- Verse: much of it (Whitman, Carpenter, Blake, the Bible, the Bhagavad Gita): set line by line, checked against the scan.
- Italics from the slant of the type; small capitals by eye.

## 4. Tables and pictures
- The evolution table, pp. 24–25 (scans 48–49): worlds, species and languages in parallel. Set as an HTML table, with a
  crop of the scan as well if it will not reflow cleanly.
- The table of the faculties, p. 43 (scan 67), printed sideways: an HTML table (the dates each faculty appeared), and the
  scan turned upright.
- The frontispiece portrait with Bucke's signature: crop from the full-resolution page image.

## 5. Reader aids
- Linked contents, page markers with the printed numbers (roman and arabic) and a page list.
- The List of Works as a linked bibliography. No index is added (the book has none).
- Note on the text: edition, the missing dedication and where it comes from, the three types, the 1923 corrections
  (listed), and the rights.

## 6. Outputs
- EPUB (EPUBCheck clean) and a 6 × 9 PDF; a cover by Antigravity (`tools/make_cover.py`) after the user's approval;
  GitHub release; Archive.org item `cosmic-consciousness-1905-readers-edition`; library (Spirituality) and Kindle.
