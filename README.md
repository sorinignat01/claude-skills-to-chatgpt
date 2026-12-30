# Claude Skills to ChatGPT

Take the skills you wrote for Claude and use them in ChatGPT. One Python file, nothing to install.

It creates:

- **`skills/<name>.zip`**: one zip per skill, with its `SKILL.md`, scripts and references, ready to upload.
- **`ALL-SKILLS.md`**: the text of every skill in one file with an index. Add it to a Project or a custom GPT if your account has no Skills page.

## Use it

You need Python 3.9 or newer.

```bash
python3 skills2chatgpt.py
```

This packs everything in `~/.claude/skills` into `./chatgpt-skills`. To choose the folders yourself:

```bash
python3 skills2chatgpt.py path/to/skills another/folder -o my-output
```

If two folders have a skill with the same name, the first one wins.

Then, in ChatGPT, open **Skills**, choose **Create**, then **Upload from your computer**, and pick one zip at a time. The page may differ or be missing depending on your plan: see the [OpenAI help page](https://help.openai.com/en/articles/20001066-skills).

## What it leaves out

- `node_modules`, `.git`, caches and virtual environments.
- Links, because they can point to files outside the skill.
- Any skill with something that looks like an API key, a private key or a `.env` file. It tells you which file to clean.

Your original skills are only read, never changed.

## Good to know

- Both apps use the same `SKILL.md` format, so the text is not rewritten. Steps that need Claude-only tools, such as an MCP server or a local app, will not run in ChatGPT.
- If ChatGPT refuses a zip because of its size, remove the examples you don't need from a copy of the skill and pack it again.
- Check the license of skills made by other people before you share them.

## Test

```bash
python3 test_skills2chatgpt.py
```

Not affiliated with Anthropic or OpenAI. [MIT license](LICENSE).
