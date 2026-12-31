"""Read-only PDF review cues and all-page contact sheets. Not a visual pass/fail oracle."""
import argparse, json, math, statistics
from pathlib import Path
import fitz
from PIL import Image, ImageDraw

def inspect(pdf, out, label, width, cols):
    doc = fitz.open(pdf)
    pages = []
    thumbs = []
    try:
        for i, page in enumerate(doc):
            if page.rect.width <= 0 or page.rect.height <= 0:
                raise ValueError(f"Invalid page size: {i+1}")
            scale = width / page.rect.width
            pix = page.get_pixmap(matrix=fitz.Matrix(scale, scale), colorspace=fitz.csRGB, alpha=False)
            im = Image.frombytes("RGB", (pix.width, pix.height), pix.samples)
            thumbs.append(im)
            # Exclude outer header/footer margins for a coarse content density cue.
            body = im.crop((0, round(im.height*.10), im.width, round(im.height*.90))).convert("L")
            hist = body.histogram()
            density = sum(hist[:230]) / max(1, sum(hist))
            # A long horizontal blank band can be missed by page-average density.
            def longest_blank(img):
                mask = img.point(lambda value: 255 if value < 230 else 0)
                pixels = mask.tobytes()
                run = longest = 0
                for y in range(img.height):
                    row = pixels[y*img.width:(y+1)*img.width]
                    if row.count(255) <= max(1, round(img.width*.004)):
                        run += 1
                        longest = max(longest, run)
                    else:
                        run = 0
                return longest/max(1,img.height)
            blank_band = longest_blank(body)
            # Half-page cues specifically catch asymmetric two-column cavities;
            # review only if layout is actually two-column.
            left_blank = longest_blank(body.crop((round(body.width*.08),0,round(body.width*.47),body.height)))
            right_blank = longest_blank(body.crop((round(body.width*.53),0,round(body.width*.92),body.height)))
            spans = [s for b in page.get_text("dict")["blocks"] if b["type"] == 0
                     for l in b["lines"] for s in l["spans"] if s["text"].strip()]
            sizes = [round(s["size"], 2) for s in spans]
            pages.append(dict(page=i+1, width_pt=round(page.rect.width,2), height_pt=round(page.rect.height,2),
                              words=len(page.get_text("words")), min_text_pt=min(sizes,default=None),
                              median_text_pt=statistics.median(sizes) if sizes else None,
                              body_ink_fraction=round(density,5), longest_blank_band_fraction=round(blank_band,5),
                              review_long_blank_band=bool(blank_band > .18), left_blank_band_fraction=round(left_blank,5),
                              right_blank_band_fraction=round(right_blank,5),
                              review_column_blank_if_two_column=bool(max(left_blank,right_blank)>.20)))
        if not pages:
            raise ValueError("Empty PDF")
    finally:
        doc.close()
    median = statistics.median(x["body_ink_fraction"] for x in pages)
    for x in pages:
        x["review_low_density"] = bool(median > 0 and x["body_ink_fraction"] < .55*median)
    sheets = []
    per_sheet = cols*4
    for k in range(0,len(thumbs),per_sheet):
        part = thumbs[k:k+per_sheet]
        cell_h = max(i.height for i in part) + 35
        canvas = Image.new("RGB", (cols*(width+20), math.ceil(len(part)/cols)*cell_h), "#e7e9eb")
        draw = ImageDraw.Draw(canvas)
        for j,im in enumerate(part):
            x=(j%cols)*(width+20)+10; y=(j//cols)*cell_h+23
            draw.text((x,y-18),f"{label} page {k+j+1}", fill="#193549")
            canvas.paste(im,(x,y))
        sheet = out/f"{label}_{k//per_sheet+1:02}.png"
        canvas.save(sheet); sheets.append(sheet.name)
    return dict(page_count=len(pages),median_body_ink_fraction=median,pages=pages,sheets=sheets)

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--baseline", type=Path, required=True)
    p.add_argument("--candidate", type=Path, required=True)
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--width",type=int,default=320)
    p.add_argument("--cols",type=int,default=4)
    a=p.parse_args()
    if not 180<=a.width<=800 or not 1<=a.cols<=6:
        p.error("width must be 180–800; cols must be 1–6")
    if not a.baseline.is_file() or not a.candidate.is_file():
        p.error("Both PDFs must exist")
    if a.out.exists() and (not a.out.is_dir() or any(a.out.iterdir())):
        p.error("Use a new or empty output directory")
    a.out.mkdir(parents=True, exist_ok=True)
    r={"notice":"Metrics are review cues; manually inspect every rendered page at reading size.",
       "baseline":inspect(a.baseline,a.out,"baseline",a.width,a.cols),
       "candidate":inspect(a.candidate,a.out,"candidate",a.width,a.cols)}
    r["page_delta"]=r["candidate"]["page_count"]-r["baseline"]["page_count"]
    (a.out/"review.json").write_text(json.dumps(r,ensure_ascii=False,indent=2),encoding="utf-8")
    print(f"Rendered baseline {r['baseline']['page_count']} pages, candidate {r['candidate']['page_count']} pages. Review: {a.out}")
if __name__=="__main__": main()
