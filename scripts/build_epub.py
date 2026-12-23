#!/usr/bin/env python3
"""Build the Anamnesis Edition EPUB of *Cosmic Consciousness* (Richard Maurice Bucke; the 1905 printing of the 1901 edition).

    python3 scripts/build_epub.py      # writes build/Cosmic Consciousness.epub

Reads the ScanRead.AI OCR in original/, which is never edited, applies the scan-checked corrections in PROOFREADING,
and lays the text out from the Internet Archive's hOCR of the same scan (scripts/layout.py): which of the book's
three sizes of type each paragraph is in, where paragraphs begin, and which lines are verse.

Page numbers: the OCR's `<!-- Page N -->` markers are pages of the scan PDF. page_label() turns them into the printed
page numbers: pp. 1-318 are scans 25-342, and the front matter is numbered in roman.
"""
import html
import re
import sys
import uuid
import zipfile
from bisect import bisect_right
from datetime import datetime, timezone
from difflib import SequenceMatcher
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import layout  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
OCR = ROOT / "original" / "Cosmic Consciousness (1905) - OCR.md"
FIGURES = ROOT / "artwork" / "figures"
COVER = ROOT / "artwork" / "cover.jpg"
CSS = Path(__file__).resolve().parent / "book.css"
OUT = ROOT / "build" / "Cosmic Consciousness.epub"
BOOK_ID = "urn:uuid:" + str(uuid.uuid5(uuid.NAMESPACE_URL, "reader-edition/cosmic-consciousness/1905"))

# The Anamnesis Edition: its number (raise it for each release) and who prepared it
EDITION, EDITION_YEAR, EDITOR = "1.2", "2026", "Daniel Stout II"
REPO = "https://github.com/djstout/cosmic-consciousness"


# ---------------------------------------------------------------------------------------------------------------
# Pages
# ---------------------------------------------------------------------------------------------------------------

ROMAN = ["i", "ii", "iii", "iv", "v", "vi", "vii", "viii", "ix", "x", "xi", "xii", "xiii", "xiv", "xv", "xvi", "xvii",
         "xviii", "xix", "xx"]
FRONT_PAGES = {5: "i", 6: "ii", 9: "iii", 10: "iv", 11: "vii", 12: "viii", **{s: ROMAN[s - 5] for s in range(13, 23)}}
FIRST_TEXT, LAST_TEXT = 25, 342


def page_label(pdf):
    """The printed page number of a scan page. Pp. v-vi, the dedication, are missing from the scan."""
    if FIRST_TEXT <= pdf <= LAST_TEXT:
        return str(pdf - 24)
    return FRONT_PAGES.get(pdf)


PARTS = {
    "I": "First Words",
    "II": "Evolution and Devolution",
    "III": "From Self to Cosmic Consciousness",
    "IV": "Instances of Cosmic Consciousness",
    "V": "Additional—Some of Them Lesser, Imperfect and Doubtful Instances",
    "VI": "Last Words",
}
# Where each part and chapter begins: (part, chapter, scan page). Parts I, III and VI are not divided into chapters.
# Many chapters begin in the middle of a page; the build starts them at their "CHAPTER n." line.
STARTS = [("I", None, 25), ("II", 1, 41), ("II", 2, 43), ("II", 3, 69), ("III", None, 75)]
STARTS += [("IV", n, s) for n, s in enumerate([93, 105, 117, 125, 128, 133, 139, 142, 152, 173, 183, 189, 202, 220], 1)]
STARTS += [("V", n, s) for n, s in enumerate([235, 236, 238, 240, 240, 245, 246, 249, 252, 257, 259, 260, 261, 263, 264,
                                              265, 267, 268, 270, 271, 275, 279, 281, 281, 285, 286, 287, 288, 291, 297,
                                              299, 308, 310, 315, 321, 324], 1)]
STARTS += [("VI", None, 327)]


# ---------------------------------------------------------------------------------------------------------------
# Corrections, checked against the scan: (scan page, OCR text, corrected text). The OCR text must occur exactly
# once on that page.
# ---------------------------------------------------------------------------------------------------------------

PROOFREADING = [
    # part and chapter lines the OCR left out
    # the List of Works: "111." read as a Roman numeral (the book has no entries 13 and 118)
    (17, "\nIII. Longfellow", "\n111. Longfellow"),
    (125, "## Plotinus\n", "CHAPTER 4.\n\n## Plotinus\n"),
    (133, "## Dante\n", "CHAPTER 6.\n\n## Dante\n"),
    (279, "#### R. P. S\n", "CHAPTER 22.\n\n#### R. P. S.\n"),
    (235, "# ADDITIONAL", "PART V.\n\n# ADDITIONAL"),
    # pp. 71-91: the two columns of Gautama's Words and the sayings of Jesus, with their parallel passages and
    # comments, which the OCR ran together or lost their marks
    (95, "stand all minds, the passionate, the calm, wise, the concentrated, the ever-varying mean, the steadfast, the "
         "wavering, the free and the enslaved; give him the power to call to mind his various temporary states in days "
         "gone by; such as one birth, two births, three, four, five, ten, twenty, thirty,\n\n## Parallel Passages\n\n"
         "the angry, the peaceable, the deluded, the\n\nr, the lofty, the narrow, the sublime, the\n\n",
     "stand all minds, the passionate, the calm, the angry, the peaceable, the deluded, the wise, the concentrated, "
     "the ever-varying, the lofty, the narrow, the sublime, the mean, the steadfast, the wavering, the free and the "
     "enslaved; give him the power to call to mind his various temporary states in days gone by; such as one birth, "
     "two births, three, four, five, ten, twenty, thirty,\n\n"),
    (101, "\nWe have here the same point of view", "\n‡ We have here the same point of view"),
    (101, "\n\nWhitman has, and will always have", "\x0bWhitman has, and will always have"),
    (110, "kingdom of heaven; but whosoever", "kingdom of heaven;‡ but whosoever"),
    (110, "kingdom of heaven,|| but he", "kingdom of heaven,‖ but he"),
    (110, "cob in the kingdom of heaven; but the sons", "cob in the kingdom of heaven;¶ but the sons"),
    (110, "\nA man leading an ill life", "\n‡ A man leading an ill life"),
    (110, "☐ Let a man", "§ Let a man"),
    (110, "(among “those who are born of women”—distinguishing",
     "(among “those who are born of women”—distinguishing between those who are not and those who are “born anew”) "
     "there are none greater than John. But the least of those who have the Cosmic Sense is greater than he. From the "
     "days of John the kingdom of heaven had suffered violence (misinterpretation, etc.) in the person of Jesus."),
    (111, " between those who are not and those who are “born anew”) there are none greater than John. But the least "
          "of those who have the Cosmic Sense is greater than he. From the days of John the kingdom of heaven had "
          "suffered violence (misinterpretation, etc.) in the person of Jesus.", ""),
    (111, "\nThe antagonism between", "\n‡ The antagonism between"),
    (111, "\nIf possible a still more exact simile", "\n§ If possible a still more exact simile"),
    (112, 'his wife and "This face," says Whitman, "of a healthy, honest boy is the programme of all good" [193 : 355].',
     "his wife and"),
    (112, "[14:18:1].\n\n", '[14:18:1].\n\n"This face," says Whitman, "of a healthy, honest boy is the programme of '
                            'all good" [193 : 355].\n\n'),
    # p. 88: the marker stands before the saying; here it follows it, as the book's others do
    (112, "* It is easier for a camel to go through a needle's eye than for a rich man to enter into the kingdom of God [14 : 19 : 24].",
     "It is easier for a camel to go through a needle's eye than for a rich man to enter into the kingdom of God* [14 : 19 : 24]."),
    (113, "the kingdom of heaven is likened unto a certain king which made",
     "the kingdom of heaven† is likened unto a certain king which made"),
    (113, "unto them: Verily I say unto you that the\n\ndom of God before you [14:21:28-31]",
     "unto them: Verily I say unto you that the\n\npublicans and the harlots go into the kingdom of God before you [14:21:28-31]."),
    (113, "\n\npublicans and the harlots go into the king-\n\n", "\n\n"),
    (114, "\nThe Cosmic Sense does not come to the careless", "\n† The Cosmic Sense does not come to the careless"),
    (115, "for the kingdom of God's sake,", "for the kingdom of God's¶ sake,"),
    (115, "☿ Tries to enter", "§ Tries to enter"),
    (115, "\nMen with Cosmic Consciousness have generally", "\n¶ Men with Cosmic Consciousness have generally"),
    (119, 'As he journeyed it came to pass that he drew nigh unto Damascus : and suddenly\n\nthere shone round about him a light out of heaven : and he fell upon the earth and\n\nheard a voice saying unto him, Saul, Saul, why persecutest thou wr? And he said,\n\nWho art thou, Lord? And he said, I am Jesus whom thou persecutest : but rise and\n\nenter into the city, and it shall be told thee what thou must do. And the men that jour-\n\nneyed with him stood speechless, hearing the voice, but beholding no man. And Saul\n\narose from the earth ; and when his eyes were opened, he saw nothing ; and they led\n\nhim by the hand into Damascus. And he was three days without sight, and did neither\n\neat nor drink.\n\n## The second account runs as follows [18 : 22 : 6–11]:\n\nAnd it came to pass, that as I made my journey, and drew nigh unto Damascus,\n\nabout noon, suddenly there shown from heaven a great light round about me. And I\n\nfell unto the ground, and heard a voice saying unto me, Saul, Saul, why persecutest\n\nthou me? And I answered, Who art thou, Lord? And he said unto me, I am Jesus\n\nof Qazarath, whom thou persecutest: And they that were with me beheld indeed the\n\nlight, but they heard not the voice of him that spake to me. And I said, What shall I\n\ndo, Lord? And the Lord said unto me, Arise, and go into Damascus. And there it\n\nshall be told thee of all things which are appointed for thee to do. And when I could not\n\nsee for the glory of that light, being led by the hand of them that were with me, I\n\ncame into Damascus.\n\n## And the third account [18 : 26 : 12–18] is as follows :\n\nAs I journeyed to Damascus with the authority and commission of the chief priests,\n\nat midday, O king, I saw on the way a light from heaven, above the brightness of the\n\nsun, shining round about me and them that journeyed with me. And when we were all\n\nfallen to the earth I heard a voice saying unto me in the Hebrew language, Saul,\n\nSaul, why persecutest thou me? It is hard for thee to kick against the goad. And I said,\n\nWho art thou, Lord! And the Lord said, I am Jesus whom thou persecutest. But arise\n\nand stand upon thy feet; for to this end have I appeared unto thee, to appoint thee a minister and a\n\nwitness both of the things wherein thou hast seen me, and of things wherein I will appear unto\n\nthee; delivering thee from the people and from the Gentiles, unto whom I send thee, to open their\n\neyes, that they may turn from darkness to light, and from the power of Satan unto God.',
     'As he journeyed it came to pass that he drew nigh unto Damascus : and suddenly there shone round about him a light out of heaven : and he fell upon the earth and heard a voice saying unto him, \x17Saul, Saul, why persecutest thou me?\x18 And he said, Who art thou, Lord? And he said, \x17I am Jesus whom thou persecutest : but rise and enter into the city, and it shall be told thee what thou must do.\x18 And the men that journeyed with him stood speechless, hearing the voice, but beholding no man. And Saul arose from the earth ; and when his eyes were opened, he saw nothing ; and they led him by the hand into Damascus. And he was three days without sight, and did neither eat nor drink.\n\nThe second account runs as follows [18 : 22 : 6–11]:\n\nAnd it came to pass, that as I made my journey, and drew nigh unto Damascus, about noon, suddenly there shown from heaven a great light round about me. And I fell unto the ground, and heard a voice saying unto me, \x17Saul, Saul, why persecutest thou me?\x18 And I answered, Who art thou, Lord? And he said unto me, \x17I am Jesus of Nazareth, whom thou persecutest:\x18 And they that were with me beheld indeed the light, but they heard not the voice of him that spake to me. And I said, What shall I do, Lord? And the Lord said unto me, \x17Arise, and go into Damascus. And there it shall be told thee of all things which are appointed for thee to do.\x18 And when I could not see for the glory of that light, being led by the hand of them that were with me, I came into Damascus.\n\nAnd the third account [18 : 26 : 12–18] is as follows :\n\nAs I journeyed to Damascus with the authority and commission of the chief priests, at midday, O king, I saw on the way a light from heaven, above the brightness of the sun, shining round about me and them that journeyed with me. And when we were all fallen to the earth I heard a voice saying unto me in the Hebrew language, \x17Saul, Saul, why persecutest thou me? It is hard for thee to kick against the goad.\x18 And I said, Who art thou, Lord! And the Lord said, \x17I am Jesus whom thou persecutest. But arise and stand upon thy feet; for to this end have I appeared unto thee, to appoint thee a minister and a witness both of the things wherein thou hast seen me, and of things wherein I will appear unto thee; delivering thee from the people and from the Gentiles, unto whom I send thee, to open their eyes, that they may turn from darkness to light, and from the power of Satan unto God.\x18'),
    (129, '“Read!” said',
     '“\x17Read!\x18” said'),
    (129, '“Read!” repeated the angel, “in the name',
     '“\x17Read!\x18” repeated the angel, “\x17in the name'),
    (129, 'he knew not.”',
     'he knew not.\x18”'),
    (129, 'announced : "Oh, Mohammed',
     'announced : "\x17Oh, Mohammed'),
    (129, 'Angel Gabriel!"',
     'Angel Gabriel!\x18"'),
    (295, 'living, palpitation, light, and light.\n\ntating light, the brightness of which out-\n\nshone the brightness of the sun. Its glow,\n\nwarmth and tenderness filling the universe.\n\nThat infinite ocean was the eternal love,\n\nthe soul of nature and all one endless\n\nsmile!\n\nOutshone the brightness of the sun: "Above\n\nthe brightness of the sun," says Paul. Mohammed\n\nsaw "a flood of light of such intolerable\n\nsplendor that he swooned away." Yepes was for\n\nsome days partially blinded by it. In Dante\'s\n\nexperience, "On a sudden, day seemed to be\n\nadded to day, as if He who is able had adorned\n\ndazzled by "Another sun ineffable and all the\n\n\n\nthe heaven with another sun;" and Whitman was dazzled by "Another sun ineffable, and all the orbs I knew, and brighter, unknown orbs."',
     'living, palpitating light, the brightness of which outshone the brightness of the sun. Its glow, warmth and tenderness filling the universe. That infinite ocean was the eternal love, the soul of nature and all one endless smile!\n\nOutshone the brightness of the sun: "Above the brightness of the sun," says Paul. Mohammed saw "a flood of light of such intolerable splendor that he swooned away." Yepes was for some days partially blinded by it. In Dante\'s experience, "On a sudden, day seemed to be added to day, as if He who is able had adorned the heaven with another sun;" and Whitman was dazzled by "Another sun ineffable, and all the orbs I knew, and brighter, unknown orbs."'),
    (121, " can judge a (self conscious) man. *The merely self conscious man",
     " can judge a (self conscious) man.\n\n* The merely self conscious man"),
    (138, "\nThe desire for God leads", "\n§ The desire for God leads"),
    # p. 239-240: Pushkin's "Prophet", with lines the OCR doubled, and its notes run into the verse
    (263, "I was dragging myself through a gloomy forest *\n\nforest,*", "I was dragging myself through a gloomy forest,*"),
    (264, "Like a corpse I lay in the desert, * * The\n\nAnd the voice of God called me : lowing il\n\n"
          "Rise up, Prophet, and see, and under-\n\nstand ! † † Intel",
     "Like a corpse I lay in the desert,*\n\nAnd the voice of God called me:\n\nRise up, Prophet, and see, and understand!†"),
    # p. 82: the voice from heaven, which the book sets in blackletter
    (106, "saying Thou art my beloved Son, in thee I am well pleased.",
     "saying \x17Thou art my beloved Son, in thee I am well pleased\x18."),
    (15, 'Despite', 'Despine'),
    (59, 'advertised', 'adverted'),
    (148, 'are advertised to,', 'are adverted to,'),
    (148, 'are advertised to: Compare', 'are adverted to: Compare'),
    (71, 'statues', 'statures'),
    (73, "millennium's", 'millenniums'),
    (80, 'millennium', 'millenniums'),
    (29, 'millennium', 'millenniums'),
    (77, 'divine', 'divinest'),
    (95, 'internal', 'eternal'),
    (161, 'bacifronoh', 'bacifironoh'),
    (167, "imprisonment'd", 'imprison’d'),
    (194, 'olfactoryes', 'olfactories'),
    (200, 'of the abstractions,', 'of the abstractives,'),
    (230, 'am mere', 'a mere'),
    (270, 'doubtless', 'doubleness'),
    (298, 'typical', 'typal'),
    (312, 'religion despair—', 'religion despairs—'),
    (312, 'cand', 'candid'),
    (333, 'characterised', 'charactered'),
    (78, 'regarrd', 'regard'),
    (132, 'selt', 'self'),
    (136, 'Seakespeare', 'Shakespeare'),
    (33, 'accom- dated', 'accommodated'),
    (33, 'ge- erally', 'generally'),
    (240, 'moulderied', 'mouldered'),
    (26, 'pos- sessed', 'possessed'),
    (26, 'fac- ulty', 'faculty'),
    (96, 'births; his births in many an eon of renovation; in many an eon of both\n\nforty, fifty, a hundred, a thousand or a hun\n\neon of renovation ; in many an eon of both\n\n',
     'births; his births in many an eon of renovation ; in many an eon of both\n\n'),
    (100, '(Sammaparibbājanīva Sutta).\n\nNirvâna (Sammaparibbajaniya Sutta). What',
     '(Sammaparibbājanīya Sutta).\n\nWhat'),
    (100, 'summum bonum, which is a blissful holy state.\n\nmum bonum, which is a blissful holy state, a moral',
     'summum bonum, which is a blissful holy state, a moral'),
    (125, 'from my retire-\n\nalone I am unable to debar from my retirement.',
     'from my retirement.'),
    (179, 'will be re-\n\nMaster.—When thou standest still from hearing, seeing and speaking will be revealed',
     'will be revealed'),
    (187, 'science [95 : 176]. nite dawns upon him ” [5 : 144]. “The audit of nature, though delayed, must be answered, and her quietus is to render thee ” [Cosmic Consciousness] [176 : 126].</td>',
     'science [95 : 176].</td>'),
    (200, 'The perfection of\n\nstanding of others. The perfection of the inward',
     'The perfection of the inward'),
    (102, "'l'etat de celui qui\n",
     "'l'etat de celui qui est affranchi de la douleur,' ou 'l' etat dans lequel on se trouve quand on est ainsi affranchi'\" [29 : 17].\n"),
    (67, '<div style="text-align: center;">PSYCHOGENESIS OF MAN—ILLUSTRATED BY A FEW FACULTIES</div>',
     "# PSYCHOGENESIS OF MAN—ILLUSTRATED BY A FEW FACULTIES"),
    (91, "Age at Illumina-tion", "Age at Illumination"),
    (99, ' Guatama had', ' Gautama had'),
    (116, 'Guatama', 'Gautama'),
    (294, 'Guatama', 'Gautama'),
    (334, 'Guatama', 'Gautama'),
    (119, 'there shown from', 'there shone from'),
    (115, 'gathering were', 'gathering where'),
    (120, 'not’ be obedient', 'not be obedient'),
    (132, "The suddenness and unexpectedness of the on-\n\ncoming of Cosmic Consciousness is noted in the\n\nwritings of nearly all of those who have experi-\n\nenced illumination. \"That day—the day of de-\n\nliverance—shall come to you in what place you\n\nknow not; it shall come, but you know not the\n\ntime. In the pulpit",
     "The suddenness and unexpectedness of the oncoming of Cosmic Consciousness is noted in the writings of nearly all of those who have experienced illumination. \"That day—the day of deliverance—shall come to you in what place you know not; it shall come, but you know not the time. In the pulpit"),
    (132, "and an adornment, and Insignificance of the merely self conscious life.\n\nsomething to boast", "and an adornment, and something to boast"),
    (132, "then they become but grit [153 : 268].", "then they become but grit [153 : 268].\n\nInsignificance of the merely self conscious life."),
    # Pascal's amulet (a footnote over pp. 227-228): one note, laid out line by line by amulet_html()
    (251, '* Lelut [112a : 154] gives the exact words of the amulet, their form and arrangement, as follows\n\n<div style="text-align: center;"><img src="https://files.linnk.ai/translated/f3a56146-177a-4e37-9af9-084427104318/images/1f7038a2_img_in_image_box_437_753_520_838.jpg" alt="Image" width="8%" /></div>\n\n\nL\'an de grace 1654\n\nLundy 23ᵉ novbre jour de St Clement\n\nPape et m. et autres au martirologe Romain\n\nveille de St. Crisogone m. et autres, etc. . .\n\nDepuis environ dix heures et demi du soir\n\njusques environ minuit et demi.\n\nFEU\n\nDieu d\'Abraham. Dieu d\'Isaac. Dieu de Jacob\n\nnon des philosophes et des savans\n\nCertitude joye certitude, sentiment, veue joye paix.\n\nDieu de Jésus christ\n\nDeum meum et Deum vestrum\n\nDeum meum et Deum vestrum\n\nJeh. 20. 17.\n\nTon Dieu sera mon Dieu. Ruth.\n\nOubly du monde et de tout hormis Dieu\n\nIl ne se trouve que par les voyes enseignées\n\ndans l\'Evangile. Grandeur de l\'ame humaine.\n\nPère juste, le monde ne t\'a point\n\nconnu. mais je t\'ai connu. Jeh. 17\n\nJoye, joye, joye, et pleurs de joye\n\nJe m\'en suis separé',
     "* Lelut [112a : 154] gives the exact words of the amulet, their form and arrangement, as follows\x0b+\x1d=c L'an de grace 1654\x1dLundy 23ᵉ novᵇʳᵉ jour de Sᵗ Clement\x1dPape et m. et autres au martirologe Romain\x1dveille de St. Crisogone m. et autres, etc. . .\x1dDepuis environ dix heures et demi du soir\x1djusques environ minuit et demi.\x1d=f FEU\x1dDieu d'Abraham. Dieu d'Isaac. Dieu de Jacob\x1d=i non des philosophes et des savans\x1dCertitude joye certitude, sentiment, veue joye paix.\x1d=i ^Dieu de Jésus christ^\x1dDeum meum et Deum vestrum\x1d=I Jeh. 20. 17.\x1dTon Dieu sera mon Dieu. Ruth.\x1dOubly du monde et de tout hormis ^Dieu^\x1d=o Il ne se trouve que par les voyes enseignées\x1ddans l'Evangile. ^Grandeur de l'ame humaine.^\x1d=o Père juste, le monde ne t'a point\x1d=I connu. mais je t'ai connu. Jeh. 17\x1dJoye, joye, joye, et pleurs de joye_\x1dJe m'en suis separé_\x1dDereliquerunt me fontem aquæ vivæ_\x1dmon Dieu me quitterez vous_\x1dque je n'en sois pas separé éternellement.\x1d-\x1dCette est la vie éternelle qu'ils te connaissent\x1dSeul vray Dieu et celuy que tu as envoyé\x1d^Jésus christ^_\x1d^Jésus christ^_\x1dJe m'en suis separé {je l'ay fuy renoncé, crucifé,}\x1dque je n'en sois jamais separé_\x1dIl ne se conserve que par les voyes ensignées\x1ddans l'Evangile\x1d^Renonciation totale et douce^_\x1dSoûmission totale à ^Jésus christ^ et à mon ^Directeur.^\x1déternellement en joye pour un jour d'exercice sur la terre\x1dnon obliviscar sermones tuos. Amen.\x1d+r"),
    (252, "Dereliquerunt me fontem aquæ vivæ\n\nmon Dieu me quitterez vous\n\nque je n'en sois pas separé éternellement.\n\nCette est la vie éternelle qu'ils te connaissent\n\nSeul vray Dieu et celuy que tu as envoyé\n\nJésus christ\n\nJésus christ\n\nJe m'en suis separé je l'ay fuy renoncé, crucifé,\n\nque je n'en sois jamais separé\n\nIl ne se conserve que par les voyes ensignées\n\ndans l'Evangile\n\nRenonciation totale et douce\n\nSoûmission totale à Jésus christ et à mon Directeur.\n\néternellement en joye pour un jour d'exercice sur la terre\n\nnon obliviscar sermones tuos. Amen.\n\n𭛘", ""),
    (126, 'will agee with', 'will agree with'),
    (126, 'whose steam flows', 'whose stream flows'),
    (97, 'That one (the self), though never stirring, is swifter than thought. The senses never\n\nreached it, it walked before them. Though standing still, it overtakes the others who\n\nare running. The moving spirit bestows powers upon it. It stirs and it stirs not. It is\n\nfar and likewise near. It is inside of all\n\nthis and it is outside of all this. "The sense is a sense that one is those objects\n\nthis and it is outside of all this.\n\nAnd he who beholds all beings in the\n\nself and the self in all beings, he never\n\nturns away from it. When to a man who\n\n“The sense is a sense that one is those objects\n\nand things and persons, that one perceives, and\n\nthe whole universe” [62].\n\nunderstands, the self has become all things, what sorrow, what trouble can there be to him who once beheld that unity [150 : 311]?',
     'That one (the self), though never stirring, is swifter than thought. The senses never reached it, it walked before them. Though standing still, it overtakes the others who are running. The moving spirit bestows powers upon it. It stirs and it stirs not. It is far and likewise near. It is inside of all this and it is outside of all this.\n\nAnd he who beholds all beings in the self and the self in all beings, he never turns away from it. When to a man who understands, the self has become all things, what sorrow, what trouble can there be to him who once beheld that unity [150 : 311]?\n\n"The sense is a sense that one is those objects and things and persons, that one perceives, and the whole universe" [62].'),
    (243, '"In vain the speeding or shyness,\n\nIn vain objects stand leagues off and assume manifold shapes” [193 : 54].\n\n"I but use you a minute, then I resign you,\n\nstallion,\n\nWhy do I need your paces when I myself out-gallon them?\n\nEven as I stand or sit passing faster than you"\n\n[193:55].\n\n"What is commonest, cheapest, meanest, easiest, is Me" [193 : 39].\n\n"Will you seek afar off? You surely come back at last" [193 : 175].\n\nHe who gets as his own all under heaven does so by giving himself no trouble (with that end). If one takes trouble (with that end) he is not equal to getting as his own all under heaven [166:90].\n\n“To see no possession but you may possess it, enjoying all without labor or purchase, abstracting the feast yet not abstracting one particle of it,\n\n\n\nTo take the best of the farmer\'s farm and the rich\n\nman\'s elegant villa, and the chaste blessings\n\nof the well married couple, and the fruits of\n\norchards and the flowers of gardens,\n\nTo gather the minds of men out of their brains,\n\nthe love out of their hearts” [193 : 127].',
     '"In vain the speeding or shyness,\n\nIn vain objects stand leagues off and assume manifold shapes" [193 : 54].\n\n"I but use you a minute, then I resign you, stallion,\n\nWhy do I need your paces when I myself out-gallop them?\n\nEven as I stand or sit passing faster than you" [193 : 55].\n\n"What is commonest, cheapest, meanest, easiest, is Me" [193 : 39]. "Will you seek afar off? You surely come back at last" [193 : 175].\n\nHe who gets as his own all under heaven does so by giving himself no trouble (with that end). If one takes trouble (with that end) he is not equal to getting as his own all under heaven [166 : 90].\n\n"To see no possession but you may possess it, enjoying all without labor or purchase, abstracting the feast yet not abstracting one particle of it,\n\nTo take the best of the farmer\'s farm and the rich man\'s elegant villa, and the chaste blessings of the well married couple, and the fruits of orchards and the flowers of gardens,\n\nTo gather the minds of men out of their brains, the love out of their hearts" [193 : 127].'),
    (168, "What is your substance, whereof are you made, That millions of strange shadows on you tend? Since every one hath, every one, one shade, And you, but one, can every shadow lend. Describe Adonis, and the counterfeit Is poorly imitated after you; On Helen's cheek all art of beauty set, And you in Grecian tires are painted new: Speak of the spring, and foison of the year; The one doth shadow of your beauty show, The other as your bounty doth appear; And you in every blessed shape we know.\n\nIn all external grace you have some part,\n\nBut you like none, none you, for constant heart.",
     "\x10MWhat is your substance, whereof are you made,\nThat millions of strange shadows on you tend?\nSince every one hath, every one, one shade,\nAnd you, but one, can every shadow lend.\nDescribe Adonis, and the counterfeit\nIs poorly imitated after you;\nOn Helen's cheek all art of beauty set,\nAnd you in Grecian tires are painted new:\nSpeak of the spring, and foison of the year;\nThe one doth shadow of your beauty show,\nThe other as your bounty doth appear;\nAnd you in every blessed shape we know.\n\x0fIn all external grace you have some part,\n\x0fBut you like none, none you, for constant heart."),
    (168, "If there be nothing new, but that which is Hath been before, how are our brains beguil'd, Which, laboring for invention, bears amiss The second burden of a former child! O that record could with a backward look, Even of five hundred courses of the sun, Show me your image in some antique book, Since mind at first in character was done! That I might see what the old world could say",
     "\x10MIf there be nothing new, but that which is\nHath been before, how are our brains beguil'd,\nWhich, laboring for invention, bears amiss\nThe second burden of a former child!\nO that record could with a backward look,\nEven of five hundred courses of the sun,\nShow me your image in some antique book,\nSince mind at first in character was done!\nThat I might see what the old world could say"),
    (169, 'To this composed wonder of your frame; Whether we are mended, or whether better they, Or whether revolution be the same.\n\nO, sure I am, the wits of former days\n\nTo subjects worse have given admiring praise.',
     "\x10MTo this composed wonder of your frame;\nWhether we are mended, or whether better they,\nOr whether revolution be the same.\n\x0fO, sure I am, the wits of former days\n\x0fTo subjects worse have given admiring praise."),
    (244, 'So it is that the “Whosoever would become great among you shall be your minister; and whoseever would be first among you shall be your servant” [14 : 20 : 26].',
     'So it is that the\n\n“Whosoever would become great among you shall be your minister; and whosoever would be first among you shall be your servant” [14 : 20 : 26].'),
    (115, "can a man be born when he is old? Can he enter a second time into his mother's",
     ''),
    (115, "Nicodemus saith unto Him: How can a man be born when he is old? Can", "Nicodemus saith unto Him: How can a man be born when he is old? Can he enter a second time into his mother's"),
    (116, 'towards Cosmic Consciouness', 'towards Cosmic Consciousness'),
    (262, 'alound', 'aloud'),
    (55, 'assersion', 'assertion'),
    (154, 'Balac', 'Balzac'),
    (106, 'Bathlehem', 'Bethlehem'),
    (133, 'Boccacchio', 'Boccaccio'),
    (285, 'bossibly', 'possibly'),
    (48, 'circumstrnces', 'circumstances'),
    (26, 'cosciousness', 'consciousness'),
    (79, 'delares', 'declares'),
    (320, 'derison', 'derision'),
    (227, 'fourth-dimentional', 'fourth-dimensional'),
    (48, 'eleborately', 'elaborately'),
    (132, 'etenrty', 'eternity'),
    (121, 'forordained', 'foreordained'),
    (139, 'Hispanolia', 'Hispaniola'),
    (78, 'occurred iis', 'occurred is'),
    (304, 'inevitabe', 'inevitable'),
    (110, 'knashing', 'gnashing'),
    (160, 'Macauley', 'Macaulay'),
    (298, 'Ningara', 'Niagara'),
    (118, 'occurence', 'occurrence'),
    (218, 'Optomist', 'Optimist'),
    (191, 'pseudonymn', 'pseudonym'),
    (183, 'Rothchilds', 'Rothschilds'),
    (224, 'seemep', 'seemed'),
    (227, 'uncerimoniously', 'unceremoniously'),
    (220, 'vickar', 'vicar'),
    (122, 'wisnom', 'wisdom'),
    (99, 'withold', 'withhold'),
    (99, 'copius', 'copious'),
    (290, 'acceticism', 'asceticism'),
    (290, 'Gautaman', 'Gautama'),
    (55, 'Hohngren’s', 'Holmgren’s'),
    (14, 'Deuziene', 'Deuxième'),
    (295, 'joyus', 'joyous'),
    (111, 'arbitor', 'arbiter'),
    (123, 'nct', 'not'),
    (310, 'Trubel', 'Traubel'),
    (81, 'Shake-peare', 'Shakespeare'),
    (200, 'exemps', 'exempts'),
    (122, 'profiteh', 'profiteth'),
    (64, 'Thouands', 'Thousands'),
    (125, 'prisonhouse', 'prison-house'),
    (102, "Beal's compre", "Beal's compre-"),
    # side comments the OCR left out, and a clause it dropped
    (185, "Happiness is one of the marks of the Cosmic Sense.\n\n“Divine am I,” says Whitman, “inside and out” [193 : 49].",
     "“Divine am I,” says Whitman, “inside and out” [193 : 49].\n\n“I conned old times,” says Whitman; “I sat studying "
     "at the feet of the great masters, now if eligible O that the great masters might return and study me” [193 : 20]."
     "\n\nHappiness is one of the marks of the Cosmic Sense."),
    (273, "this day have I begotten Needs no comment; is simply a statement of the definiteness of the new birth—that is, "
     "of the oncoming of Cosmic Consciousness.\n\n\n\nthee.”", "this day have I begotten thee.”"),
    (273, "[132 : 23].\n", "[132 : 23].\n\nNeeds no comment; is simply a statement of the definiteness of the new "
     "birth—that is, of the oncoming of Cosmic Consciousness.\n\n"),
    (120, "Christ* Fourteen years ago (whether in the\n\nbody I know not; God knoweth) such a one\n\nI know such a man (whether in the body\n\nknoweth)",
     "Christ* Fourteen years ago (whether in the body I know not or whether out of the\n\nbody I know not; God knoweth) "
     "such a one caught up even to the third heaven. And\n\nI know such a man (whether in the body or apart from the body "
     "I know not; God\n\nknoweth)"),
    # the comment on "when out of doors", which the OCR ran into the middle of a sentence
    (296, 'so that When out of doors: So Carpenter [56] tells us that in transcribing the thoughts and emotions of the Cosmic Sense he found it “necessary to write in the open air,” for he says: “What I sought to convey refused itself from me within doors.” So also the Cosmic Sense, speaking through Whitman, says [193:75]: “I will never translate myself at all only to him or to her who privately stays with me in the open air.”\n\n\n\nthough', 'so that though'),
    (296, 'To something outside myself?\n\n', 'To something outside myself?\n\nWhen out of doors: So Carpenter [56] tells us that in transcribing the thoughts and emotions of the Cosmic Sense he found it “necessary to write in the open air,” for he says: “What I sought to convey refused itself from me within doors.” So also the Cosmic Sense, speaking through Whitman, says [193:75]: “I will never translate myself at all only to him or to her who privately stays with me in the open air.”\n\n'),
    (187, "There exist in that eternal world we see", "There exist in that eternal world the permanent realities of "
     "everything which we see"),
    (242, "I alone am dull and confused. I seem to be\n", "I alone am dull and confused. I seem to be\n\n\x10S“Behold "
     "this swarthy face, these gray eyes,\nThis beard, the white wool unclipt upon my neck,\nMy brown hands and the "
     "silent manner of me without charm” [193 : 105].\n"),
    (272, "which two states are as separate and distinct from each other as sheep are from goats [132 : 13].\n",
     "which two states are as separate and distinct from each other as sheep are from goats [132 : 13].\n\nThe same "
     "misconception is universal, or almost universal, to-day. To every man who has had the smallest flash of Cosmic "
     "Consciousness this is as clear as day. “Unless your righteousness,” says Jesus, “shall exceed the righteousness "
     "of the scribes and Pharisees.” And he does not mean to exceed in degree, but in kind. “Except a man be born "
     "anew.” “If any man is in Christ he is a new creature”—not the old creature bettered, but another, a new, "
     "creature.\n\n"),
    (272, "consciously crying “Father” with certitude [132 : 19].\n", "consciously crying “Father” with certitude "
     "[132 : 19].\n\nHere again is a distinct and absolute mark proving the writer to have had the Cosmic Sense. No "
     "merely self conscious man knows of God as he knows of mundane matters of fact. Every Cosmic Conscious man does "
     "so. He knows by actual inward vision just as he knows (by self consciousness) that he is a distinct entity.\n"),
    # the rest of the footnote on Nirvâna, which the OCR left out (ten lines across the foot of the page)
    (102, "the knowledge of the law after\n", "the knowledge of the law after the attaining of Nirvâna [164 : 125]. And again: "
     "\"Nirvâna is a consequence of understanding that all things are equal\" [164 : 129]. Once more: \"There is no real "
     "Nirvâna without all-knowingness (Cosmic Consciousness); try to reach this\" [164 : 140]. Also, Gautama speaks of "
     "himself as having explained in this world the perfect law, of having conducted to Nirvâna innumerable persons "
     "[30 : 179]. If he explained the perfect law and conducted to Nirvâna while still living he must certainly have "
     "reached Nirvâna himself during his life. Gautama also addresses himself to men who have reached Nirvâna. How "
     "could he do so if Nirvâna was annihilation? The words of Burnouf's translation are: \"Je m'adresse á tous ces "
     "Çravakas, aux hommes qui sont parvenus á l'etat de Pratyêkabuddha, á ceux qui ont éte établis par moi dans le "
     "Nirvâna, á ceux qui sont entièrement délivrés de la succession incessante des douleurs\" [30 : 22]. So, too, "
     "Sariputra, thanking and praising Gautama, says: \"To-day I have reached Nirvâna\"—\"Aujour d'hui ô Bhagavat, j'ai "
     "acquis le Nirvâna.\" Nirvâna, therefore, is certainly something which a man may acquire and still go on living.\n"),
    (187, 'I do not behold out-', 'I do not behold out-'),
    (188, 'behold outward creation', 'ward creation'),
    (295, 'This shadowy�uruality of external things.', ''),
    (328, 'piness, it appeared as though all such natural movement existed no longer—a higher power had displaced and occupied “What others give as duties I give as living impulses (shall I give the heart’s action as a duty ?)” [193 : 190].',
     'piness, it appeared as though all such natural movement existed no longer—a higher power had displaced and occupied\n\n“What others give as duties I give as living impulses (shall I give the heart’s action as a duty?)” [193 : 190].'),
    (232, "Lo! What mortal eye hath not seen nor\n\near heard—\n\nA suggestion of what the Cosmic Sense shows\n\nhim.\n\nAll sorrow finished—the deep, deep ocean\n\nof joy opening within—the surface sparkling.\n\nThe myriad-formed disclosed, each one and all, all things that are, transfigured—\n\nBeing filled with joy, hardly touching the ground, reaching cross-shaped with out-stretched arms to the stars, along of the mountains and the forests, habitation of innumeral creatures, singing, joy unending—\n\nAs the sun on a dull morning breaking through the clouds—so from behind the sun another sun, from within the body another body—these shattered falling—\n\nLo! now at last or yet awhile in due time to behold that which ye have so long sought— O eyes no wonder you are intent [61 : 200].\n\nThat day—the day of deliverance—shall As it came to him so shall it come to others.\n\ncome to you in what place you\n\nknow not; it shall come but you\n\nknow not the time.\n\nIn the pulpit while you are preaching the Almost literally true of Las Casas.\n\nsermon, behold! Suddenly the ties\n\nand bands—in the cradle, in the coffin, cerements and swathing-clothes—shall drop off;\n\nIn the prison One shall come; and the chains which are stronger than iron, the fetters harder than steel, shall dissolve—you shall go free forever.\n\nIn the sick room, amid life-long suffering and tears and weariness, there shall be a sound of wings—and you shall know that the end is near—\n\n(O loved one arise, come gently with me—be not too eager—lest joy itself should undo you.)\n\nIn the field with the plow and the chain-harrow; by the side of your horse in the stall;\n\nIn the brothel amid indecency and idleness and repairing your and your companions' dresses ;\n\nIn the midst of fashionable life, in making and receiving morning calls, in idleness, and arranging knick-knacks in your drawing-room—even there who knows?\n\nIt shall duly, at the appointed hour, come [61 : 231].\n\nThere is no peace except where I am, The Cosmic Sense speaks.\n\nsaith the Lord—\n\nThough you have health—that which is called health—yet without me it is only the fair covering of disease ;\n\nThough you have love, yet if I be not between and around the lovers, is their love only torment and unrest;\n\nThough you have wealth and friends and home—all these shall come and go—there is nothing stable or secure, which shall not be taken away.",
     "\x10MLo! What mortal eye hath not seen nor ear heard—\nAll sorrow finished—the deep, deep ocean of joy opening within—the surface sparkling.\nThe myriad-formed disclosed, each one and all, all things that are, transfigured—\nBeing filled with joy, hardly touching the ground, reaching cross-shaped with outstretched arms to the stars, along of the mountains and the forests, habitation of innumeral creatures, singing, joy unending—\nAs the sun on a dull morning breaking through the clouds—so from behind the sun another sun, from within the body another body—these shattered falling—\nLo! now at last or yet awhile in due time to behold that which ye have so long sought—\nO eyes no wonder you are intent [61 : 200].\n\nA suggestion of what the Cosmic Sense shows him.\n\n\x10MThat day—the day of deliverance—shall come to you in what place you know not; it shall come but you know not the time.\nIn the pulpit while you are preaching the sermon, behold! Suddenly the ties and bands—in the cradle, in the coffin, cerements and swathing-clothes—shall drop off;\nIn the prison One shall come; and the chains which are stronger than iron, the fetters harder than steel, shall dissolve—you shall go free forever.\nIn the sick room, amid life-long suffering and tears and weariness, there shall be a sound of wings—and you shall know that the end is near—\n(O loved one arise, come gently with me—be not too eager—lest joy itself should undo you.)\nIn the field with the plow and the chain-harrow; by the side of your horse in the stall;\nIn the brothel amid indecency and idleness and repairing your and your companions' dresses;\nIn the midst of fashionable life, in making and receiving morning calls, in idleness, and arranging knick-knacks in your drawing-room—even there who knows?\nIt shall duly, at the appointed hour, come [61 : 231].\n\nAs it came to him so shall it come to others. Almost literally true of Las Casas.\n\n\x10MThere is no peace except where I am, saith the Lord—\nThough you have health—that which is called health—yet without me it is only the fair covering of disease;\nThough you have love, yet if I be not between and around the lovers, is their love only torment and unrest;\nThough you have wealth and friends and home—all these shall come and go—there is nothing stable or secure, which shall not be taken away.\n\nThe Cosmic Sense speaks."),
]

# Passages to take out, from the first text to the second, both included
CUT = [
    # the ends of two long footnotes, given whole on the page where they begin (see DROPPED_FOOTNOTES)
    (106, "fix either the birthday", "thirty-five years of age at illumination."),
    (329, "rise of themselves from the floor", "sent to an asylum."),
]

# Misprints in the book, which the OCR silently corrected. The edition keeps them, as printed (see
# proofreading/book-errors.md); set KEEP_MISPRINTS to False to print the corrected forms instead.
KEEP_MISPRINTS = False
MISPRINTS = [
    (25, 'Cosmic Consciousness, then', 'Cosmic Conciousness, then'),
    (19, 'Sutta. Translated from', 'Sutta. Translalated from'),
    (29, 'millenniums', 'milleniums'),
    (57, 'Knowledge', 'Knoweledge'),
    (60, 'analogous', 'analagous'),
    (78, 'occurred', 'occured'),
    (88, 'Mahabharata', 'Mahabbharata'),
    (95, 'eternal', 'enternal'),
    (101, 'That new individual', 'That new individval'),
    (103, 'the Sanskrit Parinirvâna', 'the Sanskirt Parinirvâna'),
    (117, 'usually', 'usualy'),
    (120, 'which utterances,', 'which utterences,'),
    (125, 'already', 'alreads'),
    (136, 'than', 'then'),
    (140, 'honorable', 'hohorable'),
    (155, '(especially the', '(epecially the'),
    (188, 'ultimately', 'altimately'),
    (197, 'toujours', 'toujour'),
    (200, 'But', 'Bnt'),
    (210, 'illumination', 'illlumination'),
    (223, 'is only the', 'is onlly the'),
    (244, 'complications', 'cemplications'),
    (248, 'twilight', 'twlight'),
    (253, 'philosophy', 'philsophy'),
    (292, 'inevitable', 'ineviteble'),
    (296, 'attempts', 'attemps'),
    (297, 'impression', 'impresson'),
    (301, 'the Biblical record', 'the Biblcal record'),
    (303, 'weaknesses', 'weakenesses'),
    (305, 'delirium', 'delirum'),
    (306, 'shadow', 'shodow'),
    (311, 'second experience (April', 'second experence (April'),
    (327, 'the present, who', 'the pressent, who'),
    (330, 'felt myself going', 'felt myselt going'),
    (338, 'anesthesia', 'anesthesis'),
    (78, 'regard', 'rega rd'),
    (132, 'self', 'selt'),
    (136, 'Shakespeare', 'Seakespeare'),
    (33, 'accommodated', 'accomo-dated'),
    (139, 'descended', 'dscended'),
    (99, 'Gautama had', 'Guatama had'),
    (116, 'of Gautama, were', 'of Guatama, were'),
    (294, 'of Gautama, the', 'of Guatama, the'),
    (334, 'of Gautama or', 'of Guatama or'),
    (119, 'there shone from', 'there shown from'),
    (115, 'gathering where', 'gathering were'),
    (126, 'will agree with', 'will agee with'),
    (126, 'whose stream flows', 'whose steam flows'),
    (244, "and whosoever would be first", "and whosever would be first"),
    (116, 'towards Cosmic Consciousness', 'towards Cosmic Consciouness'),
    (262, 'wept aloud like', 'wept alound like'),
    (55, 'assertion', 'assersion'),
    (154, 'Balzac', 'Balac'),
    (106, 'Bethlehem', 'Bathlehem'),
    (133, 'Boccaccio', 'Boccacchio'),
    (285, 'possibly', 'bossibly'),
    (48, 'circumstances', 'circumstrnces'),
    (26, 'self consciousness is built', 'self cosciousness is built'),
    (79, 'declares', 'delares'),
    (320, 'derision', 'derison'),
    (227, 'fourth-dimensional', 'fourth-dimentional'),
    (48, 'elaborately', 'eleborately'),
    (132, 'of eternity!', 'of etenrty!'),
    (121, 'foreordained', 'forordained'),
    (139, 'Hispaniola', 'Hispanolia'),
    (78, 'occurred is', 'occurred iis'),
    (304, 'and inevitable end', 'and inevitabe end'),
    (110, 'gnashing', 'knashing'),
    (160, 'Macaulay', 'Macauley'),
    (298, 'Niagara', 'Ningara'),
    (118, 'occurrence', 'occurence'),
    (218, 'Optimist', 'Optomist'),
    (191, 'the pseudonym of', 'the pseudonymn of'),
    (183, 'Rothschilds', 'Rothchilds'),
    (224, 'seemed', 'seemep'),
    (227, 'unceremoniously', 'uncerimoniously'),
    (220, 'vicar', 'vickar'),
    (122, 'For the wisdom of this', 'For the wisnom of this'),
    (99, 'withhold', 'withold'),
    (99, 'copious', 'copius'),
    (290, 'asceticism', 'acceticism'),
    (290, 'Gautama', 'Gautaman'),
    (55, 'Holmgren’s', 'Hohngren’s'),
    (14, 'Deuxième', 'Deuziene'),
    (295, 'joyous', 'joyus'),
    (111, 'arbiter', 'arbitor'),
    (123, 'saith not ‘Ye dead', 'saith nct ‘Ye dead'),
    (310, 'Horace Traubel', 'Horace Trubel'),
    (81, 'Shakespeare', 'Shake-peare'),
    (188, "I do not behold outward creation", "I do not behold out- / behold outward creation"),
    (64, "Thousands of years", "Thouands of years"),
]

# Words the OCR hyphenated or joined wrongly
WORD_FIXES = {
    "receipts": "recepts",         # Romanes's word for a simple idea, which the OCR took for "receipts"
    "pageination": "pagination", "plagination": "pagination", "paginaion": "pagination",
    # words broken at a line end and left apart where a column break fell
    "compre hensive": "comprehensive", "commo-tion": "commotion", "composi-tions": "compositions",
    "cir cumstances": "circumstances", "equa-ble": "equable", "re-flected": "reflected", "jug glers": "jugglers",
    "potenti ality": "potentiality", "recogniz able": "recognizable", "separa tion": "separation",
    "unsub stantial": "unsubstantial", "as surance": "assurance", "thomp son": "thompson",
    "unappre-hended": "unapprehended", "varia-bility": "variability", "philo sophical": "philosophical",
    "con-sciousnes": "consciousness", "con-sciousness": "consciousness", "kuntz-schmann": "kuntzschmann",
    "dronken-shyp": "dronkenshyp", "magnif- cent": "magnificent", "magnifcent": "magnificent",
}
WORD_FIX = re.compile(r"\b(" + "|".join(re.escape(w) for w in WORD_FIXES) + r")\b", re.I) if WORD_FIXES else None


def fix_word(m):
    w = WORD_FIXES[m.group(1).lower()]
    return w[0].upper() + w[1:] if m.group(1)[0].isupper() else w


# Footnotes and comments the OCR left out, by the scan page where they are printed: [(mark, text)], read from the
# other readings of the page and checked against the scan.
DROPPED_FOOTNOTES = {
    63: [("*", "As regards the absence of self consciousness in idiots the examination of the inmates of a large idiot "
               "asylum revealed the fact that the faculty was absent in fully ninety per cent. The patients examined were "
               "nearly all over ten years of age. Of course a few of them might attain to self consciousness later on. "
               "Dictionaries and works on idiocy [101] define an idiot as \"a human being destitute of the ordinary "
               "mental powers\"; but it would seem that \"a human being in whom, the usual age being past, in "
               "consequence of atavism, self consciousness has not been developed,\" would be more accurate and better. "
               "While the definition of imbecile would be: \"A human being, who, though self conscious, is, in "
               "consequence of atavism, to a large extent destitute of the ordinary mental powers.\""),
         ("†", "For the mental status of Bushmen see Anderson [1 : 9, 216, 217, 218, 227, 228, 232, 291], who gives the "
               "facts from actual observation without speculation or theory; he is a close observer and evidently a "
               "faithful reporter. See also some remarkable pages by Olive Schreiner [90 : 2, 4] in which she describes "
               "these same Bushmen (as does Anderson) from personal observation. Along with much else she states, for "
               "instance, that: \"These small people had no fixed social organization; wandering about in hordes or as "
               "solitary individuals, without any settled habitation, they slept at night under the rocks or in "
               "wild-dog holes, or they made themselves a curious little wall of loose bushes, raised up on the side "
               "from which the wind blew, and strangely like an animal's lair; and this they left again when the "
               "morning broke. They had no flocks or herds and lived on the wild game, or when that failed them, ate "
               "snakes, scorpions, insects or offal, or visited the flocks of the Hottentots. They wore no clothing of "
               "any kind, and their weapons were bows and arrows, the strings of the bows being made from the sinews of "
               "wild animals, and the arrows tipped with sharpened bones or flint stones, poisoned with the juice of a "
               "bulb or dipped in the body of a poisonous caterpillar: and these formed their only property. They had "
               "no marriage ceremony and no permanent sex relations, any man or woman cohabiting during pleasure; "
               "maternal feeling was at its lowest ebb, mothers readily forsaking their young or disposing of them for "
               "a trifle; and paternal feeling was non-existent. Their language is said by those who have closely "
               "studied it to be so imperfect that the clear expression of even the very simplest ideas is difficult. "
               "They have no word for wife, for marriage, for nation; and their minds appear to be in the same simple "
               "condition as their language. The complex mental operations necessary for the maintenance of life "
               "under civilized conditions they have apparently no power of performing; no member of the race has in "
               "any known instance been taught to read or write, nor to grasp religious conceptions clearly, though "
               "great efforts have been made to instruct them.\" It seems impossible to believe that as a race these "
               "creatures are self conscious.")],
    64: [("*", "Walking erect. If the view here taken of mental, and human, evolution should be accepted it would throw "
               "some light on our remote past. One corollary from it would be that our ancestors walked erect for "
               "hundreds of thousands of years before they became self conscious—that is, before they became men and "
               "began to speak. The age at which infants begin to walk is (mentally) the age of the dog and the ape. "
               "From fifteen or eighteen months to three years of age the child passes through the mental strata which "
               "lie between these animals and self consciousness. During that time the child's receptual intelligence "
               "becomes more and more perfect, the recepts themselves become more and more complex, nearer and nearer "
               "to concepts, until these last are actually formed and self consciousness is established. It would seem "
               "that something like a half million of years of evolution must have elapsed between the status of the "
               "highest anthropoid apes and that of man. Perhaps this may be a comforting reflection to those people "
               "who do not like the idea of having descended from some Simian form.")],
    95: [("*", "\"Were mankind murderous or jealous upon you my brother, my sister? I am sorry for you, they are not "
               "murderous or jealous upon me, all has been gentle with me, I keep no account with lamentation (what "
               "have I to do with lamentation?)\" [193 : 71]. \"The holy breath kills lust, passion and hate\" "
               "[M. C. L. infra]."),
         ("†", "\"Yet O my soul supreme! Knowest thou the joys of pensive thought? Joys of the free and lonesome heart, "
               "the tender, gloomy heart?\" [193 : 147]."),
         ("‡", "\"Tomb-leaves, body-leaves growing up above me, above death\" [193 : 96]."),
         ("§", "\"Heirs of God, and joint heirs with Christ\" [19 : 8–17]."),
         ("‖", "\"The other I am\" [193 : 32]. \"Thou teachest how to make one twain\" [176 : 39].")],
    105: [("*", "The Review of Reviews for January, 1897, sums up the evidence bearing on the point as follows:\n\n"
                "\"One of the most eminent of living authorities on the life of Christ, Dr. Cunningham Geikie, writes in "
                "the Homiletic Review on the various attempts to fix the exact date of the birth of the Messiah.\n\n"
                "\"It is clear that the received chronology of the Abbot Dyonisius the Dwarf, which dates from the first "
                "half of the sixth century, must have begun several years too late in fixing the birth of Christ as "
                "having taken place in the 754th year of Rome, since it is known that Herod died in 750, and Jesus must "
                "have been born while Herod was still reigning. Dr. Geikie points out other fundamental errors in the "
                "calculations of the Abbot Dyonisius.\n\n"
                "\"Dyonisius had based his calculations on the mention by St. Luke that John the Baptist, who was a "
                "little older than Jesus, began his public work in the fifteenth year of Tiberius, and that Jesus was "
                "'about thirty years old' when he began to teach (Luke iii; 1—23). This fifteenth year of Tiberius would "
                "be perhaps 782 or 783, and thirty deducted from this would give 752 or 753, to the latter of which "
                "Dionysius added a year, on the supposition that Luke's expression, 'about thirty years,' required him "
                "to add a year. But the vague 'about' was a weak ground on which to go, and, besides, the reign of "
                "Tiberius may be reckoned from his association in the government with Augustus, and thus from 765 "
                "instead of from 767. The texts I have quoted from St. Luke cannot, therefore, be used to fix either the "
                "birthday or the month of the birth, or even the year. This is seen, indeed, in the varying opinions on "
                "all these points in the early church, and from the fact that the 25th of December has been accepted as "
                "the birth date only since the fourth century, when it spread from Rome, as that which was to be thus "
                "honored.\"\n\n"
                "THE MOST REASONABLE CONCLUSION.\n\n"
                "\"The nearest approach to a sound conclusion is, in fact, supplied by the statement that Herod was "
                "alive for some time after Christ was born. The infant Redeemer must have been six weeks old when "
                "presented in the temple, and the visit of the Magi fell we do not know how much later. That the "
                "massacre of all the children at Bethlehem from two years old and under presupposes that the Magi must "
                "have come to Jerusalem a long time after the birth of the expected King, for there would have been no "
                "sense in killing children two years old if Christ had been born only a few weeks or even months "
                "before. That there was a massacre, as told in the Gospel, is confirmed by a reference to it in a Satire "
                "of Macrobius (Sat. ii, 4), so that the crime is historically true and the higher criticism which "
                "treated it as a fable is convicted of error. But if Christ was born two years before Herod's death—and "
                "He may have been born even earlier—this would make the great event fall in the year 748, or six years "
                "before our era.\"\n\n"
                "If we accept the conclusions of this writer, Jesus was about thirty-five years of age at illumination.")],
    163: [("*", "Only—i. e., incomparable herald of the gaudy spring. In forty-three cases of Cosmic Consciousness the "
                "time of year of first illumination is known with more or less certainty in twenty, and in fifteen of "
                "these it took place in the first half of the year—January to June. Did perhaps Bacon's illumination "
                "take place in the spring? And is that the meaning of the line?\n\n"
                "The fairest of all things is what Plotinus calls \"this sublime condition,\" and of which Dante said: "
                "\"Oh splendor of living light eternal! Who hath become so pallid under the shadow of Parnassus, or hath "
                "so drunk at its cistern, that he would not seem to have his mind encumbered, trying to represent thee "
                "as thou didst appear there where in harmony the heaven overshadows thee when in the open air thou "
                "didst thyself disclose\" [71 : 201].")],
    218: [("*", "In the passage Paul seems to limit the statement \"to them that love God\" (to those who have Cosmic "
                "Consciousness), but what he really intends is doubtless: All things work together for good; but this "
                "is only really seen and known by those who have been endowed with the Cosmic Sense.")],
    245: [("*", "For Lelut is a typical \"common sense\" man and to him all mystics are lunatics.")],
    248: [("*", "\"In the labor of engines and trades and the labor of fields I find the developments, and find the "
                "eternal meanings\" [193 : 169].")],
    249: [("*", "The above account of Master Peter is collected by Charles from Bacon's \"Opus Tertium,\" \"Opus Minus,\" "
                "his \"De Septem Peccatis,\" and other works.")],
    258: [("*", "He was wide awake—probably extra wide awake—and at the same time his mind (for the moment) was a blank. "
                "This is the condition which we are told by all the authorities from Gautama to the present is sine qua "
                "non for the oncoming of illumination."),
          ("†", "As to the objectivity or subjectivity of the \"voice\" in such cases see remarks under head of "
                "\"Moses\"—what the person sees comes, of course, under the same category."),
          ("‡", "\"Less than a drachm of blood remains in me that does not tremble,\" says Dante, under similar "
                "circumstances [71 : 192].")],
    264: [("†", "Intellectual illumination.")],
    279: [("*", "Referring to work done by him almost miraculous in character and quantity but which cannot be further "
                "specified here.")],
    286: [("*", "Louis Lambert—that is, Balzac—was supposed by his friends to be insane at the time of illumination "
                "[5 ; 126 et seq.] Mohammed feared he was becoming insane. In the case of M. C. L. (infra) the same "
                "question came up. This question has undoubtedly presented itself to the mind of almost every person "
                "who has experienced illumination.")],
    328: [("*", "Those who are interested in the matter would do well to turn up the \"Atlantic Monthly\" for August, "
                "1868, and read \"A Remarkable Case of Physical Phenomena.\" Mary Carrick, an Irish servant girl, just "
                "come to America, was working for a family in a town of Massachusetts. For months (from time to time) "
                "the bells would ring, articles of furniture move from place to place, tables would rise of themselves "
                "from the floor, tubs full of clothes and water move from their benches, always in the room in which "
                "Mary was, or in the next room to it, but without being touched by Mary or by any one else. The "
                "articles moved were never so large and heavy but that Mary was strong enough to have moved them in "
                "the usual way. The extraordinary movements did not take place while Mary was asleep. There was no "
                "question of trickery. Mary was more distressed than any other person at the occurrences; besides, "
                "others were often in the room with her and saw the chairs, dishes, etc., move without being touched. "
                "There seems no possible reason to connect \"spirits\" with the phenomena in question. The movements "
                "seem to have been entirely objectless. That there was something peculiar (on the other hand) about the "
                "girl herself is shown by the fact that ultimately she became insane and was sent to an asylum.")],
}

# Layout the hOCR gets wrong, by (scan page, words the block begins with)
SIZE = {(112, "This face"): "S", (132, "The suddenness"): "S", (132, "Insignificance of the merely"): "S",
        (199, "The world of ideas divides"): "M", (199, "The greater part of visible"): "M", (200, "Note that Balzac"): "S",
        (97, "That one (the self)"): "M", (97, "And he who beholds"): "M", (97, "\"The sense is a sense"): "S",
        (243, '"In vain the speeding'): "S", (243, 'In vain objects stand'): "S", (243, '"I but use you'): "S", (243, 'Why do I need your paces'): "S", (243, 'Even as I stand or sit'): "S", (243, '"To see no possession'): "S", (243, 'To take the best of the farmer'): "S", (243, 'To gather the minds of men'): "S", (243, '"What is commonest'): "S", (243, "He who gets as his own"): "M", (186, "of which he tells us"): "S", (244, "“Whosoever would become"): "S", (327, "She describes herself"): "M", (328, "piness, it appeared"): "M", (328, "“What others give"): "S", (232, "A suggestion of what"): "S", (232, "As it came to him"): "S", (232, "The Cosmic Sense speaks"): "S", (150, "or exaltations, battles"): "S", (150, "“What do you suppose"): "S", (185, "“I conned old times"): "S", (272, "The same misconception"): "S", (272, "Here again is a distinct"): "S", (273, "Needs no comment"): "S", (273, "God is the father of each"): "S", (184, "“He had not his knowledge"): "S", (184, "“O I am sure"): "S", (185, "Happiness is one of the marks"): "S", (185, "“Divine am I"): "S", (167, "longer and more frequent"): "S",
        (167, "Which time and thoughts"): "M", (167, "And that thou teachest"): "M", (167, "By praising him here"): "M", (186, "it can conceive it"): "S", (187, "who sat by his side"): "L", (187, "said afterwards"): "L", (187, "angel."): "L"}              # -> "L", "M" or "S"
NOT_VERSE = set()      # lines taken for verse that are not
VERSE = {(89, "When I undertake to tell"), (260, "We see into the life"),
         (169, "Then thou alone kingdoms"), (167, "Which time and thoughts"), (167, "And that thou teachest"), (167, "By praising him here"), (167, "Which time and thoughts"), (167, "And that thou teachest"), (167, "By praising him here"), (243, '"In vain the speeding'), (243, 'In vain objects stand'), (243, '"I but use you'), (243, 'Why do I need your paces'), (243, 'Even as I stand or sit'), (243, '"To see no possession'), (243, 'To take the best of the farmer'), (243, 'To gather the minds of men')}          # lines of verse the build did not find
NEW_PARAGRAPH = set()  # blocks that begin a paragraph though set flush
JOIN = set()           # blocks that carry on the paragraph before though set in


# ---------------------------------------------------------------------------------------------------------------
# Reading the OCR
# ---------------------------------------------------------------------------------------------------------------

ITALICS = ROOT / "proofreading" / "italics.md"
VERSE_LINE = "\x0e"       # a line break inside a paragraph, put in by PROOFREADING
VERSE_INDENT = "\x0f"     # a line of verse set in
POEM = "\x10"             # "\x10M" + lines: a poem retyped by PROOFREADING, in that size; a blank line, a new stanza
BLACK_OPEN, BLACK_CLOSE = "\x17", "\x18"   # words the book sets in blackletter (artwork/fonts)
FONTS = ROOT / "artwork" / "fonts"


def start_key(s):
    """The first letters of a paragraph, for matching it against a list whatever its spacing or hyphens."""
    return re.sub(r"[^a-z0-9]", "", re.sub(r"<[^>]+>", "", s).lower())[:30]


def apply_italics(pages):
    """Set the phrases listed in proofreading/italics.md (made by find_italics.py) in italics."""
    if not ITALICS.exists():
        return 0
    rows = re.findall(r"^\| (\d+) \| (\d+) \| (.+?) \| (?:keep)? ?\|$", ITALICS.read_text(encoding="utf-8"), re.M)
    done = 0
    spans = {}
    for pdf, n, phrase in rows:
        pdf, n = int(pdf), int(n)
        rx = re.compile(r"(?<!\w)" + r"\s+".join(re.escape(w) for w in phrase.split(" ")) + r"(?!\w)")
        found = list(rx.finditer(pages.get(pdf, "")))
        if len(found) < n:
            sys.exit(f"italics.md: {phrase!r} occurs {len(found)} times on scan page {pdf}, not {n} or more")
        spans.setdefault(pdf, set()).add(found[n - 1].span())
    for pdf, sp in spans.items():
        text, last = pages[pdf], None
        for a, b in sorted(sp, reverse=True):
            if last is not None and b > last:
                continue
            text = text[:a] + "<i>" + text[a:b] + "</i>" + text[b:]
            last, done = a, done + 1
        pages[pdf] = text
    return done


# Figures, cropped from the scan's page images into artwork/figures: {scan page: (image, description)}. A figure
# page's own text is the figure; on another page the figure takes the place of the OCR's picture.
FIGURE_PAGES = {
    49: ("evolution-tables.jpg", "Four tables of descent, set out as branching brackets: 1. the nebula of the astral "
         "system, through the solar system and the planets, to Jupiter's moons; 2. the horse, from Eohippus "
         "(Eocene, the size of a fox) through Mesohippus, Anchitherium and Miohippus to Equus and its breeds; "
         "3. the Aryan languages, through Latin and the others to the Romance tongues and dialects; 4. the "
         "pre-Aryan root SPAC, through Latin specio, Greek skeptomai, Sanscrit pas and Old High German spehan, to "
         "some fifty English words from expect and spectacle to spy and spectre."),
}
FIGURE_IN_PAGE = {
    54: ("colour-sense.jpg", "A branching diagram of the colour sense: a primitive colour divides into red and "
         "black; red into yellow and white, then red, yellow and white; black into green, then green, blue and "
         "black."),
}
FIG_OPEN, FIG_CLOSE = "\x15", "\x16"


# Pages the OCR read as tables that are not: text in two columns, or a poem. Their cells become paragraphs again.
TEXT_TABLES = {121, 137, 187, 312}


def untable(m):
    cells = re.findall(r"<t[dh][^>]*>(.*?)</t[dh]>", m.group(), re.S)
    return "\n\n".join(html.unescape(re.sub(r"<[^>]+>", "", re.sub(r"<br\s*/?>", "\n\n", c))).strip()
                       for c in cells if c.strip())


def load_pages(italics=True):
    raw = OCR.read_text(encoding="utf-8")
    pages = {int(n): body for n, body in re.findall(r"<!-- Page (\d+) -->\n(.*?)(?=<!-- Page |\Z)", raw, re.S)}
    for pdf, wrong, right in PROOFREADING:
        n = pages[pdf].count(wrong)
        if n != 1:
            sys.exit(f"PROOFREADING: {wrong!r} occurs {n} times on scan page {pdf}, not once")
        pages[pdf] = pages[pdf].replace(wrong, right)
    for pdf, start, end in CUT:
        i = pages[pdf].find(start)
        j = pages[pdf].find(end, i)
        if i < 0 or j < 0 or pages[pdf].count(start) != 1:
            sys.exit(f"CUT: {start!r} … {end!r} not found once on scan page {pdf}")
        pages[pdf] = pages[pdf][:i] + pages[pdf][j + len(end):]
    for pdf, right, printed in MISPRINTS if KEEP_MISPRINTS else []:
        if pages[pdf].count(right) != 1:
            sys.exit(f"MISPRINTS: {right!r} occurs {pages[pdf].count(right)} times on scan page {pdf}, not once")
        pages[pdf] = pages[pdf].replace(right, printed)
    for pdf in TEXT_TABLES:
        pages[pdf] = re.sub(r"<table.*?</table>", untable, pages[pdf], flags=re.S)
    for pdf, (img, _) in FIGURE_PAGES.items():
        pages[pdf] = f"\n{FIG_OPEN}{img}{FIG_CLOSE}\n"
    for pdf, (img, _) in FIGURE_IN_PAGE.items():
        if len(IMG.findall(pages[pdf])) != 1:
            sys.exit(f"FIGURE_IN_PAGE: scan page {pdf} has {len(IMG.findall(pages[pdf]))} pictures, not one")
        pages[pdf] = IMG.sub(f"\n\n{FIG_OPEN}{img}{FIG_CLOSE}\n\n", pages[pdf])
    for pdf, t in pages.items():
        t = re.sub(r"\$\s*\^\{?([*†‡§¶])\}?\s*\$", r"\1", t)          # marks the OCR set as LaTeX: $ ^{*} $
        t = re.sub(r"(?<= )\|\|(?=[ A-Za-z])|^\|\|", "‖", t, flags=re.M)  # the parallel mark, read as two bars
        pages[pdf] = t
    if italics:
        apply_italics(pages)
    return pages


IMG = re.compile(r'<div[^>]*>\s*<img[^>]*>\s*</div>|<img[^>]*>')
CENTRED = re.compile(r'^<div style="text-align: center;">(.*?)</div>$', re.S)
TABLE = re.compile(r"^<table.*</table>$", re.S)
PAGE_NUMBER = re.compile(r"^\d{1,3}$")
BLOCK = re.compile(r"[^\n](?:.|\n(?!\n))*")
CHAPTER_RX = re.compile(r"^(?:CHAPTER|Chapter)\s+(\d+|[IVXL]+)\.?$")
PART_RX = re.compile(r"^PART\s+([IVX]+)\.?$")
SECTION_RX = re.compile(r"^([IVXL]+)\.?$")
NOTE_RX = re.compile(r"^(\*\*|\*|†|‡|§|‖|¶)\s*(?![*\s])(.+)", re.S)
REF = re.compile(r"(?:(?<=[\w.,;:!?”’\"')\]])|(?<=</i>))\s?(\*\*|\*|†|‡|§|‖|¶)(?=[\s”’\"—,.;:)\]\x03<]|$)")
DATES = re.compile(r"^([\d\s–\-?().,]+|Born \d{4}; died \d{4}\.)$")


def roman_value(r):
    vals = [{"i": 1, "v": 5, "x": 10, "l": 50, "c": 100}[c] for c in r.lower()]
    return sum(-v if i + 1 < len(vals) and v < vals[i + 1] else v for i, v in enumerate(vals))


def is_caps(s):
    letters = re.sub(r"[^A-Za-z]", "", re.sub(r"<[^>]+>", "", s))
    return len(letters) > 1 and letters.upper() == letters


class Block:
    def __init__(self, kind, text, lay, sym=None):
        self.kind, self.text, self.lay, self.sym = kind, text, lay, sym
        self.verse = self.stanza = self.vindent = self.run_start = self.cand = False
        self.size = (lay or {}).get("size", "L")
        self.pdf = None

    def __repr__(self):
        return f"<{self.kind} {self.size}{' verse' if self.verse else ''} {self.text[:40]!r}>"


def listed(bl, table):
    return any(bl.pdf == p and start_key(bl.text).startswith(start_key(w)) for p, w in table)


def blocks_of(pdf, text):
    """Split a page into blocks, each with its layout."""
    for at in reversed(layout.column_breaks(pdf, text)):
        text = text[:at].rstrip() + "\n\n" + text[at:]
    spans = [(m.start(), m.end()) for m in BLOCK.finditer(text) if m.group().strip()]
    lays = layout.block_layout(pdf, text, spans)
    out = []
    for (a, b), lay in zip(spans, lays):
        raw = text[a:b].strip()
        if raw == "---" or PAGE_NUMBER.match(raw):
            continue
        if TABLE.match(raw):
            out.append(Block("table", raw, lay))
            continue
        if raw.startswith(FIG_OPEN):
            out.append(Block("figure", raw.strip(FIG_OPEN + FIG_CLOSE), lay))
            continue
        raw = IMG.sub("", raw).strip()
        if not raw:
            continue
        if raw.startswith(POEM):
            # a poem retyped by PROOFREADING: one line of verse to a line, in the size given after the marker
            size, top = raw[1], 0
            for line in raw[2:].strip().split("\n"):
                top += 1 + (not line.strip())
                if not line.strip():
                    continue
                lay = {"size": size, "lines": 1, "indent": 0.04 if line.startswith(VERSE_INDENT) else 0.0,
                       "gap": 0.2, "hang": False, "centred": False, "right": False, "side": False, "top": top,
                       "pitch": 1.0, "width": 0.6, "samples": 99}
                bl = Block("p", line.replace(VERSE_INDENT, "").strip(), lay)
                bl.poem = True
                out.append(bl)
            continue
        m = CENTRED.match(raw)
        if m:
            raw = m.group(1).strip()
        head = raw.startswith("#")
        t = join_lines(raw.lstrip("#").strip())
        plain = re.sub(r"</?i>", "", t)
        m = NOTE_RX.match(t)
        if CHAPTER_RX.match(plain):
            out.append(Block("chapter", CHAPTER_RX.match(plain).group(1), lay))
        elif PART_RX.match(plain):
            out.append(Block("part", PART_RX.match(plain).group(1), lay))
        elif SECTION_RX.match(plain) and (head or (lay and lay["centred"])):
            out.append(Block("sec", SECTION_RX.match(plain).group(1), lay))
        elif m:
            out.append(Block("note", m.group(2).strip(), lay, sym=m.group(1)))
        elif head and (is_caps(plain) or (lay and lay["centred"])) and not plain.endswith(":"):
            out.append(Block("h", t, lay))
        else:
            out.append(Block("p", t, lay))
    smooth_sizes(out)
    for bl in out:
        bl.pdf = pdf
        for (p, w), s in SIZE.items():
            if p == pdf and bl.kind == "p" and start_key(bl.text).startswith(start_key(w)):
                bl.size = s
    mark_verse(out)
    return out


def smooth_sizes(blocks):
    """A block of a line or two has few words tall enough to measure the type by: it takes the size of the blocks
    around it in the same column, weighed by how much each could be measured."""
    flow = [b for b in blocks if b.kind == "p"]
    for i, b in enumerate(flow):
        if b.lay and b.lay["samples"] >= 6:
            continue
        side = bool(b.lay and b.lay["side"])
        votes = {"L": 0, "M": 0, "S": 0}
        if b.lay:
            votes[b.size] += b.lay["samples"]
        for j in range(max(0, i - 4), min(len(flow), i + 5)):
            o = flow[j]
            if j != i and o.lay and o.lay["side"] == side and not getattr(o, "poem", False):
                votes[o.size] += o.lay["samples"] / (1 + abs(i - j))
        if any(votes.values()):
            b.size = max(votes, key=votes.get)


def verse_candidate(b):
    if b.kind != "p" or listed(b, NOT_VERSE):
        return False
    if listed(b, VERSE) or getattr(b, "poem", False):
        return True
    lay = b.lay
    if not lay or lay["centred"] or lay["right"]:
        return False
    if lay["lines"] == 1:
        return lay["gap"] > 0.04 and not b.text.endswith("-")
    return lay["hang"] and lay["indent"] < 0.03


def mark_verse(blocks):
    """Lines of verse: two or more lines in a row that stop short of the edge of the column (or turn over, set in)."""
    flow = [b for b in blocks if b.kind != "note"]
    # lines set in from both edges by the same amount are a poem in a narrow measure, not centred lines: a centred
    # line's left edge moves with its length
    single = [b.kind == "p" and b.lay and b.lay["lines"] == 1 for b in flow]
    aligned = [False] * len(flow)
    for k in range(len(flow) - 1):
        if single[k] and single[k + 1] and (flow[k].lay["centred"] or flow[k + 1].lay["centred"]) \
                and flow[k].lay["indent"] > 0.03 and (abs(flow[k].lay["indent"] - flow[k + 1].lay["indent"]) < 0.004
                                                     or abs(flow[k].lay["indent"] - flow[k + 1].lay["indent"]) < 0.01
                                                     and abs(flow[k].lay["gap"] - flow[k + 1].lay["gap"]) > 0.015):
            aligned[k] = aligned[k + 1] = True
    for b, a in zip(flow, aligned):
        if a:
            b.lay["centred"] = False
    for b in flow:
        if b.lay and listed(b, VERSE):
            b.lay["centred"] = False
    cand = [verse_candidate(b) for b in flow]
    # a line that runs nearly to the edge of the column, between lines of verse, is verse too (up to two in a row)
    def line_like(b):
        return (b.kind == "p" and b.lay and b.lay["lines"] == 1 and not b.lay["centred"] and not listed(b, NOT_VERSE)
                and re.match(r"[\"“‘'(]?[A-Z]", b.text) and not b.text.endswith("-"))
    for k in range(1, len(flow) - 1):
        if cand[k] or not line_like(flow[k]):
            continue
        for gap in (1, 2):
            if (cand[k - 1] and k + gap < len(flow) and cand[k + gap] and all(line_like(flow[k + g]) for g in range(gap))
                    and flow[k - 1].size == flow[k].size == flow[k + gap].size):
                for g in range(gap):
                    cand[k + g] = True
                break
    # a poem set in one measure is in one size of type: a line or two the measures disagree on takes the poem's
    k = 0
    while k < len(flow):
        if not cand[k] or not flow[k].lay:
            k += 1
            continue
        m = k
        while m + 1 < len(flow) and cand[m + 1] and flow[m + 1].lay and abs(flow[m + 1].lay["indent"] - flow[k].lay["indent"]) < 0.03:
            m += 1
        if m > k:
            votes = {}
            for b in flow[k:m + 1]:
                votes[b.size] = votes.get(b.size, 0) + 1 + b.lay["samples"]
            size = max(votes, key=votes.get)
            for b in flow[k:m + 1]:
                b.size = size
        k = m + 1
    for b, c in zip(flow, cand):
        b.cand = c
    i = 0
    while i < len(flow):
        if not cand[i]:
            i += 1
            continue
        j = i
        while j + 1 < len(flow) and cand[j + 1] and flow[j + 1].size == flow[i].size:
            j += 1
        prev = flow[i - 1] if i else None
        if (prev and prev.kind == "p" and prev.lay and flow[i].lay and prev.lay["gap"] < 0.02
                and prev.size == flow[i].size and flow[i].lay["indent"] < 0.015 and not listed(flow[i], VERSE)):
            i += 1                       # the last line of a paragraph, set flush under a full line
            if i > j:
                continue
        if j > i:
            base = min(flow[k].lay["indent"] for k in range(i, j + 1) if flow[k].lay)
            for k in range(i, j + 1):
                b = flow[k]
                b.verse = True
                b.run_start = k == i
                b.vindent = bool(b.lay) and b.lay["indent"] - base > 0.012
                if k > i and b.lay and flow[k - 1].lay:
                    b.stanza = (b.lay["top"] - flow[k - 1].lay["top"]
                                - (flow[k - 1].lay["lines"] - 1) * flow[k - 1].lay["pitch"]) > 1.6 * b.lay["pitch"]
        i = j + 1


# ---------------------------------------------------------------------------------------------------------------
# Words
# ---------------------------------------------------------------------------------------------------------------

VOCAB = set()


def build_vocab(pages):
    for t in pages.values():
        VOCAB.update(w.lower() for w in re.findall(r"[A-Za-z]+(?:-[A-Za-z]+)*", t))


def join_hyphen(left, right):
    """Join a word split at a line or page end: keep the hyphen only where the book uses the hyphenated form."""
    a = re.search(r"([A-Za-z]+)-$", left)
    b = re.match(r"(?:\x03[^\x04]*\x04)*([A-Za-z]+)", right)
    if a and b:
        whole, hyph = (a.group(1) + b.group(1)).lower(), (a.group(1) + "-" + b.group(1)).lower()
        if hyph in VOCAB and whole not in VOCAB:
            return left + right
    return left[:-1] + right


def join_lines(b):
    lines = [l.strip() for l in b.split("\n") if l.strip()]
    s = lines[0] if lines else ""
    for l in lines[1:]:
        s = join_hyphen(s, l) if s.endswith("-") and not s.endswith("--") else s + " " + l
    return s


def double_quotes(s):
    """Curl the straight double quotes of one paragraph."""
    out, open_, i = [], False, 0
    for m in re.finditer(r' *["“”] *', s):
        before = s[:m.start()]
        after = s[m.end():m.end() + 1]
        spaced_before = m.group().startswith(" ") or not before or before[-1] in "(—[\x04\x01" or before.endswith("<i>")
        spaced_after = m.group().endswith(" ") or not after or after in ".,;:!?)]—\x03" or s[m.end():].startswith("</i>")
        if "“" in m.group() or "”" in m.group():
            opening = "“" in m.group()
        elif re.search(r"[:;]$", s[:m.start()].rstrip()) and after.isupper():
            opening = True
        elif spaced_before and not spaced_after:
            opening = True
        elif spaced_after and not spaced_before:
            opening = False
        else:
            opening = not open_
        out.append(s[i:m.start()])
        if opening:
            out.append((" " if m.group().startswith(" ") and before else "") + "“")
        else:
            out.append("”" + (" " if m.group().endswith(" ") and after not in ",;:!?)]" else ""))
        open_, i = opening, m.end()
    out.append(s[i:])
    return "".join(out)


def flat_italics(s):
    out, depth = [], 0
    for ch in s:
        if ch == "\x01":
            depth += 1
            if depth > 1:
                continue
        elif ch == "\x02":
            depth -= 1
            if depth > 0:
                continue
        out.append(ch)
    return "".join(out)


def ref_spacing(m):
    """The book's references, "[193 : 291]", are spaced as printed."""
    return "[" + re.sub(r"\s*:\s*", " : ", m.group(1)) + "]"


def typeset(s):
    """Escape, then set quotation marks, apostrophes, dashes and spacing."""
    s = html.unescape(s)
    if WORD_FIX:
        s = WORD_FIX.sub(fix_word, s)
    s = flat_italics(s.replace("<i>", "\x01").replace("</i>", "\x02"))
    s = s.replace("<sup>", "\x06").replace("</sup>", "\x07")
    s = html.escape(s, quote=False)
    s = s.replace("\x01", "<i>").replace("\x02", "</i>").replace("\x06", "<sup>").replace("\x07", "</sup>")
    s = re.sub(r"\s+([:;!?])", r"\1", s)
    s = re.sub(r"\s+,", ",", s)
    s = s.replace("--", "—")
    s = re.sub(r"\s*—\s*", "—", s)
    s = re.sub(r"\.\s?\.\s?\.", ". . .", s)
    s = s.replace("''", '"').replace("‘‘", "“").replace("’’", "”")
    s = double_quotes(s)
    s = re.sub(r"“\s+", "“", s)
    s = re.sub(r"\s+”", "”", s)
    s = re.sub(r"(^|[\s(—\[“\x04\x01]|<i>)'", lambda m: m.group(1) + "‘", s)
    s = s.replace("'", "’")
    s = re.sub(r"‘\s+", "‘", s)
    s = re.sub(r"\s+’(?=[\s,.;:—”)]|$)", "’", s)
    s = re.sub(r"\[(\d{1,3}[a-d]?\s*:[^\[\]]*)\]", ref_spacing, s)
    s = re.sub(r"\s{2,}", " ", s).strip()
    s = re.sub(r"\s*" + VERSE_LINE + r"\s*", "<br/>", s)
    s = s.replace(VERSE_INDENT, '<span class="verse-indent"></span>')
    s = s.replace(BLACK_OPEN, '<span class="blackletter">').replace(BLACK_CLOSE, "</span>")
    return re.sub(r"\x03([^\x04]+)\x04", lambda m: pb(m.group(1)), s)


# Words that keep a capital letter inside a run of small capitals
SC_PROPER = {"GOD", "I", "JESUS", "CHRIST", "COSMIC", "CONSCIOUSNESS", "SENSE", "HOLY", "GHOST", "SPIRIT", "LORD",
             "PAUL", "BRAHMA", "BUDDHA", "NIRVANA", "WALT", "WHITMAN"}
FULL_CAPITALS = set()
SC_RUN = re.compile(r"(?<![\w’'&])[A-Z][A-Z’'-]*(?:(?:[ ,;:]+|—)[A-Z][A-Z’'-]*)*(?![\w’'])")


def small_caps_runs(t):
    """The book stresses words by setting them in small capitals; the OCR gives them as capitals. Set each run of two
    or more capital letters as small capitals, keeping the capital that starts a sentence and those of proper names.
    Single capital letters, initials ("J. B. B.") and Roman numerals stay."""
    parts = re.split(r"(<[^>]+>)", t)
    seen = ""
    for k, part in enumerate(parts):
        if part.startswith("<"):
            continue

        def sc(m):
            run = m.group()
            letters = re.sub(r"[^A-Z]", "", run)
            if (len(letters) < 2 or max(len(w) for w in re.findall(r"[A-Z]+", run)) < 2
                    or re.fullmatch(r"[IVXLC]+(?:[—-][IVXLC]+)?", run) or run in FULL_CAPITALS):
                return run
            before = re.sub(r"<[^>]+>", "", seen + part[:m.start()])
            start = not before.strip() or re.search(r"[.!?][”’\"]?\s*[“‘\"]?$", before)
            words = re.split(r"([ ,;:—]+)", run)
            out = []
            for j, w in enumerate(words):
                if j % 2 or not w:
                    out.append(w)
                elif w in SC_PROPER or (j == 0 and start):
                    out.append(w[0] + w[1:].lower())
                else:
                    out.append(w.lower())
            return f'<span class="sc">{"".join(out)}</span>'
        parts[k] = SC_RUN.sub(sc, part)
        seen += part
    return re.sub(r'(<span class="sc">[^<]*)</span>-<span class="sc">', r"\1-", "".join(parts))


def title_case(s):
    """A heading printed in capitals ("SUMMARY OF THE CASE OF BALZAC"), in title case for small capitals."""
    small = {"of", "the", "and", "in", "a", "an", "to", "on", "or", "his", "her", "by"}
    out = []
    for i, w in enumerate(s.split(" ")):
        if re.fullmatch(r"[IVXLC]+\.?", w):
            out.append(w)
        elif i and w.lower() in small:
            out.append(w.lower())
        else:
            out.append(re.sub(r"(?<=—)(\w)", lambda m: m.group(1).upper(), w[:1].upper() + w[1:].lower()))
    return " ".join(out)


# ---------------------------------------------------------------------------------------------------------------
# Building the text
# ---------------------------------------------------------------------------------------------------------------

def pb(label):
    return (f'<span class="pb" id="p{label}" epub:type="pagebreak" role="doc-pagebreak" '
            f'aria-label="Page {label}" title="Page {label}"></span>')


def runs_on(prev, text):
    """Without the layout: does `text` carry on the paragraph `prev`?"""
    prev = re.sub(r"\x03[^\x04]*\x04|</?i>", "", prev).rstrip()
    if not prev:
        return False
    if prev.endswith("-") and not prev.endswith("--"):
        return True
    return bool(re.search(r"[A-Za-z0-9,;]$", prev)) and bool(re.match(r"(<i>)?[a-z]", text))


# a comment that stops on a comma or on a word no sentence ends with: its next block carries it on, whatever its case
DANGLING = re.compile(r"([,:]|\b(the|a|an|of|to|and|or|nor|in|on|at|with|for|by|from|as|his|her|its|their|our|my|your|"
                      r"that|which|who|whom|so|but|than|is|are|was|were|be|if|when|where|while))\s*$")
UNFINISHED = re.compile(r"([A-Za-z,;—-]|[a-z]\))(\x03[^\x04]*\x04|\s)*$")     # a paragraph that stops mid-sentence


class Item:
    def __init__(self, kind, text, b=None, marks=""):
        self.kind, self.text, self.marks = kind, text, marks
        self.size = b.size if b else "L"
        self.verse = bool(b and b.verse)
        self.stanza = bool(b and b.stanza)
        self.vindent = bool(b and b.vindent)
        lay = (b.lay if b else None) or {}
        self.centred, self.right, self.side = lay.get("centred", False), lay.get("right", False), lay.get("side", False)
        self.pdf = b.pdf if b else None
        self.cont = False


class Section:
    """One file of the book: paragraphs flow from page to page; page markers go where each printed page starts."""

    def __init__(self, file, title):
        self.file, self.title = file, title
        self.items = []
        self.pending = []          # page markers waiting for the next block
        self.notes = []            # note blocks, in the order their markers come in the text
        self.labels = []
        self.part = self.number = self.dates = None
        self.part_opening = False

    def page(self, label):
        if label:
            self.pending.append(f"\x03{label}\x04")
            self.labels.append(label)

    def flush(self):
        if self.pending:
            for it in reversed(self.items):
                if it.kind == "p":
                    it.text += "".join(self.pending)
                    break
            else:
                self.items.append(Item("marks", "", marks="".join(self.pending)))
            self.pending = []

    def open_comment(self):
        """A comment left unfinished among the last few items, which the next comment must carry on."""
        for it in reversed(self.items[-12:]):
            if it.kind != "p":
                return None
            if not it.verse and (it.side or it.size == "S") and DANGLING.search(re.sub(r"\x03[^\x04]*\x04", "", it.text)):
                return it
        return None

    def continues(self, b):
        """The paragraph this block carries on, if it does: set flush with its column, in the same size of type, after
        a paragraph (skipping back over a comment set beside it)."""
        if listed(b, NEW_PARAGRAPH):
            return None
        side = bool(b.lay and b.lay.get("side"))
        if re.match(r"[a-z]", b.text):
            # a word broken at the end of the paragraph before: whatever the layout says, the paragraph goes on
            for it in reversed(self.items):
                if it.kind == "p" and (it.side == side or not b.lay):
                    if re.search(r"[A-Za-z]-(\x03[^\x04]*\x04)*$", it.text.rstrip()):
                        return it
                    break
        if not b.verse and (side or b.size == "S") and not re.match(r"[a-z]", b.text) and self.open_comment():
            return self.open_comment()
        if not b.verse and re.match(r"[a-z]", b.text):
            # a sentence broken off: it goes on in the latest paragraph left unfinished, a comment if this is set
            # beside the text or in small type, else one in the same size, else the paragraph just before
            open_ = []
            for it in reversed(self.items[-12:]):
                if it.kind != "p":
                    break
                if not it.verse and UNFINISHED.search(it.text):
                    open_.append(it)
            comment = side or b.size == "S"
            for test in (lambda it: (it.side or it.size == "S") == comment and it.size == b.size,
                         lambda it: (it.side or it.size == "S") == comment,
                         lambda it: it is self.items[-1] and not side):
                found = [it for it in open_ if test(it)]
                if found:
                    return found[0]
        if not b.lay and not listed(b, JOIN):
            last = self.items[-1] if self.items else None
            return last if (last and last.kind == "p" and not last.verse and last.size == b.size
                            and runs_on(last.text, b.text)) else None
        if not listed(b, JOIN) and (b.lay["indent"] > 0.015 or b.lay["centred"] or b.lay["right"]):
            return None
        for it in reversed(self.items):
            if it.kind != "p" or it.verse or it.centred or it.right:
                return None
            if it.side != side:
                continue                         # a comment set beside the text
            return it if it.size == b.size else None
        return None

    def add(self, b):
        marks = "".join(self.pending)
        self.pending = []
        if b.kind == "p" and not b.verse:
            last = self.items[-1] if self.items else None
            if b.cand and last and last.verse and last.size == b.size and marks:    # a poem's last line, over the page
                it = Item("p", marks + b.text, b)
                it.verse = True
                self.items.append(it)
                return
            target = self.continues(b)
            if target and target is not self.items[-1] and (target.side or target.size == "S"):
                # a comment carried over the page or past the text beside it: the comment is joined up whole
                left = target.text.rstrip()
                if left.endswith("-") and not left.endswith("--"):
                    joined = join_hyphen(left, b.text)
                    target.text = joined[:len(left) - 1] + marks + joined[len(left) - 1:]
                else:
                    target.text = left + " " + marks + b.text
                return
            if target and target is not self.items[-1]:
                # the paragraph goes on past a comment set beside it: it carries on after the comment, unindented, so
                # that each page's text stays on its page (a word broken at the page end is mended first)
                text = b.text
                left = target.text.rstrip()
                if left.endswith("-") and not left.endswith("--"):
                    m = re.match(r"(\S+)\s*(.*)", text, re.S)
                    target.text = join_hyphen(left, m.group(1))
                    text = m.group(2)
                it = Item("p", marks + text, b)
                it.cont = True
                self.items.append(it)
                return
            if target:
                text = b.text
                if target.text.rstrip().endswith("</i>") and text.startswith("<i>"):
                    target.text, text = target.text.rstrip()[:-4], text[3:]
                left = target.text.rstrip()
                if left.endswith("-") and not left.endswith("--"):
                    joined = join_hyphen(left, text)
                    target.text = joined[:len(left) - 1] + marks + joined[len(left) - 1:]
                else:
                    target.text = left + " " + marks + text
                return
        if b.kind == "p" and b.verse and b.run_start and marks and self.items and self.items[-1].verse:
            b.stanza = False                 # a poem going on over the page
        if b.kind == "p":
            self.items.append(Item("p", marks + b.text, b))
        else:
            self.items.append(Item(b.kind, b.text, b, marks))

    def toc_title(self):
        if self.number is None:
            return f"Part {self.part}: {PARTS[self.part]}"
        return f"{self.number}. {re.sub(r'<[^>]+>', '', self.title)}"


def attach_note_lines(blocks):
    """The OCR may give each line of a note set beside the text as a block of its own: a block that follows a note,
    in its column and its type, and set back from the note's first line as a turned-over line is, or that carries on
    a word the note breaks, belongs to the note."""
    out, note = [], None
    for b in blocks:
        if note is not None and b.kind == "p":
            broken = re.match(r"[a-z]", b.text) and note.text.rstrip().endswith("-")
            flush = (b.lay and note.lay and b.lay["side"] == note.lay["side"] and b.size == note.size
                     and b.lay["indent"] < note.lay["indent"] - 0.01 and not b.lay["centred"])
            if broken or flush:
                left = note.text.rstrip()
                note.text = join_hyphen(left, b.text) if left.endswith("-") and not left.endswith("--") \
                    else left + " " + b.text
                continue
        note = b if b.kind == "note" else None
        out.append(b)
    return out


def order_notes(blocks):
    """The page's notes in the order of their markers in its text: each marker takes the first note with its mark not
    yet taken (a page may use a mark twice)."""
    notes = [b for b in blocks if b.kind == "note"]
    used = [False] * len(notes)
    order = []
    for b in blocks:
        if b.kind in ("p", "h"):
            for sym in REF.findall(b.text):
                k = next((i for i, n in enumerate(notes) if not used[i] and n.sym == sym), None)
                if k is not None:
                    used[k] = True
                    order.append(notes[k])
    return order + [n for n, u in zip(notes, used) if not u]


def new_section(sections, part, number, title, pdf):
    f = f"part{roman_value(part)}.xhtml" if number is None else f"p{roman_value(part)}-{number:02d}.xhtml"
    s = Section(f, title)
    s.part, s.number, s.start = part, number, page_label(pdf)
    sections.append(s)
    return s


def running_head(b, sec):
    """A running head the OCR kept: the first block of the page, naming the book, the part or the chapter."""
    t = re.sub(r"[^a-z ]", "", b.text.lower()).strip()
    names = [re.sub(r"[^a-z ]", "", n) for n in ("cosmic consciousness", sec.title.lower(), PARTS[sec.part].lower())]
    return bool(t) and (any(SequenceMatcher(None, t, n).ratio() > 0.8 for n in names)
                        or any(len(t) > 3 and t in n for n in names))


def build_sections(pages):
    sections = []
    starts = {}
    for part, n, pdf in STARTS:
        starts.setdefault(pdf, []).append((part, n))
    current = None
    for pdf in range(FIRST_TEXT, LAST_TEXT + 1):
        if pdf not in pages:                     # a blank page
            current.page(page_label(pdf))
            continue
        blocks = attach_note_lines(blocks_of(pdf, pages[pdf]))
        expected = list(starts.get(pdf, []))
        notes = order_notes(blocks) + [Block("note", t, None, sym=s) for s, t in DROPPED_FOOTNOTES.get(pdf, [])]
        for nb in notes:
            nb.pdf = pdf
        page_marked = False
        side_seen = False
        first = True
        i = 0
        while i < len(blocks):
            b = blocks[i]
            if b.kind in ("part", "chapter") and expected:
                part, n = expected.pop(0)
                if b.kind == "part":
                    if b.text != part:
                        sys.exit(f"scan {pdf}: Part {b.text}, but Part {part} was expected")
                    i += 1                                   # the part's title, which the build sets
                    if i < len(blocks) and blocks[i].kind in ("p", "h"):
                        i += 1
                    if n is None:
                        current = new_section(sections, part, None, PARTS[part], pdf)
                        current.part_opening = True
                        current.page(page_label(pdf))
                        page_marked = True
                        continue
                    if i >= len(blocks) or blocks[i].kind != "chapter":
                        sys.exit(f"scan {pdf}: no CHAPTER line after Part {part}")
                    b = blocks[i]
                num = int(b.text) if b.text.isdigit() else roman_value(b.text)
                if num != n:
                    sys.exit(f"scan {pdf}: Chapter {b.text}, but Chapter {n} of Part {part} was expected")
                if i + 1 >= len(blocks) or blocks[i + 1].kind not in ("p", "h"):
                    sys.exit(f"scan {pdf}: no title after Chapter {n}")
                title = blocks[i + 1]
                i += 2
                current = new_section(sections, part, n, re.sub(r"\.$", "", title.text.strip()), pdf)
                current.part_opening = n == 1
                if i < len(blocks) and blocks[i].kind in ("p", "h") and DATES.match(blocks[i].text):
                    current.dates = blocks[i].text
                    i += 1
                if not page_marked:
                    current.page(page_label(pdf))
                    page_marked = True
                first = False
                continue
            if b.kind in ("part", "chapter"):
                sys.exit(f"scan {pdf}: an unexpected {b.kind} line {b.text!r}")
            if current is None:
                sys.exit(f"scan {pdf}: text before the first part")
            i += 1
            if b.kind == "note":
                continue
            if (b.kind == "p" and b.lay and b.lay["side"] and not side_seen and current.notes
                    and re.match(r"[“\"‘'(]?[a-z]", b.text)
                    and current.notes[-1] is not None
                    and current.notes[-1].pdf == max(q for q in pages if q < pdf)
                    and not re.search(r"[.!?:;][”\"’)\]]*$", current.notes[-1].text.rstrip())):
                # a note carried over the page: its last line ends without a stop
                last = current.notes[-1]
                left = last.text.rstrip()
                last.text = join_hyphen(left, b.text) if left.endswith("-") and not left.endswith("--") \
                    else left + " " + b.text
                side_seen = True
                continue
            if b.lay and b.lay["side"]:
                side_seen = True
            if first and b.kind in ("h", "p") and len(b.text) < 60 and running_head(b, current):
                first = False
                continue
            first = False
            if not page_marked:
                current.page(page_label(pdf))
                page_marked = True
            if b.kind in ("p", "h"):
                for _ in REF.findall(b.text):
                    current.notes.append(notes.pop(0) if notes else None)
            current.add(b)
        if expected:
            sys.exit(f"scan {pdf}: Part {expected[0][0]}, Chapter {expected[0][1]} not found on the page")
        if not page_marked:
            current.page(page_label(pdf))
        current.notes += notes                        # notes without a marker: the count check will say
    for s in sections:
        s.flush()
    return sections


# ---------------------------------------------------------------------------------------------------------------
# XHTML
# ---------------------------------------------------------------------------------------------------------------

def page_doc(title, body):
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE html>
<html xmlns="http://www.w3.org/1999/xhtml" xmlns:epub="http://www.idpf.org/2007/ops" xml:lang="en" lang="en">
<head>
  <meta charset="UTF-8"/>
  <title>{html.escape(title)}</title>
  <link rel="stylesheet" type="text/css" href="style.css"/>
</head>
<body>
{body}
</body>
</html>
"""


def clean_table(t, marks):
    """A table from the OCR: keep its rows and cells, drop the OCR's inline styles."""
    t = re.sub(r"<(table|tr|td|th)\b[^>]*>", r"<\1>", t)
    t = re.sub(r"<(td|th)>(.*?)</\1>", lambda m: f"<{m.group(1)}>" + typeset(m.group(2)) + f"</{m.group(1)}>", t,
               flags=re.S)
    return f'<div class="table-wrap">{marks}{t.replace("<table>", "<table class=\"book-table\">")}</div>'


SIZE_CLASS = {"L": "", "M": "extract", "S": "comment"}


def render_items(sec, level=2):
    out = []
    refs = []

    def mark(m):
        refs.append(m.group(1))
        k = len(refs)
        return (f'<a class="fn-ref" epub:type="noteref" role="doc-noteref" id="ref{k}" '
                f'href="#note{k}">{m.group(1)}</a>')

    poem = []                       # the lines of the poem being set

    def end_poem():
        if poem:
            cls = " ".join(c for c in ("poem", SIZE_CLASS[poem[0][0]]) if c)
            out.append(f'<div class="{cls}">' + "".join(l for _, l in poem) + "</div>")
            poem.clear()

    for it in sec.items:
        marks = typeset(it.marks) if it.marks else ""
        if it.kind == "marks":
            end_poem()
            out.append(f'<p class="pb-only">{marks}</p>')
            continue
        if it.kind == "table":
            end_poem()
            out.append(clean_table(it.text, marks))
            continue
        if it.kind == "figure":
            end_poem()
            alt = dict(FIGURE_PAGES.values()).get(it.text) or dict(FIGURE_IN_PAGE.values())[it.text]
            out.append(f'<div class="figure">{marks}<p class="figure-img"><img src="images/{it.text}" '
                       f'alt="{html.escape(alt)}"/></p></div>')
            continue
        if it.kind == "sec":
            end_poem()
            out.append(f'<h{level} class="section-number">{marks}{it.text.upper()}</h{level}>')
            continue
        t = REF.sub(mark, typeset(it.text))
        if it.kind == "h":
            end_poem()
            if is_caps(re.sub(r"<[^>]+>", "", t)):
                t = f'<span class="sc">{title_case(t)}</span>'
            out.append(f'<h{level} class="section-heading">{marks}{t}</h{level}>')
            continue
        t = small_caps_runs(t)
        if it.verse:
            if poem and poem[0][0] != it.size:
                end_poem()
            cls = " ".join(c for c, on in (("line", True), ("stanza", it.stanza and poem), ("indent", it.vindent)) if on)
            poem.append((it.size, f'<p class="{cls}">{t}</p>'))
            continue
        end_poem()
        cls = " ".join(c for c in (SIZE_CLASS[it.size], "centre" if it.centred else "", "right" if it.right else "",
                                   "cont" if it.cont else "") if c)
        out.append(f'<p class="{cls}">{t}</p>' if cls else f"<p>{t}</p>")
    end_poem()
    return out, refs


AMULET = "\x1d"
AMULET_CLASS = {"=c": "a-centre", "=i": "a-indent", "=I": "a-far", "=o": "a-out"}


def amulet_html(text):
    """Pascal's amulet, as Lelut prints it: lines separated by AMULET. A line may begin with a code from AMULET_CLASS
    (=f: FEU between rules); "-" is a rule, "+" (or "+r", to the right) the cross; ^...^ is larger type, {...} the
    words written above the line, and a closing _ the rule that runs on to the end of the line."""
    out = []
    for line in text.split(AMULET):
        if line in ("+", "+r"):
            cls = "a-cross right" if line == "+r" else "a-cross"
            out.append(f'<p class="{cls}"><img src="images/amulet-cross.jpg" alt="A cross in rays"/></p>')
            continue
        if line == "-":
            out.append('<hr class="a-rule"/>')
            continue
        code, cls = line[:2], ""
        if code in AMULET_CLASS or code == "=f":
            line = line[3:]
            cls = AMULET_CLASS.get(code, "a-feu")
        lead = line.endswith("_")
        t = typeset(line.rstrip("_"))
        t = re.sub(r"\^(.+?)\^", r'<span class="a-big">\1</span>', t)
        t = re.sub(r"\{(.+?)\}", r'<span class="a-above">\1</span>', t)
        if cls == "a-feu":
            t = f'<span class="a-lead"></span> {t} <span class="a-lead"></span>'
        elif lead:
            t += '<span class="a-lead"></span>'
        out.append(f'<p class="{cls}">{t}</p>' if cls else f"<p>{t}</p>")
    return '<div class="amulet" lang="fr" xml:lang="fr">' + "".join(out) + "</div>"


def notes_html(sec, refs):
    if len(sec.notes) != len(refs) or None in sec.notes:
        have = [n.sym for n in sec.notes if n]
        sys.exit(f"{sec.file} ({sec.title}): {len(refs)} note markers {' '.join(refs)} but {len(have)} notes "
                 f"{' '.join(have)}; note pages {sorted({n.pdf for n in sec.notes if n})}")
    if not sec.notes:
        return ""
    asides = []
    for k, n in enumerate(sec.notes, 1):
        if n.sym != refs[k - 1]:
            sys.exit(f"{sec.file}: note {k} on scan {n.pdf} is marked {n.sym}, its marker in the text {refs[k - 1]}")
        paras = [amulet_html(t) if AMULET in t else small_caps_runs(typeset(t)) for t in re.split(r"\n\n|\x0b", n.text)]
        paras[0] = f'<a class="fn-back" href="#ref{k}" title="Back to the text">{n.sym}</a> ' + paras[0]
        if paras[-1].startswith("<div"):
            paras[0] += f' <span class="fn-page">(pp. {page_label(n.pdf)}–{page_label(n.pdf + 1)})</span>'
        else:
            paras[-1] += f' <span class="fn-page">(p. {page_label(n.pdf)})</span>'
        asides.append(f'<aside class="footnote" epub:type="footnote" role="doc-footnote" id="note{k}">'
                      + "".join(t if t.startswith("<div") else f"<p>{t}</p>" for t in paras) + "</aside>")
    return ('<section class="footnotes" epub:type="footnotes" role="doc-endnotes">'
            '<h2 class="footnotes-heading">Notes</h2>' + "\n".join(asides) + "</section>")


def chapter_doc(sec):
    head = ""
    if sec.part_opening:
        head += (f'<div class="part-header{" solo" if sec.number is None else ""}">'
                 f'<p class="part-number">Part {sec.part}</p>'
                 f'<h1 class="part-title">{typeset(PARTS[sec.part])}</h1></div>')
    level = 2 if sec.part_opening and sec.number is not None else 1
    if sec.number is not None:
        dates = f'<p class="chapter-dates">{typeset(sec.dates)}</p>' if sec.dates else ""
        head += (f'<div class="chapter-header"><p class="chapter-kicker">Chapter {sec.number}</p>'
                 f'<h{level} class="chapter-title">{typeset(sec.title)}</h{level}>{dates}'
                 '<p class="chapter-fleuron" aria-hidden="true">❦</p></div>')
    body, refs = render_items(sec, level + 1)
    return page_doc(sec.toc_title(), head + "\n".join(body) + notes_html(sec, refs)), len(refs)


# ---------------------------------------------------------------------------------------------------------------
# The front matter
# ---------------------------------------------------------------------------------------------------------------

def front_marks(*pdfs):
    return "".join(pb(page_label(p)) for p in pdfs if page_label(p))


def header(h1, kicker=None):
    return ('<div class="chapter-header">' + (f'<p class="chapter-kicker">{kicker}</p>' if kicker else "")
            + f"<h1>{h1}</h1>" + '<p class="chapter-fleuron" aria-hidden="true">❦</p></div>')


def title_page():
    return page_doc("Cosmic Consciousness", f"""<div class="title-page" epub:type="titlepage">{front_marks(5, 6, 9)}
  <p class="edition-tag">1905 · Anamnesis Edition</p>
  <h1 class="book-title">Cosmic<br/>Consciousness</h1>
  <p class="book-subtitle">A Study in the Evolution of the Human Mind</p>
  <hr class="ornament-rule"/>
  <p class="book-by">By</p>
  <p class="book-author">Richard Maurice Bucke, M.D.</p>
  <p class="title-epigraph">“Verily, verily I say unto thee, except a man be born anew<br/>he cannot see the kingdom of God.”</p>
  <p class="colophon-small">Philadelphia: Innes &amp; Sons · 1905 Edition</p>
  <p class="colophon-small">Anamnesis Edition {EDITION} · Prepared by {EDITOR}</p>
  <p class="colophon-note">{front_marks(10)}Copyright, 1901, by Innes &amp; Sons. All rights reserved.</p>
</div>""")


def frontispiece_page():
    img = ('<p class="figure-img"><img src="images/bucke.jpg" alt="Richard Maurice Bucke in later life: a head-and-'
           'shoulders photograph of a man with a long, full white beard, his face turned to the right. Below '
           'it, in his hand: Faithfully yours, R. M. Bucke."/></p>' if (FIGURES / "bucke.jpg").exists() else "")
    return page_doc("Frontispiece", f'<div class="frontispiece-page">{img}'
                    '<p class="figure-caption">Richard Maurice Bucke: the frontispiece of the 1905 printing.</p></div>')


DEDICATION = ROOT / "proofreading" / "dedication.md"


def dedication_page():
    """The dedication, pp. v-vi, missing from the scan: from the 1967 Dutton printing, which reprints it."""
    paras = []
    if DEDICATION.exists():
        paras = [p.strip() for p in DEDICATION.read_text(encoding="utf-8").split("\n\n")[1:] if p.strip()]
    cls = {"=c ": "centre", "=r ": "right", "=n ": "first"}
    body = ""
    for p in paras:
        c = cls.get(p[:3])
        t = typeset(p[3:] if c else p)
        if c and re.fullmatch(r"[A-Z][A-Z .,—:-]+", p[3:]):
            t = f'<span class="sc">{title_case(p[3:])}</span>'
        body += f'<p class="{c}">{t}</p>' if c else f"<p>{t}</p>"
    return page_doc("Dedication", f'<div class="dedication-page" epub:type="dedication">{pb("v")}{body}{pb("vi")}'
                    '<p class="readers-note">The dedication is missing from the copy of the 1905 printing that was '
                    'scanned. It is given here as the Dutton printings reprint it, “from the first edition.”</p></div>')


def notice_page(pages):
    text = [b for b in blocks_of(11, pages[11]) if b.kind == "p"]
    return page_doc("Notice", header("Notice") + front_marks(11) + "".join(f'<p class="first">{typeset(b.text)}</p>' for b in text)
                    + front_marks(12))


WORK = re.compile(r"^(\d{1,3}[a-d]?)\.\s+(.*)$", re.S)


def works_list(pages):
    """The List of Works: [(number, text, scan page)], and the paragraph before it."""
    entries, intro = [], []
    for pdf in range(13, 21):
        for b in blocks_of(pdf, pages[pdf]):
            if b.kind == "h" or b.text.upper().startswith("A LIST OF"):
                continue
            m = WORK.match(b.text)
            if m:
                entries.append([m.group(1), m.group(2), pdf])
            elif entries:
                entries[-1][1] += " " + b.text
            else:
                intro.append(b.text)
    return entries, intro


def works_page(pages, cited):
    entries, intro = works_list(pages)
    nums = {e[0] for e in entries}
    out = [header("A List of Some of the Works Quoted and Referred to in this Volume"), front_marks(13)]
    out += [f'<p class="first">{typeset(t)}</p>' for t in intro]
    out.append('<p class="readers-note">In this edition each reference in the text is a link to its work here, and '
               'the page numbers after each work are links back to the places it is cited.</p>')
    seen = {13}
    for num, text, pdf in entries:
        marks = ""
        if pdf not in seen:
            marks = pb(page_label(pdf))
            seen.add(pdf)
        t = typeset(text)
        t = re.sub(r"\b((?:in|of|to)\s+(?:Vol\. [IV]+ of\s+)?)(\d{1,3}[a-d]?)\b(?=[.,;)\s]|$)(?!\s*[,.]\s*\d)",
                   lambda m: m.group(1) + (f'<a class="xref" href="#w{m.group(2)}">{m.group(2)}</a>'
                                           if m.group(2) in nums else m.group(2)), t)
        t = re.sub(r"\((\d{1,3}) supra\)", lambda m: f'(<a class="xref" href="#w{m.group(1)}">{m.group(1)}</a> supra)', t)
        back = ""
        if cited.get(num):
            links = ", ".join(f'<a href="{f}#{rid}">{label}</a>' for label, f, rid in cited[num])
            back = f' <span class="cited">Cited: {links}</span>'
        out.append(f'<p class="work" id="w{num}">{marks}<span class="work-no">{num}.</span> {t}{back}</p>')
    out.append(front_marks(*[p for p in range(14, 21) if p not in seen]))
    return page_doc("List of Works", "\n".join(out))


def link_references(docs, files, works, starts=None):
    """Each bracketed reference, "[193 : 291]", becomes a link to its work in the List; returns, for each work, the
    places it is cited: (page, file, id)."""
    known = {num for num, *_ in works}
    cited = {}
    unknown = []
    for f in files:
        x = docs[f]
        marks = [(m.start(), m.group(1)) for m in re.finditer(r'<span class="pb" id="p([^"]+)"', x)]
        pos = [p for p, _ in marks]
        out, last = [], 0
        for m in re.finditer(r"\[((?:\d{1,3}[a-d]? ?: [^\[\];<]*;\s*)*\d{1,3}[a-d]? ?: [^\[\];<]*)\]", x):
            parts = re.split(r"(;\s*)", m.group(1))
            k = bisect_right(pos, m.start()) - 1
            label = marks[k][1] if k >= 0 else (starts or {}).get(f, "?")
            new = []
            for p in parts:
                mm = re.match(r"(\d{1,3}[a-d]?) ?(: .*)", p)
                mm = mm and re.match(r"(\d{1,3}[a-d]?)( : .*)", f"{mm.group(1)} {mm.group(2)}")
                if mm and mm.group(1) in known:
                    n = len(cited.setdefault(mm.group(1), [])) + 1
                    rid = f"c{mm.group(1)}-{n}"
                    cited[mm.group(1)].append((label, f, rid))
                    new.append(f'<a class="wref" id="{rid}" href="works.xhtml#w{mm.group(1)}">{mm.group(1)}</a>'
                               + mm.group(2))
                else:
                    if mm:
                        unknown.append((f, label, mm.group(1)))
                    new.append(f"{mm.group(1)}{mm.group(2)}" if mm else p)
            out.append(x[last:m.start()] + "[" + "".join(new) + "]")
            last = m.end()
        out.append(x[last:])
        docs[f] = "".join(out)
    return cited, unknown


# ---------------------------------------------------------------------------------------------------------------
# Contents, navigation, package
# ---------------------------------------------------------------------------------------------------------------

def contents_page(sections):
    rows = [front_marks(21), '<ul class="toc-list">',
            '<li><a href="dedication.xhtml">Dedication</a></li>',
            '<li><a href="notice.xhtml">Notice</a></li>',
            '<li><a href="works.xhtml">A List of Some of the Works Quoted and Referred to</a></li></ul>']
    for k, s in enumerate(sections):
        if s.number is None:
            rows.append(f'<h2 class="toc-group">Part {s.part}</h2><ul class="toc-list"><li><a href="{s.file}">'
                        f'{typeset(PARTS[s.part])}</a> <span class="toc-pg">p. {s.start}</span></li></ul>')
            continue
        if s.number == 1:
            rows.append(f'<h2 class="toc-group">Part {s.part}: {typeset(PARTS[s.part])}</h2><ul class="toc-list">')
        rows.append(f'<li><a href="{s.file}">{s.number}. {typeset(s.title)}</a> '
                    f'<span class="toc-pg">p. {s.start}</span></li>')
        if k + 1 == len(sections) or sections[k + 1].part != s.part:
            rows.append("</ul>")
    rows.append('<h2 class="toc-group">Anamnesis Edition</h2><ul class="toc-list">'
                '<li><a href="about.xhtml">About This Edition</a></li></ul>')
    rows.append(front_marks(22))
    return page_doc("Contents", header("Contents") + "\n".join(rows))


def nav_doc(sections, page_targets):
    toc = ['<li><a href="title.xhtml">Title Page</a></li>',
           '<li><a href="dedication.xhtml">Dedication</a></li>',
           '<li><a href="notice.xhtml">Notice</a></li>',
           '<li><a href="works.xhtml">List of Works Quoted</a></li>',
           '<li><a href="contents.xhtml">Contents</a></li>']
    i = 0
    while i < len(sections):
        s = sections[i]
        if s.number is None:
            toc.append(f'<li><a href="{s.file}">Part {s.part}: {typeset(PARTS[s.part])}</a></li>')
            i += 1
            continue
        group = [c for c in sections if c.part == s.part]
        toc.append(f'<li><a href="{s.file}">Part {s.part}: {typeset(PARTS[s.part])}</a><ol>'
                   + "".join(f'<li><a href="{c.file}">{c.number}. {typeset(c.title)}</a></li>' for c in group)
                   + "</ol></li>")
        i += len(group)
    toc.append('<li><a href="about.xhtml">About This Edition</a></li>')
    plist = "\n".join(f'<li><a href="{f}#p{l}">{l}</a></li>' for l, f in page_targets)
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE html>
<html xmlns="http://www.w3.org/1999/xhtml" xmlns:epub="http://www.idpf.org/2007/ops" xml:lang="en" lang="en">
<head><meta charset="UTF-8"/><title>Contents</title><link rel="stylesheet" type="text/css" href="style.css"/></head>
<body>
<nav epub:type="toc" id="toc"><h1>Contents</h1><ol>
{chr(10).join(toc)}
</ol></nav>
<nav epub:type="page-list" id="page-list" hidden="hidden"><h1>Pages</h1><ol>
{plist}
</ol></nav>
<nav epub:type="landmarks" id="landmarks" hidden="hidden"><h1>Landmarks</h1><ol>
<li><a epub:type="titlepage" href="title.xhtml">Title Page</a></li>
<li><a epub:type="toc" href="contents.xhtml">Contents</a></li>
<li><a epub:type="bodymatter" href="{sections[0].file}">Part I</a></li>
</ol></nav>
</body>
</html>
"""


def edition_credit():
    return (f'<h2 class="section-heading">This Edition</h2>'
            f'<p class="first">Anamnesis Edition {EDITION}, {EDITION_YEAR}. Prepared by {EDITOR}.</p>'
            f'<p>The latest version, the scan it was made from and the scripts that build it are at '
            f'<a href="{REPO}">{REPO.removeprefix("https://")}</a>, where you can also report a mistake.</p>')


ABOUT = ROOT / "proofreading" / "about.html"


def about_page():
    body = ABOUT.read_text(encoding="utf-8") if ABOUT.exists() else ""
    return page_doc("About This Edition", header("About This Edition") + body + edition_credit())


def opf(files, images):
    modified = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    items = ['<item id="nav" href="nav.xhtml" media-type="application/xhtml+xml" properties="nav"/>',
             '<item id="css" href="style.css" media-type="text/css"/>']
    for f in files:
        items.append(f'<item id="x-{Path(f).stem}" href="{f}" media-type="application/xhtml+xml"/>')
    for font in sorted(FONTS.glob("*.ttf")):
        items.append(f'<item id="font-{font.stem}" href="fonts/{font.name}" media-type="font/ttf"/>')
    for img in images:
        mt = "image/jpeg" if img.endswith(".jpg") else "image/png"
        props = ' properties="cover-image"' if img == "cover.jpg" else ""
        items.append(f'<item id="img-{Path(img).stem}" href="images/{img}" media-type="{mt}"{props}/>')
    spine = "\n".join(f'<itemref idref="x-{Path(f).stem}"/>' for f in files)
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<package xmlns="http://www.idpf.org/2007/opf" version="3.0" unique-identifier="bookid" xml:lang="en">
<metadata xmlns:dc="http://purl.org/dc/elements/1.1/">
<dc:identifier id="bookid">{BOOK_ID}</dc:identifier>
<dc:title>Cosmic Consciousness</dc:title>
<dc:creator>Richard Maurice Bucke</dc:creator>
<dc:contributor id="editor">{EDITOR}</dc:contributor>
<meta refines="#editor" property="role" scheme="marc:relators">edt</meta>
<dc:language>en</dc:language>
<dc:date>1905</dc:date>
<dc:publisher>Anamnesis Edition</dc:publisher>
<dc:description>A Study in the Evolution of the Human Mind. The 1905 printing (Philadelphia: Innes &amp; Sons) of the 1901 first edition, rebuilt from a scan, keeping its three sizes of type and its page numbers, with its references linked to its list of works.</dc:description>
<dc:source>https://archive.org/details/cosmicconsciousn01buck</dc:source>
<meta property="dcterms:modified">{modified}</meta>
<meta property="schema:accessMode">textual</meta>
<meta property="schema:accessMode">visual</meta>
<meta property="schema:accessModeSufficient">textual</meta>
<meta property="schema:accessibilityFeature">structuralNavigation</meta>
<meta property="schema:accessibilityFeature">printPageNumbers</meta>
<meta property="schema:accessibilityFeature">alternativeText</meta>
<meta property="schema:accessibilityFeature">table</meta>
<meta property="schema:accessibilityHazard">none</meta>
<meta property="schema:accessibilitySummary">Headings, linked notes and references, the printed page numbers, and a description of every picture.</meta>
<meta property="pageBreakSource">Cosmic Consciousness, Innes &amp; Sons, Philadelphia, 1905</meta>
</metadata>
<manifest>
{chr(10).join(items)}
</manifest>
<spine>
{spine}
</spine>
</package>
"""


def with_dimensions(doc):
    """Give every image its width and height, which KOReader needs to lay out a page before the image loads."""
    def add(m):
        tag = m.group(0)
        src = re.search(r'src="images/([^"]+)"', tag)
        if " width=" in tag or not src:
            return tag
        name = src.group(1)
        with Image.open(COVER if name == "cover.jpg" else FIGURES / name) as im:
            w, h = im.size
        return tag.replace("<img ", f'<img width="{w}" height="{h}" ', 1)
    return re.sub(r"<img [^>]*>", add, doc)


def main():
    pages = load_pages()
    build_vocab(pages)
    sections = build_sections(pages)

    docs = {}
    if COVER.exists():
        docs["cover.xhtml"] = page_doc("Cover", '<div class="cover"><img src="images/cover.jpg" alt="Cover"/></div>')
    docs["frontispiece.xhtml"] = frontispiece_page()
    docs["title.xhtml"] = title_page()
    docs["dedication.xhtml"] = dedication_page()
    docs["notice.xhtml"] = notice_page(pages)
    docs["works.xhtml"] = ""
    docs["contents.xhtml"] = contents_page(sections)
    nnotes = 0
    for s in sections:
        docs[s.file], n = chapter_doc(s)
        nnotes += n
    docs["about.xhtml"] = about_page()
    works = works_list(pages)[0]
    cited, unknown = link_references(docs, [s.file for s in sections], works, {s.file: s.start for s in sections})
    docs["works.xhtml"] = works_page(pages, cited)

    page_targets = []
    for f, x in docs.items():
        page_targets += [(l, f) for l in re.findall(r'<span class="pb" id="p([^"]+)"', x)]
    order = {l: i for i, l in enumerate([*ROMAN, *map(str, range(1, 400))])}
    page_targets.sort(key=lambda t: order[t[0]])
    if len({l for l, _ in page_targets}) != len(page_targets):
        sys.exit("a page marker is in the book twice")

    files = list(docs)
    images = ((["cover.jpg"] if COVER.exists() else [])
              + sorted(p.name for p in FIGURES.glob("*") if p.suffix in (".png", ".jpg")))
    OUT.parent.mkdir(exist_ok=True)
    tmp = OUT.with_suffix(".tmp.epub")
    docs = {f: with_dimensions(d) for f, d in docs.items()}
    with zipfile.ZipFile(tmp, "w") as z:
        z.writestr(zipfile.ZipInfo("mimetype"), "application/epub+zip", compress_type=zipfile.ZIP_STORED)
        z.writestr("META-INF/container.xml", """<?xml version="1.0" encoding="UTF-8"?>
<container version="1.0" xmlns="urn:oasis:names:tc:opendocument:xmlns:container">
<rootfiles><rootfile full-path="OEBPS/package.opf" media-type="application/oebps-package+xml"/></rootfiles>
</container>
""", compress_type=zipfile.ZIP_DEFLATED)
        z.writestr("OEBPS/package.opf", opf(files, images), compress_type=zipfile.ZIP_DEFLATED)
        z.writestr("OEBPS/nav.xhtml", nav_doc(sections, page_targets), compress_type=zipfile.ZIP_DEFLATED)
        z.writestr("OEBPS/style.css", CSS.read_text(encoding="utf-8"), compress_type=zipfile.ZIP_DEFLATED)
        for f, d in docs.items():
            z.writestr(f"OEBPS/{f}", d, compress_type=zipfile.ZIP_DEFLATED)
        for font in sorted(FONTS.glob("*.ttf")):
            z.write(font, f"OEBPS/fonts/{font.name}", compress_type=zipfile.ZIP_DEFLATED)
        if COVER.exists():
            z.write(COVER, "OEBPS/images/cover.jpg", compress_type=zipfile.ZIP_STORED)
        for img in images:
            if img != "cover.jpg":
                z.write(FIGURES / img, f"OEBPS/images/{img}", compress_type=zipfile.ZIP_STORED)
    tmp.replace(OUT)
    print(f"Built {OUT.relative_to(ROOT)} ({OUT.stat().st_size / 1e6:.1f} MB): {len(sections)} parts and chapters, "
          f"{nnotes} notes, {sum(len(v) for v in cited.values())} references linked ({len(unknown)} to unknown "
          f"works), {len(page_targets)} page markers")
    for u in unknown[:20]:
        print("  unknown work:", u)


if __name__ == "__main__":
    main()
