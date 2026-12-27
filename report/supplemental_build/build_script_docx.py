"""Build report/script.docx (the presentation script) without Word automation.

Reuses report/bonus_progress.docx's own styles, fonts and page setup, so the
script looks like the progress reports; only the body text is replaced.
Refuses to overwrite an existing script.docx (the author edits that file).

    python report/supplemental_build/build_script_docx.py

AI assistance: written by Claude (Anthropic), 2026-12-02, at the author's
request; the script text is a draft for the author to revise. See SOURCES.md section 8.
"""
import re
import zipfile
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent.parent.parent
TEMPLATE = ROOT / "report" / "bonus_progress.docx"
OUT = ROOT / "report" / "script.docx"

WORDS_NOTE = ("Solo presentation, 2 minutes 30 seconds (about 360 words, about 2 min 20 s at a normal "
              "speaking pace). Times are targets; the notes in brackets say which part of the poster to point to.")

SECTIONS = [
    ("0:00–0:20", "Task and why it matters", "Point to the title and the foam-cup photo (section 2).",
     "Hi, I'm Kunyuan. My project asks: given a photo of one piece of waste, which of the Region of Peel's three "
     "curbside bins does it belong in: recycling, organics or garbage? That's harder than recognising the object, "
     "because Peel's rules surprise people. These foam cups are recyclable here, but coffee-cup lids are garbage."),
    ("0:20–0:45", "Data and metric", "Point to section 2.",
     "I used 14,500 photos of 29 item types from Kaggle and mapped each type to a bin using Peel's rules. Most "
     "photos are recycling, so always answering recycling already gets 69% accuracy. That's why my main metric is "
     "macro-F1: the F1 score of each bin, averaged equally. Always-recycling scores only 0.27 on it."),
    ("0:45–1:10", "The four approaches", "Point to section 3.",
     "All four approaches get the same photo and give one bin. First, me: I labelled 45 test photos by hand. "
     "Second, an OpenCV rule that looks only at colour. Third, deep learning: a pretrained MobileNetV2 with a small "
     "new layer trained on my photos. Fourth, an LLM, Gemma 4, run on my laptop with Peel's rules in the prompt."),
    ("1:10–1:45", "Main result", "Point to the results chart (section 4).",
     "Deep learning scores best, 0.94 on the full test set. But I found that about half the test photos also "
     "appear in the training set. On the photos with no copy, deep learning drops to 0.89, its fair score, while "
     "the rule and the LLM don't change, because they never trained on photos. It still clearly beats the LLM, at "
     "0.61, and the rule, at 0.43. Against me on the 45 photos, the difference is within the uncertainty, so I "
     "can't say it beats a human."),
    ("1:45–2:05", "How they fail", "Point to the examples (section 5).",
     "Each approach fails differently. I made rule mistakes, like putting cup lids in recycling. The colour rule "
     "judges colour, not material, so white foam goes to garbage. The LLM recognises items but follows habits from "
     "elsewhere, calling most foam and paper cups garbage."),
    ("2:05–2:30", "Trade-offs and recommendation", "Point to sections 6 and 7.",
     "Everything ran on my laptop CPU. Deep learning takes 0.17 seconds a photo; the LLM takes 17 to 28 times "
     "longer. So I'd recommend deep learning for a photo-based sorting aid: most accurate and cheapest to run. Its "
     "main limitation is that it was tested on web photos with many duplicates, so how well it works on real "
     "kitchen photos is still unknown. Thank you."),
]


def para(text, style=None, bold=False, italic=False, size_half_points=None, space_after=None,
         black_heading=False):
    ppr = ""
    if style or space_after is not None:
        ppr = "<w:pPr>"
        if style:
            ppr += f'<w:pStyle w:val="{style}"/>'
        if space_after is not None:
            ppr += f'<w:spacing w:after="{space_after}"/>'
        ppr += "</w:pPr>"
    rpr = ""
    if black_heading:
        # As in the bonus report: the heading style is overridden to black Calibri 12 pt bold.
        ppr = ppr.replace("</w:pPr>", '<w:spacing w:before="200" w:after="80"/></w:pPr>')
        rpr = ('<w:rPr><w:rFonts w:ascii="Calibri" w:hAnsi="Calibri" w:asciiTheme="minorHAnsi" w:hAnsiTheme="minorHAnsi"/>'
               '<w:b/><w:color w:val="000000"/><w:sz w:val="24"/><w:szCs w:val="24"/></w:rPr>')
    elif bold or italic or size_half_points:
        rpr = "<w:rPr>" + ("<w:b/>" if bold else "") + ("<w:i/>" if italic else "")
        if size_half_points:
            rpr += f'<w:sz w:val="{size_half_points}"/><w:szCs w:val="{size_half_points}"/>'
        rpr += "</w:rPr>"
    return f'<w:p>{ppr}<w:r>{rpr}<w:t xml:space="preserve">{escape(text)}</w:t></w:r></w:p>'


def main():
    if OUT.exists():
        raise SystemExit("script.docx already exists; not overwriting")
    words = sum(len(s[3].split()) for s in SECTIONS)

    src = zipfile.ZipFile(TEMPLATE)
    template_doc = src.read("word/document.xml").decode("utf-8")
    root_open = re.match(r"(<\?xml[^>]*>\s*<w:document[^>]*>)", template_doc).group(1)
    sect = re.findall(r"<w:sectPr.*?</w:sectPr>", template_doc, re.S)[-1]

    body = [para("Waste Stream Classification – CSC211H5 Presentation Script", bold=True, size_half_points=28, space_after=160),
            para("Kunyuan Hu · CSC211H5 Project Showcase · December 2026", space_after=160),
            para(WORDS_NOTE, italic=True)]
    for time, title, cue, text in SECTIONS:
        body.append(para(f"{time}   {title}", style="Heading1", black_heading=True))
        body.append(para(f"[{cue}]", italic=True))
        body.append(para(text))
    document = root_open + "<w:body>" + "".join(body) + sect + "</w:body></w:document>"

    # Copy every part except the template's body and its pictures; drop the picture links.
    rels = src.read("word/_rels/document.xml.rels").decode("utf-8")
    rels = re.sub(r'<Relationship [^>]*Target="media/[^"]+"[^>]*/>', "", rels)
    with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED) as out:
        for item in src.infolist():
            if item.filename == "word/document.xml" or item.filename.startswith("word/media/"):
                continue
            data = rels.encode("utf-8") if item.filename == "word/_rels/document.xml.rels" else src.read(item.filename)
            out.writestr(item, data)
        out.writestr("word/document.xml", document.encode("utf-8"))
    print(f"wrote {OUT} ({words} spoken words)")


if __name__ == "__main__":
    main()
