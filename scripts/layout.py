"""Where each block of the OCR sits on the printed page, from the Internet Archive's hOCR.

The book is printed in three sizes of type (see its Notice): large for Bucke's own text, medium for the extracts from
the people he writes about, and small for comment and parallel passages. The ScanRead.AI OCR keeps none of this, nor
the line breaks of verse, nor which short lines are the ends of paragraphs. The Archive's hOCR has every printed line
with its position and its size, so each OCR block is matched to the printed lines it came from, word by word, and gets:

  size      "L", "M" or "S", from the height of its lines as a share of the width of the text
  lines     how many printed lines it spans
  indent    how far its first line is set in from the edge of its column (a share of the text width)
  hang      whether its later lines are set in further than its first (a long line of verse, turned over)
  gap       how far its last line stops short of the edge of its column
  centred   whether it is a single line set in the middle
  top       the top of its first line, and the height of a line, for finding the gaps between stanzas
"""
import html
import re
import statistics
from difflib import SequenceMatcher
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
HOCR = ROOT / "original" / "Cosmic Consciousness (1905) - Internet Archive hOCR.html"
WORD = re.compile(r"<[^>]+>|([A-Za-z0-9]+)")
LINE = re.compile(r'class="ocr_line"[^>]*bbox (\d+) (\d+) (\d+) (\d+); x_size ([\d.]+)(.*?)(?=class="ocr_line"|$)', re.S)

# The size of the type: the height of words that reach both above and below the line ("Kingdom", "body"), per 1,000
# of the width of the text. The small type measures about 20, the medium 24, the large 28. (The hOCR's own x_size is
# averaged over whole blocks of text, which mix the sizes.)
SMALL_BELOW, MEDIUM_BELOW = 22.0, 26.0
FULL = re.compile(r"(?=.*[A-Zbdfhkl])(?=.*[gjpqy]).{3,}")

_pages = None


def hocr_pages():
    """{scan page: [printed line]}. A line the hOCR runs across both columns of a two-column page is split in two
    at the gap between the columns."""
    global _pages
    if _pages is None:
        _pages = {}
        for leaf, page in enumerate(re.split(r'<div class="ocr_page"', HOCR.read_text(encoding="utf-8"))[1:]):
            raw = []
            for m in LINE.finditer(page):
                words = [(tuple(map(int, b.split())), html.unescape(t)) for b, t in
                         re.findall(r'class="ocrx_word"[^>]*bbox (\d+ \d+ \d+ \d+)[^>]*>([^<]*)<', m.group(6))]
                words = [(b, t) for b, t in words if t.strip()]
                if words:
                    raw.append((float(m.group(5)), words))
            if not raw:
                _pages[leaf] = []
                continue
            xs0 = sorted(b[0] for _, ws in raw for b, _ in ws)
            xs1 = sorted(b[2] for _, ws in raw for b, _ in ws)
            left, right = xs0[len(xs0) // 50], xs1[-1 - len(xs1) // 50]
            width = max(right - left, 1)
            # the hOCR's word boxes reach to the next word, so a gap between columns shows as a word far wider than
            # its letters: each word's box is cut back to the width of its letters
            per = sorted((b[2] - b[0]) / (len(t.strip()) + 0.6) for _, ws in raw for b, t in ws if len(t.strip()) > 2)
            cw = per[len(per) // 2] if per else 20
            for _, ws in raw:
                for k, (b, t) in enumerate(ws):
                    est = (len(t.strip()) + 0.6) * cw * 1.25
                    if b[2] - b[0] > est + 0.02 * width:
                        ws[k] = ((b[0], b[1], int(b[0] + est), b[3]), t)
            lines = []
            for xsize, ws in raw:
                cut = [k for k in range(1, len(ws)) if ws[k][0][0] - ws[k - 1][0][2] > 0.03 * width
                       and left + 0.3 * width < ws[k][0][0] < left + 0.8 * width]
                segs = [ws[:cut[0]], ws[cut[0]:]] if cut else [ws]
                for seg in segs:
                    x0, x1 = min(b[0] for b, _ in seg), max(b[2] for b, _ in seg)
                    y0, y1 = min(b[1] for b, _ in seg), max(b[3] for b, _ in seg)
                    size = xsize if not cut else (y1 - y0) / 1.17
                    heights = [(b[3] - b[1]) / width * 1000 for b, t in seg if FULL.fullmatch(t.strip())]
                    lines.append({"x0": x0, "y0": y0, "x1": x1, "y1": y1, "xs": size, "split": bool(cut),
                                  "heights": heights,
                                  "words": [w.lower() for _, t in seg for w in re.findall(r"[A-Za-z0-9]+", t)]})
            for l in lines:
                l["page_left"], l["page_width"] = left, width
            _pages[leaf] = lines
    return _pages


def columns(lines):
    """The text block's edges, and, on a page set in two columns, where the right-hand column starts."""
    left, width = lines[0]["page_left"], lines[0]["page_width"]
    right = left + width
    # lines of a side column start right of the middle and run to the right margin (a centred heading does not)
    rcol = [l["x0"] for l in lines if l["x0"] > left + 0.45 * width and l["x1"] > right - 0.08 * width]
    split = sorted(rcol)[len(rcol) // 10] if len(rcol) >= 3 else None
    lcol_right = right
    if split:
        lcol_right = split - 0.025 * width          # the left column ends at the gutter
    return left, right, width, split, lcol_right


def size_class(xs, width):
    """From the hOCR's x_size, where no word gives the height."""
    v = xs / width * 1000
    return "S" if v < 20.0 else "M" if v < 23.5 else "L"


def word_lines(pdf, text):
    """The words of the OCR text of a page, [(word, offset)], and for each the printed line it is on (an index into
    hocr_pages()[pdf]), or None."""
    lines = hocr_pages().get(pdf) or []
    words = [(m.group(1).lower(), m.start()) for m in WORD.finditer(text) if m.group(1)]
    line_of = [None] * len(words)
    if not lines:
        return words, line_of
    left, right, width, split, lcol_right = columns(lines)
    # the columns are matched one at a time: the OCR may give a side column's lines anywhere among the main text's
    streams = [[i for i, l in enumerate(lines) if not split or l["x0"] < split - 0.02 * width],
               [i for i, l in enumerate(lines) if split and l["x0"] >= split - 0.02 * width]]
    for stream in streams:
        tok, own = [], []
        for i in stream:
            for w in lines[i]["words"]:
                tok.append(w)
                own.append(i)
        if not tok:
            continue
        for op, i1, i2, j1, j2 in SequenceMatcher(None, [w for w, _ in words], tok, autojunk=False).get_opcodes():
            if op == "equal" or (op == "replace" and i2 - i1 == j2 - j1 and len(stream) == len(lines)):
                for k in range(i2 - i1):
                    if line_of[i1 + k] is None:
                        line_of[i1 + k] = own[j1 + k]
    return words, line_of


def column_breaks(pdf, text, run=10):
    """Offsets in the OCR text of a page where its words pass, within one paragraph, between the main text and the
    side column: the OCR sometimes runs a comment set beside the text into the paragraph it stands beside."""
    lines = hocr_pages().get(pdf) or []
    if not lines:
        return []
    split, width = columns(lines)[3], columns(lines)[2]
    if not split:
        return []
    words, line_of = word_lines(pdf, text)
    col = [None if l is None else lines[l]["x0"] >= split - 0.02 * width for l in line_of]
    out = []
    for k in range(1, len(words)):
        if col[k] is None or col[k - 1] is None or col[k] == col[k - 1]:
            continue
        before = [c for c in col[max(0, k - run):k] if c is not None]
        after = [c for c in col[k:k + run] if c is not None]
        a, b = lines[line_of[k - 1]], lines[line_of[k]]
        if abs(a["y0"] - b["y0"]) < 1.5 * (a["y1"] - a["y0"]):
            continue                    # the two halves of one printed line, cut at a wide space
        if len(before) >= run - 1 and len(after) >= run - 1 and all(c == col[k - 1] for c in before) \
                and all(c == col[k] for c in after) and "\n\n" not in text[words[k - 1][1]:words[k][1]]:
            at = words[k][1]
            para = text.rfind("\n\n", 0, at)
            if len(re.findall(r"\w+", text[para + 1:at])) < 3:
                continue                # a word or two into a paragraph: the OCR's word order, not a comment
            while at > 0 and text[at - 1] in "“‘\"'(":       # an opening quotation mark goes with the comment
                at -= 1
            out.append(at)
    return out


def block_layout(pdf, text, blocks):
    """For each block of a page (a (start, end) span of `text`), its layout as a dict, or None where the hOCR has no
    matching words."""
    lines = hocr_pages().get(pdf) or []
    if not lines:
        return [None] * len(blocks)
    left, right, width, split, lcol_right = columns(lines)
    words, line_of = word_lines(pdf, text)
    out = []
    k = 0
    for start, end in blocks:
        while k < len(words) and words[k][1] < start:
            k += 1
        idx = []
        j = k
        while j < len(words) and words[j][1] < end:
            if line_of[j] is not None:
                idx.append(line_of[j])
            j += 1
        if not idx:
            out.append(None)
            continue
        # the lines most of the block's words are on (a stray match elsewhere on the page is ignored)
        counts = {i: idx.count(i) for i in set(idx)}
        keep = sorted((i for i in counts if counts[i] >= 2 or len(counts) <= 2), key=lambda i: lines[i]["y0"])
        if not keep:
            keep = sorted(counts, key=lambda i: lines[i]["y0"])
        if split is not None:
            # the column most of the block's words are in (the OCR may have run a line of the other into it)
            right_words = sum(n for i, n in counts.items() if lines[i]["x0"] >= split - 0.02 * width)
            in_right = right_words * 2 > sum(counts.values())
            same = [i for i in keep if (lines[i]["x0"] >= split - 0.02 * width) == in_right]
            keep = same or keep
        first, last = lines[keep[0]], lines[keep[-1]]
        in_right = split is not None and first["x0"] >= split - 0.02 * width
        col_left = split if in_right else left
        col_right = right if in_right or not split or last["x1"] > lcol_right + 0.02 * width else lcol_right
        heights = sorted(h for i in keep for h in lines[i]["heights"])
        sizes = [size_class(lines[i]["xs"], width) for i in keep]
        by_xsize = max("LMS", key=sizes.count)
        if heights:
            # each measure misreads some pages (clipped word boxes; an x_size averaged with the other column): the
            # larger of the two is taken
            v = heights[len(heights) // 2]
            by_height = "S" if v < SMALL_BELOW else "M" if v < MEDIUM_BELOW else "L"
            size = min(by_height, by_xsize, key="LMS".index)
        else:
            size = by_xsize
        indent = (first["x0"] - col_left) / width
        gap = (col_right - last["x1"]) / width
        rest = [lines[i]["x0"] for i in keep[1:]]
        out.append({
            "size": size,
            "lines": len(keep),
            "indent": indent,
            "gap": gap,
            "hang": bool(rest) and min(rest) - first["x0"] > 0.02 * width,
            "centred": len(keep) == 1 and indent > 0.08 and gap > 0.08 and abs(indent - gap) < 0.12,
            "right": len(keep) <= 2 and indent > 0.3 and gap < 0.03 and not in_right,
            "side": in_right,
            "top": first["y0"],
            "pitch": statistics.median([b["y0"] - a["y0"] for a, b in zip(lines, lines[1:])
                                        if 0 < b["y0"] - a["y0"] < 0.08 * width] or [0.04 * width]),
            "width": width,
            "samples": len(heights),
        })
        k = j
    return out
