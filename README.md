# Axin Research Production · 科研出品 Skill

A Codex skill for evidence-led scientific writing, coherent publication figures, and revision quality control. It preserves a preferred visual reference while incorporating new verified scientific results.

## Features / 特色

- Evidence-to-claim organization, without turning a manuscript into an experiment diary.
- Reusable Matplotlib visual style: restrained palette, consistent typography, editable SVG/PDF, high-resolution PNG.
- Revision workflow: use the preferred version as visual baseline; replace, integrate, or move supplementary evidence rather than endlessly accumulating content.
- A local PDF comparison utility that renders every page and flags potential density or whitespace issues for human review.
- Works alongside specialist skills such as Nature Figure; journal policies and the user's chosen template take priority.

所有科学数据、作者原文、公式与参考文献必须来自用户授权的项目。Skill 不包含任何私有研究材料，不自动投稿，不以画图或语言润色代替事实核验。

## Install / 安装

Clone into a user skill directory. For Codex installations using `~/.agents/skills`:

```bash
mkdir -p ~/.agents/skills
git clone https://github.com/Panda-of-Axin/axin-research-production.git ~/.agents/skills/axin-research-production
```

Windows PowerShell:

```powershell
New-Item -ItemType Directory -Force "$HOME\.agents\skills" | Out-Null
git clone https://github.com/Panda-of-Axin/axin-research-production.git "$HOME\.agents\skills\axin-research-production"
```

If your installation uses `~/.codex/skills` instead, use that directory. Install in one discovery location only. Restart Codex if the skill does not appear.

## Usage / 使用

```text
Use $axin-research-production to revise this manuscript.
Use the preferred earlier version as the visual baseline and the newest verified data as the scientific source.
Preserve the evidence, integrate rather than append, and render and inspect the final PDF.
```

Optional local helpers (Python 3.9+):

```bash
python -m pip install matplotlib Pillow PyMuPDF
python scripts/pdf_compare.py --baseline old.pdf --candidate new.pdf --out qa-review
```

The helper generates all-page contact sheets and JSON review cues; automated cues are **not** a substitute for reading-size visual inspection. No external service or data upload is required by the helper. Under `assets/`, `axin_figstyle.py` provides `apply_style`, `panel_title`, and `save_figure`.

## Scope and safety

Use for scholarly manuscripts, scientific figures, derivation handbooks, and substantive research presentations or revisions. Respect official publication policies, real evidence, author responsibility, explicit user preferences, and confidentiality. The skill includes no unpublished papers, project datasets, credentials, or reference PDFs.

Licensed under MIT.
