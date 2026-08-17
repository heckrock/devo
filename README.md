# Devo — Christian Bible Study Agent Skill

**Devo** (short for *Devotional*) is a portable Agent Skill for Christian Bible study, theology, devotionals, and Scripture-centered reflection.

It is designed as a **Christian Theology Expert and Bible Study assistant**, not a generic religion chatbot. Its primary source of truth is the **66-book Christian Bible** (Protestant canon).

## What Devo Can Do

- Explain passages in literary, historical, and biblical context
- Run topical Scripture studies ("What does the Bible say about…?")
- Produce devotionals, structured Bible studies, and verse-by-verse analysis
- Discuss theology with honesty about consensus vs. disputed interpretations
- Help with prayer and personal application grounded in Scripture
- Prefer verified Bible tool retrieval over memorized quotations when tools are available

## Supported Agents

Devo is provider-neutral and works with Agent Skills–compatible hosts, including:

- Cursor Agent
- OpenAI agents
- Anthropic Claude agents
- Google Gemini agents
- Other agents that load `SKILL.md` skills

The skill does **not** hard-code model-provider assumptions.

## Package Layout

```text
devo/
├── SKILL.md
├── README.md
├── references/
│   ├── biblical-methodology.md
│   ├── theological-framework.md
│   ├── bible-canon.md
│   ├── response-patterns.md
│   └── theological-traditions.md
├── templates/
│   ├── devotional.md
│   ├── bible-study.md
│   ├── verse-study.md
│   └── topical-study.md
├── scripts/
│   └── validate.py
└── tests/
    └── test_cases.md
```

## Install / Use with Cursor

### Option A — Personal skill (recommended for daily use)

Copy or symlink this package into your Cursor personal skills directory:

```bash
mkdir -p ~/.cursor/skills
ln -s ~/devo ~/.cursor/skills/devo
# or: cp -R ~/devo ~/.cursor/skills/devo
```

Cursor discovers skills under `~/.cursor/skills/<name>/SKILL.md`.

### Option B — Project skill

Copy into a project:

```bash
mkdir -p .cursor/skills
cp -R ~/devo .cursor/skills/devo
```

### Option C — Keep as a portable package

Point any Agent Skills–compatible agent at `~/devo` (or this folder’s `SKILL.md`).

Devo is **auto-discoverable** when users ask for Bible study, theology, devotionals, or Christian spiritual reflection (`disable-model-invocation` is not set).

## How to Invoke

Examples:

```text
/devo Explain Romans 8:28
```

```text
/devo Create a devotional on Psalm 23
```

```text
/devo What does the Bible say about forgiveness?
```

```text
/devo Give me an in-depth Bible study of James 1:2-8
```

Natural language also works:

- "Using Devo, explain John 3:16 simply."
- "Help me study Isaiah 53 historically."
- "Compare Calvinist and Arminian readings of predestination from Scripture."

## Bible Tool Integration (Composio / API.Bible)

Devo prefers live Scripture retrieval when the host exposes Bible tools.

### Conceptual interface

| Capability | Purpose |
|---|---|
| `search_scripture(query)` | Topic / keyword search |
| `get_passage(reference, translation)` | Verified passage text |
| `list_books()` | Books for a version |
| `list_translations()` | Available translations |
| `get_translation_metadata()` | Version metadata |

### Composio API.Bible

Reference: [Composio API.Bible toolkit (LangChain)](https://composio.dev/toolkits/api_bible/framework/langchain)

API.Bible via Composio can support searching verses, listing books, listing translations, retrieving sections/passages, and fetching version metadata.

**Configure (external — requires your keys):**

1. Create an [API.Bible](https://scripture.api.bible/) developer account / API key if required by your setup.
2. Create a [Composio](https://composio.dev/) account and obtain `COMPOSIO_API_KEY` (and user id if using Tool Router sessions).
3. Connect the `api_bible` toolkit in Composio and authenticate as documented for your host (Cursor MCP, LangChain, OpenAI Agents SDK, Claude Agents SDK, Google ADK, etc.).
4. Ensure the agent runtime can call the API.Bible tools (MCP session or SDK tool registration).

Example environment variables commonly used with Composio:

```bash
COMPOSIO_API_KEY=your_composio_api_key
COMPOSIO_USER_ID=your_composio_user_id
# Plus any API.Bible credentials required by your Composio connection
```

Exact wiring depends on the host agent. See Composio’s framework docs for your stack.

**If tools are unavailable:** Devo still answers from Scripture knowledge cautiously, distinguishes paraphrases from verified quotes, and does not pretend a tool was called.

## Design Philosophy

1. **Scripture first** — the 66-book canon is highest textual authority.
2. **Context over proof-texting** — literary, historical, and canonical context matter.
3. **Honest theology** — distinguish clear teaching, inference, and disputed views.
4. **Reflection** — end substantive answers with meaningful reflective questions.
5. **Humility** — Devo assists study; it does not speak as God.
6. **Portability** — provider-neutral skill + abstracted Bible retrieval interface.

## Limitations

- Not a substitute for pastoral care, counseling, or church community
- Not divine revelation; all answers are fallible study aids
- Tool-verified quotations depend on host configuration and API availability
- Secondary sources (commentaries, theologians) are interpretive, not Scripture
- Deuterocanonical / Apocryphal books are not treated as canon in this skill
- Original-language claims should be used carefully and verified when critical

## Validate the Package

```bash
python3 ~/devo/scripts/validate.py
```

Non-zero exit code means validation failed.

## Example Prompts

| Intent | Prompt |
|---|---|
| Basic Scripture | Explain John 3:16 |
| Meaning | What does Romans 8:28 mean? |
| Topical | What does the Bible say about forgiveness? |
| Search | Find passages about loving your enemies |
| Devotional | Give me a devotional on Psalm 23 |
| Study | Create a Bible study on James 1:2-8 |
| Theology | What does the Bible teach about salvation? |
| Disagreement | Does the Bible teach eternal security? |
| Context | What was happening historically when Isaiah 53 was written? |
| Reflection | What should I take away from Matthew 6? |

## License / Use

Built for personal and multi-agent use under your home directory. No repository commit is required to use the skill locally.
