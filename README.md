# Flinger skills

Skills that let an AI assistant put a web app online with Flinger.

## What a skill is

A skill is a set of written instructions that an AI assistant loads when a task calls for it. It tells the assistant how to do that task the way its author intended.

## What Flinger does

Flinger (flinger.ai) puts AI-built web apps online at a live address, and no account is needed to deploy. Apps that nobody claims are taken down after 1 hour.

## Install

The generated folders in this repo hold the files for each tool:

- `skills/`: the skills as plain `SKILL.md` folders
- `zips/`: the same skills as zip files, plus `flinger-chat.zip` (attach it to any AI chat) and `flinger-llm.zip`
- `llm/`: the skill for any other model (Gemini, Grok, Mistral, Llama, DeepSeek, Qwen, GLM): instructions, knowledge, tool definitions and a small runner
- `chatgpt/`: files for the ChatGPT custom GPT (OpenAI has stopped new custom GPTs, so use `flinger-chat.zip` in a ChatGPT chat instead)
- `rules/`: rule files for editors and CLIs

### Claude Code

```sh
curl -fsSL https://go.flinger.ai/api/v1/skills/install.sh | bash
```

This installs `flinger-app-plan` and `flinger-findable` into `~/.claude/skills`. For another tool, add `--for codex`, `cursor`, `gemini`, `copilot` or `windsurf` (`... | bash -s -- --for codex`); those install into `~/.agents/skills`. The script writes only to that folder and does not overwrite a skill folder it did not create.

### claude.ai / Claude Desktop

Download `zips/flinger-app-plan.zip` (and `zips/flinger-findable.zip` if you want it) and upload it in the Skills section of your settings.

### ChatGPT, Gemini, Grok and other chat apps

Download `zips/flinger-chat.zip`, attach it to a new chat and say: *Read START-HERE.md in the attached zip and follow it.* The zip tells the assistant what to check (files, code, internet), asks before installing anything, and says plainly when it could not put the app online.

If the app can run commands (Codex, Claude Code and similar), it asks for network access to Flinger when its sandbox blocks it.

### Cursor / Copilot / Codex / Gemini CLI / Windsurf

`rules/` holds `AGENTS.md` (Codex, Cursor, GitHub Copilot agent and many others) and `GEMINI.md` (Gemini CLI). Copy the one you need to the root of your project. `rules/README.txt` lists the other file locations (Cursor, VS Code / GitHub Copilot, Windsurf).

### Any other AI, or your own code

Use `llm/` (or `zips/flinger-llm.zip`): send `instructions.md` as the system prompt, pass `tools/openai.json` (or `tools/gemini.json`) as the tools, and run each tool call with `flinger_tools.py`. Your own API keys never go into Flinger.

Without tools, give your assistant the contents of `skills/flinger-app-plan/SKILL.md` and ask it to follow them.

## Updates

Copies installed with the curl command update themselves. Other installs (zips, the `llm/` pack, rules files) do not; download them again to get changes.

## Contributing

Issues are welcome. The contents of `skills/`, `chatgpt/`, `llm/`, `rules/` and `zips/` are generated from a private source, so pull requests to those folders can't be merged. See [CONTRIBUTING.md](CONTRIBUTING.md) and the [code of conduct](CODE_OF_CONDUCT.md).

## Safety

The skills only call go.flinger.ai. You can read every file in this repo. To report a security problem, see [SECURITY.md](SECURITY.md).

## Terms and privacy

Using Flinger is covered by the [Terms of service](https://flinger.ai/terms/) and the [Privacy policy](https://flinger.ai/policy/).

## Licence

MIT. See [LICENSE](LICENSE). The licence covers the files in this repo, not the Flinger service.
