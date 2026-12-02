# Flinger for any AI model

Gemini, Grok, Mistral, Llama, DeepSeek, Qwen, GLM and anything else that can follow a system prompt.

- `instructions.md` — the system prompt (the skill, in one file).
- `knowledge/` — the guides it refers to. In a chat product, upload or paste them; through an API, send the ones named in
  the conversation as they are read (or put them all in the first message).
- `tools/openai.json` — tool definitions for any OpenAI-compatible API (DeepSeek, Qwen, GLM, Mistral, Grok, Llama hosts).
- `tools/gemini.json` — the same, as Gemini `functionDeclarations`.
- `flinger_tools.py` — `run(name, arguments)` turns a tool call into the HTTP call and returns the text to hand back.
  No dependencies. `FLINGER_API` overrides the address.

Where the product allows tools (an API, an agent builder, a coding agent), the model can check and put the app online
itself. In a chat product that cannot call tools, it plans and writes the app and the person flings the result at
https://go.flinger.ai (upload the folder or ZIP) — the instructions say which case it is in.

    from flinger_tools import run
    messages.append({"role": "tool", "tool_call_id": call.id, "content": run(call.function.name, json.loads(call.function.arguments))})
