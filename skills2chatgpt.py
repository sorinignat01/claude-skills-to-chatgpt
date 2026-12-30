#!/usr/bin/env python3
"""Pack Claude skills so they can be uploaded to ChatGPT.

    python3 skills2chatgpt.py                       # packs ~/.claude/skills into ./chatgpt-skills
    python3 skills2chatgpt.py SKILLS_DIR [MORE...] -o OUT_DIR

Your skills are only read, never changed."""
import argparse, os, re, sys, zipfile
from pathlib import Path

SKIP_DIRS = {'node_modules', '.git', '__pycache__', '.venv', 'venv', '.in_use'}
SKIP_FILES = {'.DS_Store', 'Thumbs.db'}
# shortcut: only well-known key shapes, use a real scanner (gitleaks) before sharing the output with others
# the lookbehind avoids matches inside embedded base64 data such as fonts
SECRET = re.compile(rb'(?<![A-Za-z0-9+/_-])(?:sk-[A-Za-z0-9_-]{20,}|AKIA[0-9A-Z]{16}|gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{30,}'
                    rb'|AIza[0-9A-Za-z_-]{35}|xox[abprs]-[A-Za-z0-9-]{10,}|eyJhbGciOi[A-Za-z0-9_-]{20,})'
                    rb'|-----BEGIN [A-Z ]*PRIVATE KEY')


def skill_files(skill):
    """Regular files of a skill. Links are left out: they can point outside the skill."""
    for folder, dirs, names in os.walk(skill):
        dirs[:] = sorted(d for d in dirs if d not in SKIP_DIRS)
        for name in sorted(names):
            path = Path(folder, name)
            if name not in SKIP_FILES and not name.startswith('._') and not path.is_symlink():
                yield path


def is_secret(path):
    return path.name == '.env' or bool(SECRET.search(path.read_bytes()))


def convert(sources, out):
    """Returns (packed skill names, {skipped skill name: reason})."""
    packed, skipped, sections = [], {}, []
    for source in sources:
        for skill in sorted(p for p in Path(source).iterdir() if (p / 'SKILL.md').is_file()):
            name = skill.name
            if name in packed:
                skipped[f'{name} ({source})'] = 'same name as a skill already packed'
                continue
            files = list(skill_files(skill.resolve()))
            leaks = [f.name for f in files if is_secret(f)]
            if leaks:
                skipped[name] = 'possible key or password in ' + ', '.join(leaks)
                continue
            (out / 'skills').mkdir(parents=True, exist_ok=True)
            with zipfile.ZipFile(out / 'skills' / f'{name}.zip', 'w', zipfile.ZIP_DEFLATED, strict_timestamps=False) as z:
                for f in files:
                    z.write(f, Path(name, f.relative_to(skill.resolve())))
            extra = [f.relative_to(skill.resolve()).as_posix() for f in files if f.name != 'SKILL.md']
            text = (skill / 'SKILL.md').read_text(encoding='utf-8', errors='replace').strip()
            if extra:
                text += f'\n\n**Extra files, in `skills/{name}.zip`:**\n' + '\n'.join(f'- {e}' for e in extra[:40])
                if len(extra) > 40: text += f'\n- ... and {len(extra) - 40} more'
            sections.append(f'---\n\n# SKILL: {name}\n\n{text}\n')
            packed.append(name)
    if packed:
        index = '\n'.join(f'- {n}' for n in packed)
        (out / 'ALL-SKILLS.md').write_text(
            f'# My skills\n\nThis file holds {len(packed)} skills, one per section. In each one, `description` says WHEN to use the '
            'skill and the text below it says HOW. When my request matches a description, follow that skill.\n\n'
            f'## Index\n\n{index}\n\n' + '\n'.join(sections), encoding='utf-8')
    return packed, skipped


def main():
    p = argparse.ArgumentParser(description='Pack Claude skills so they can be uploaded to ChatGPT.')
    p.add_argument('skills', nargs='*', type=Path, default=[Path.home() / '.claude' / 'skills'],
                   help='folders that contain skills (default: ~/.claude/skills)')
    p.add_argument('-o', '--out', type=Path, default=Path('chatgpt-skills'), help='output folder, must be new or empty')
    a = p.parse_args()
    for source in a.skills:
        if not source.is_dir(): p.error(f'not a folder: {source}')
    if a.out.exists() and (not a.out.is_dir() or any(a.out.iterdir())): p.error(f'{a.out} already exists and is not empty')
    packed, skipped = convert(a.skills, a.out)
    for name, why in skipped.items(): print(f'SKIPPED {name}: {why}', file=sys.stderr)
    if not packed: sys.exit('No skill packed.')
    print(f'{len(packed)} skills packed in {a.out}/skills, all the texts in {a.out}/ALL-SKILLS.md')


if __name__ == '__main__': main()
