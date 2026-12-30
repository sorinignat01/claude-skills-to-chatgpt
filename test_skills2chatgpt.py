"""python3 test_skills2chatgpt.py"""
import tempfile, zipfile
from pathlib import Path
from skills2chatgpt import convert

with tempfile.TemporaryDirectory() as t:
    src, out = Path(t, 'src'), Path(t, 'out')
    def put(path, text='x'):
        (src / path).parent.mkdir(parents=True, exist_ok=True); (src / path).write_text(text)
    put('good/SKILL.md', '---\nname: good\ndescription: Use for tests.\n---\nDo it well.')
    put('good/scripts/run.py', 'font = "d09GMgAB' + 'AKIA' + 'B' * 16 + '"'); put('good/node_modules/big.js'); put('good/.DS_Store')
    put('leaky/SKILL.md'); put('leaky/config.json', 'key = "sk-' + 'a1' * 15 + '"')
    put('not-a-skill/readme.txt'); put('outside.txt')
    (src / 'good/link.txt').symlink_to(src / 'outside.txt')
    packed, skipped = convert([src, src], out)
    assert packed == ['good'], packed
    assert 'config.json' in skipped['leaky'] and not (out / 'skills/leaky.zip').exists()
    assert any('same name' in why for why in skipped.values())
    assert sorted(zipfile.ZipFile(out / 'skills/good.zip').namelist()) == ['good/SKILL.md', 'good/scripts/run.py']
    text = (out / 'ALL-SKILLS.md').read_text()
    assert 'Do it well.' in text and '- scripts/run.py' in text and 'leaky' not in text
print('ok')
