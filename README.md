## Setup

- Install dependencies: `uv sync`
- Place exports:
  - ChatGPT: `data/chatgpt/conversations.json`
  - Claude: `data/claude/conversations.json`

## Usage

Run a monthly plot:

```bash
uv run llm-usage --granularity month --plot-path output.png
```
