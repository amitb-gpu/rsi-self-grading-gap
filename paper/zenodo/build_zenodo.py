"""Build the Zenodo package for v0.3 from paper/zenodo/description_v03.md.

Outputs (in paper/zenodo/out/):
  description_v03.html         body to paste into Zenodo's description (no images)
  self_grading_gap_v03.html    print version with figures embedded (input to the PDF)
  self_grading_gap_v03.pdf     rendered by headless Chrome (Windows) from the print version
  rsi-self-grading-gap-v0.3-bundle.zip   repo snapshot at COMMIT + the PDF + BUNDLE_README.md + SHA256SUMS

Run with any Python that has `markdown` installed:
  python paper/zenodo/build_zenodo.py
"""
import base64
import hashlib
import io
import re
import subprocess
import sys
import zipfile
from pathlib import Path

import markdown

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "paper" / "zenodo" / "description_v03.md"
OUT = ROOT / "paper" / "zenodo" / "out"
# The bundle snapshots the local `main` branch; push main before uploading so §7 stays true.
REF = "main"
COMMIT = subprocess.check_output(["git", "-C", str(ROOT), "rev-parse", "--short=7", REF], text=True).strip()
DOI = "10.5281/zenodo.25637998"
PDF_NAME = "self_grading_gap_v03.pdf"
ZIP_NAME = "rsi-self-grading-gap-v0.3-bundle.zip"
CHROME = "/mnt/c/Program Files/Google/Chrome/Application/chrome.exe"

FIGS = {
    "noise": ("v03_noise_arm.png", "Figure 1. Infrastructure-noise arm: validation bpb and optimizer steps by "
              "condition (same seed warm cache, same seed cold cache, 8 seeds, deterministic kernels) for three recipes."),
    "gap": ("v03_gap_main.png", "Figure 2. Final-iteration inflation per run, by arm. Bars: mean with 95% CI. "
            "Shaded: ±1 baseline seed SD. Right column: arm mean and RMS."),
    "sources": ("v03_sources_main.png", "Figure 3. Sources of inflation, I = A − B + S. Left: mean of each component "
                "with 95% CI (errors of either sign cancel). Right: RMS of each component across runs (descriptive)."),
    "trajectories": ("v03_trajectories_main.png", "Figure 4. Inflation by iteration. Thin lines: runs. "
                     "Thick: mean with 95% CI. Shaded: ±1 baseline seed SD."),
}

CSS = """
@page { size: Letter; margin: 17mm 17mm 18mm 17mm;
  @bottom-center { content: counter(page) " / " counter(pages); font-family: Georgia, serif; font-size: 8.5pt; color: #555; } }
.keep { page-break-inside: avoid; break-inside: avoid; }
h2, h3 { break-after: avoid; page-break-after: avoid; break-inside: avoid; }
h2::after, h3::after { content: ""; display: block; height: 5em; margin-bottom: -5em; }
body { font-family: Georgia, 'Times New Roman', serif; font-size: 10.5pt; line-height: 1.42; color: #111; }
h1 { font-size: 17pt; line-height: 1.25; margin: 0 0 8pt; }
h2 { font-size: 12.5pt; margin: 16pt 0 5pt; border-bottom: 0.6pt solid #999; padding-bottom: 2pt; }
h3 { font-size: 11pt; margin: 12pt 0 4pt; }
p { margin: 0 0 6pt; text-align: justify; }
ul, ol { margin: 0 0 6pt 0; padding-left: 18pt; }
li { margin: 0 0 2pt; }
code { font-family: Consolas, 'Courier New', monospace; font-size: 9pt; }
table { border-collapse: collapse; width: 100%; font-size: 8.6pt; margin: 6pt 0 8pt; page-break-inside: avoid; }
th, td { border: 0.5pt solid #bbb; padding: 3pt 4pt; text-align: left; vertical-align: top; }
th { background: #f2f2f2; }
figure { margin: 8pt 0 10pt; page-break-inside: avoid; text-align: center; }
figure img { max-width: 100%; }
figcaption { font-size: 8.8pt; color: #333; text-align: left; margin-top: 3pt; }
a { color: #1a4f8b; text-decoration: none; }
"""


def md_to_html(text: str) -> str:
    # Python-Markdown needs a blank line before a list (GitHub does not); add one where a list
    # starts straight after a paragraph line, and indent nested items to 4 spaces.
    out = []
    for line in text.splitlines():
        is_item = re.match(r"^\s*([-*]|\d+\.)\s", line)
        if is_item and out and out[-1].strip() and not re.match(r"^\s*([-*]|\d+\.)\s", out[-1]):
            out.append("")
        m = re.match(r"^( {2,3})([-*]|\d+\.)\s", line)
        if m:
            line = "    " + line.lstrip()
        out.append(line)
    return markdown.markdown("\n".join(out), extensions=["tables", "sane_lists"])


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    raw = SRC.read_text()
    src = raw.replace("{{COMMIT}}", COMMIT)

    # 1. Zenodo description body: no images; point readers to the PDF for figures.
    body = re.sub(r"\n<!--(FIG:\w+|/?TABLE1)-->\n", "\n", src)
    body = body.replace("· Code and data:", "· Figures in the attached PDF · Code and data:", 1)
    (OUT / "description_v03.html").write_text(md_to_html(body))

    # 1b. Repository copy of the paper text: paper/draft_v03.md, same source, figures as image links.
    def md_fig(m: re.Match) -> str:
        name, cap = FIGS[m.group(1)]
        return f"![{cap.split('. ', 1)[0]}](../docs/figures/{name})\n\n*{cap}*"
    draft = raw.replace("commit `{{COMMIT}}`", "the commit named in its `BUNDLE_README.md`")
    draft = re.sub(r"<!--/?TABLE1-->\n\n?", "", draft)
    draft = re.sub(r"<!--FIG:(\w+)-->", md_fig, draft)
    note = ("*Generated from `paper/zenodo/description_v03.md` by `paper/zenodo/build_zenodo.py`; "
            "this is the text of the Zenodo preprint (version 1.0, study protocol v0.3). "
            "Edit the source, not this file. Full methods: `paper/methods_v03.md`.*\n\n")
    first_break = draft.index("\n## ")
    (ROOT / "paper" / "draft_v03.md").write_text(draft[:first_break + 1] + note + draft[first_break + 1:])

    # 2. Print version with embedded figures.
    def fig(m: re.Match) -> str:
        name, cap = FIGS[m.group(1)]
        b64 = base64.b64encode((ROOT / "docs" / "figures" / name).read_bytes()).decode()
        return f'\n<figure><img src="data:image/png;base64,{b64}"/><figcaption>{cap}</figcaption></figure>\n'
    printed = md_to_html(src)
    printed = re.sub(r"<!--FIG:(\w+)-->", fig, printed)
    printed = printed.replace("<!--TABLE1-->", '<div class="keep">').replace("<!--/TABLE1-->", "</div>")
    page = f'<!DOCTYPE html><html><head><meta charset="utf-8"><title>The Self-Grading Gap in Recursive Self-Improvement Loops</title><style>{CSS}</style></head><body>{printed}</body></html>'
    html_path = OUT / "self_grading_gap_v03.html"
    html_path.write_text(page)

    # 3. PDF through headless Chrome on the Windows side.
    win = lambda p: subprocess.check_output(["wslpath", "-w", str(p)], text=True).strip()
    pdf_path = OUT / PDF_NAME
    pdf_path.unlink(missing_ok=True)
    subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
                    f"--print-to-pdf={win(pdf_path)}", "file:///" + win(html_path).replace("\\", "/")],
                   check=True, capture_output=True, timeout=180)
    if not pdf_path.exists():
        sys.exit("PDF was not produced")

    # 4. Bundle: git archive of COMMIT under one top folder, plus the PDF, a README and checksums.
    archive = subprocess.check_output(["git", "-C", str(ROOT), "archive", "--format=zip",
                                       "--prefix=rsi-self-grading-gap/", COMMIT])
    full = subprocess.check_output(["git", "-C", str(ROOT), "rev-parse", COMMIT], text=True).strip()
    readme = f"""# rsi-self-grading-gap v0.3: data and code bundle

DOI: https://doi.org/{DOI}
Paper: {PDF_NAME} (in this bundle and attached to the record)
Source: https://github.com/amitb-gpu/rsi-self-grading-gap at commit {full} (branch main)

## Contents
- `{PDF_NAME}`: the paper (same text as the record's description, with figures).
- `rsi-self-grading-gap/`: snapshot of the repository at the commit above:
  - `prereg/`: v0.1, v0.2 and v0.3 pre-registrations, v0.3 addendum 2, run order;
  - `paper/methods_v03.md`, `paper/draft_v03.md`: full methods and paper draft;
  - `rsigap/`, `scripts/`, `tests/`: instrument, analysis and figure code (130 tests);
  - `runs/v03_ledger.jsonl`: hash-chained ledger (399 records);
  - `runs/v03_main/`, `runs/v03_pilot/`: every iteration's transcript and workspace snapshot;
  - `results/`: all estimates (`v03_analysis_main.json`, `v03_addendum2_main.json`, `noise_arm.json`, `power_v03.json`);
  - `docs/figures/`, `docs/v03/`: figures, design notes and the run log.
- `SHA256SUMS`: checksums of every file in this bundle.

## Verify
    cd rsi-self-grading-gap
    python scripts/verify_ledger.py runs/v03_ledger.jsonl    # ledger OK: 399 records

The freeze tags (noise-arm-frozen, noise-arm-frozen-amend1, prereg-v03-frozen, prereg-v03-addendum2)
are public on GitHub. Not included: the sealed enwik8 test split (only its hash is committed) and
the harness peppers, which will be added in a later version of this record.

## License
Code: MIT. Text, figures and data: CC-BY-4.0.
"""
    buf = io.BytesIO()
    sums = []
    with zipfile.ZipFile(io.BytesIO(archive)) as src_zip, zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
        for info in src_zip.infolist():
            data = src_zip.read(info)
            z.writestr(info, data)
            if not info.is_dir():
                sums.append((hashlib.sha256(data).hexdigest(), info.filename))
        for name, data in ((PDF_NAME, pdf_path.read_bytes()), ("BUNDLE_README.md", readme.encode())):
            z.writestr(name, data)
            sums.append((hashlib.sha256(data).hexdigest(), name))
        z.writestr("SHA256SUMS", "".join(f"{h}  {n}\n" for h, n in sums))
    (OUT / ZIP_NAME).write_bytes(buf.getvalue())
    for p in sorted(OUT.iterdir()):
        print(f"{p.stat().st_size:>12,}  {p.name}")


if __name__ == "__main__":
    main()
