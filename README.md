# Discord Activities & Tutorials Guide Agent

Image Processing, 12th Lab Quiz. A LangGraph agent that helps developers build **Discord Activities** and follow the official **developer tutorials**, using RAG over the [Discord API Docs](https://github.com/discord/discord-api-docs).

| Tool | What it does |
|---|---|
| `search_discord_docs(query)` | RAG over `developers/activities/**/*.mdx` (14 files) and `developers/tutorials/*.mdx` (4 files) |
| `get_time(timezone)` | The current date and time in an IANA timezone |

**Stack:** LangGraph · Ollama (`qwen3:14b` chat model, `nomic-embed-text` embeddings) · Chroma (cosine) · Google Colab (T4 GPU)

**Bonuses:** all three are done: CLIP image embeddings in the vector DB, a running FastAPI chat app, and a live Discord status tool (see [Bonus](#bonus)).

## How to run

Open `Agent_12th_quiz.ipynb` in Google Colab, choose `Runtime → Change runtime type → T4 GPU`, then `Runtime → Run all`. The notebook installs Ollama, pulls the models, clones the docs repo, builds the vector DB, runs the agent, and saves the output files. In Colab they are saved next to the notebook; in this repo they are in `figures/` and `traces/`.

---

## 1. Chunking method

**Heading-based (structure-aware) chunking with a size cap.**

1. Each page is split at its `##` and `###` headings, but only at headings **outside** code blocks. One chunk is one docs section, and each section of these docs answers one question (for example "URL Mapping" or "Configure your app").
2. Sections longer than **2500 characters** (about 625 tokens) are split at paragraph boundaries. A code block is never cut in half. A first version used 1500, which split the Linked Roles "Configure your app" section in two: the variable names and the `.env` code block were in different chunks, so the agent retrieved one without the other and made up the rest. With 2500, sections like that stay whole.
3. Pieces shorter than **250 characters** are merged into the previous chunk of the same section.
4. Every chunk starts with a header, `Document: <page title>` and `Section: <## heading> > <### heading>`, so it still makes sense on its own.

**Why:** fixed-size chunks cut through sections and code blocks, mix two topics in one vector, and need overlap to repair that. These docs already have a clean heading structure, so the chunks follow it. Result: **18 files, 184 chunks**, median about 760 characters, longest about 2600 characters.

Each chunk's metadata holds `source` (file path), `url` (the docs page, used for citations), `title`, `section` and `images`.

## 2. Chunk cleaning

| What | What we do | Why |
|---|---|---|
| YAML frontmatter (`---  title: ... ---`) | Removed. `title` is kept as metadata and in the chunk header | The title is useful context, but the YAML syntax is not |
| JSX `import` lines for snippets and icons | Removed | Code for the website, with no information in it |
| Mintlify components (`<Card>`, `<CardGroup>`, `<Info>`, `<Warning>`, `<Accordion>`, `<Step>`...) | Tags removed, **inner text kept**. A `title="..."` attribute becomes a bold line | The text in a callout or card is content, but the tag is not |
| HTML tags, JSX and HTML comments | Removed | Layout only |
| Relative link URLs (`[text](/developers/...)`) | Only the link text is kept | URL paths add noise to the embeddings. The chunk's own URL is in its metadata |
| Images (`![alt](/images/...)`) | Become `[Image: alt]`, and the path goes into metadata | The alt text says what the screenshot shows |
| Horizontal rules, extra blank lines, indentation | Removed or collapsed | Whitespace only |
| **Code blocks and inline code** | **Never changed** | Code is often the answer (`.env` files, SDK calls), and code contains `import` lines and `<your token>` placeholders that a simple cleaner would delete |

**Why clean at all:** the embedding model should only see text that carries meaning. Markup uses up tokens, and it makes unrelated chunks look alike (for example, every chunk with a `<Card href=...>` shares those tokens), which makes retrieval worse. The cleaner splits out code first, cleans only the prose around it, and then puts the code back unchanged. A check in the notebook confirms that no tags, `import` lines or relative links are left.

## 3. Embedding model

**`nomic-embed-text` v1.5**, run through Ollama:
- It runs locally on the Colab GPU, so it's free, needs no API key, and the documents stay private.
- It produces 768-dimensional vectors and has an 8192-token context window, so no chunk gets cut off.
- It does well on retrieval benchmarks for its size and was trained on code and technical text.
- It uses its **task prefixes**: `search_document: ` for chunks and `search_query: ` for questions, which is how the model was trained.

## 4. Vector DB and distance metric

**Chroma**, with **cosine distance** (`collection_metadata={"hnsw:space": "cosine"}`).
- Chroma gives us an HNSW index for approximate nearest-neighbour search, keeps metadata next to each vector, and can persist to disk.
- Chroma's default metric is squared L2. Cosine is used here because it is the metric the embedding model was trained with, and only the direction of a vector (its meaning) matters, not its length.
- Chroma returns a **distance** of `1 - cosine similarity`, so lower means closer. The notebook checks this against a cosine computed by hand.

## 5. Sample questions and retrieved context

Top 5 chunks (k = 5) for each sample question. The full chunk text is in [`traces/retrieval_results.md`](traces/retrieval_results.md).

Cosine distance: lower is closer. Each question is sent to the vector DB exactly as asked, with no agent.

| Needs | Question | Retrieved sections (distance) |
|---|---|---|
| Docs only | My embedded web app inside Discord gets blocked by the browser's Content Security Policy whenever it tries to fetch data from my external backend API. Why is this happening and how do I fix it? | 1. `building-an-activity` › Calling external resources from your activity (0.204)<br>2. `user-actions` › Open External Link (0.226)<br>3. `networking` › **Using External Resources** (0.231)<br>4. `how-activities-work` › Overview (0.246)<br>5. `building-an-activity` › Calling your backend server from your client (0.246) |
| Docs only | What is the Gateway Close Event code for Invalid Shard, and can you reconnect? | 1. `multiplayer-experience` › Validating Proxy Request Headers (0.350)<br>2. `networking` › Security Considerations (0.363)<br>3. `hosting-on-cloudflare-workers` › Code deep dive (0.363)<br>4. `multiplayer-experience` › Preventing unwanted activity sessions (0.371)<br>5. `hosting-on-cloudflare-workers` › Features and technologies used (0.371)<br>*None of these is relevant: the answer isn't in these docs.* |
| Time only | What's today's date? | 1. `developing-a-user-installable-app` › Next Steps (0.419)<br>2. `development-guides` › Layout (0.419)<br>3. `mobile` › Supported Platforms (0.422)<br>4. `using-community-invites` › Resources (0.423)<br>5. `using-community-invites` › Understanding Community Invites Features (0.430)<br>*Irrelevant: this question needs no docs.* |
| Both tools | Turn 1: What are Linked Roles in Discord? | 1. `configuring-app-metadata-for-linked-roles` › **Overview** (0.129)<br>2. `…linked-roles` › Trying it out › Acquiring the role (0.236)<br>3. `…linked-roles` › Trying it out (0.243)<br>4. `…linked-roles` › Trying it out › Creating the linked role (0.249)<br>5. `using-community-invites` › Role Assignment (0.255) |
| Both tools | Turn 2: Give me the .env variables needed for that tutorial, with a comment header containing today's date. | 1. `developing-a-user-installable-app` › Next Steps (0.300)<br>2. `overview` › Sample Projects (0.310)<br>3. `developing-a-user-installable-app` › Step 0: Project Setup (0.311)<br>4. `using-community-invites` › Resources (0.314)<br>5. `development-guides` › User Actions (0.315)<br>*Poor: the question doesn't say which tutorial. The agent fixes this by rewriting the query (see 7).* |
| No tool | Hi, what can you help me with? | 1. `developing-a-user-installable-app` › Next Steps (0.329)<br>2. `…linked-roles` › Tips & Tricks (0.341)<br>3. `using-community-invites` › Resources (0.360)<br>4. `mobile` › Supported Platforms (0.366)<br>5. `development-guides` › Overview (0.369)<br>*Irrelevant: this question needs no docs.* |

Relevant matches score about 0.13–0.25. Unrelated questions only reach about 0.30–0.43.

**Observations**
- Plain retrieval always returns *something*, even for "What's today's date?". This is why retrieval is a **tool** the agent can choose to use or skip.
- Turn 2 ("that tutorial") retrieves poorly on its own. The agent knows the context from turn 1 and rewrites it into a specific query (see the traces).
- Invalid Shard is a Gateway topic (`developers/topics/`), which is **not** in the Activities guides or Tutorials. No chunk contains the answer, so the correct behaviour is for the agent to say it isn't covered.

## 6. The agent

A ReAct agent built with LangGraph:
- **`agent` node:** `qwen3:14b` with both tools bound, plus a system prompt. The prompt tells it to always search before answering a Discord question, even when it thinks it knows, and to answer only from the search results. It must copy code and `.env` files exactly, cite only URLs from the results, never guess the date, and say when something isn't covered. A first, softer prompt let the model skip the search for "What are Linked Roles?" and invent a proxy URL for the CSP question.
- **Guard against answering from memory:** even with the strict prompt, `qwen3:14b` still answered "What are Linked Roles?" from memory, citing a URL no search had returned. So the `agent` node also checks each reply. If the reply looks like a documentation answer (it contains `Sources:` or a `discord.com/developers` link) but `search_discord_docs` didn't run in this turn, the node shows the model its answer with a reminder and asks again, and the model then searches. Greetings and date answers cite no sources, so they pass through. There is at most one retry. The check is inside the `agent` node, so the graph picture doesn't change. When it fires, the trace shows `[guard]`.
- **`tools` node:** `ToolNode(handle_tool_errors=True)` runs the tool calls.
- **`tools_condition`:** goes to `tools` when the model makes tool calls, otherwise to `END`. The edge `tools → agent` is the loop.
- **`InMemorySaver` checkpointer:** keeps short-term memory per `thread_id`, so turn 2 knows what "that tutorial" means.

![Agent graph](figures/agent_graph.png)

## 7. Agent traces

The full traces, with every tool result, are in [`traces/agent_traces.md`](traces/agent_traces.md).

All 6 turns called the expected tools.

| Needs | Question | Tools called (arguments) | Final answer (short) |
|---|---|---|---|
| Docs only | My embedded web app gets blocked by the browser's CSP when it fetches from my backend API. Why, and how do I fix it? | `search_discord_docs({"query": "Content Security Policy browser blocking external API requests embedded web app Discord"})` | Activities are sandboxed behind the Discord proxy, so unmapped external requests are blocked. The fix is URL mappings, using the SDK's `patchUrlMappings` (the docs' code example). Cites `building-an-activity` and `networking`. |
| Docs only | What is the Gateway Close Event code for Invalid Shard, and can you reconnect? | `search_discord_docs({"query": "Gateway Close Event code for Invalid Shard"})` | Says this is not covered by the Activities guides and tutorials it can search. Correct, because the Gateway docs are outside the quiz's document scope, and it does not guess. |
| Time only | What's today's date? | `get_time({"timezone": "UTC"})` | "Today's date is Thursday, 10 December 2026." |
| Both tools | Turn 1: What are Linked Roles in Discord? | `search_discord_docs({"query": "linked roles tutorial"})` | Roles that require users to connect third-party services and meet criteria. Apps define role connection metadata and need an OAuth2 flow with the `role_connections.write` scope. Cites the Linked Roles tutorial. The guard fired here: the model first answered from memory and was made to search (the `[guard]` line in the notebook output). |
| Both tools | Turn 2: Give me the .env variables needed for that tutorial, with a comment header containing today's date. | `get_time({"timezone": "UTC"})`<br>`search_discord_docs({"query": "linked roles tutorial .env variables"})` | The tutorial's `.env` copied exactly (`DISCORD_CLIENT_ID`, `DISCORD_CLIENT_SECRET`, `DISCORD_TOKEN`, `DISCORD_REDIRECT_URI`, `COOKIE_SECRET`) under a `# 10 December 2026` header. It resolved "that tutorial" from turn 1 by itself. |
| No tool | Hi, what can you help me with? | none | Lists what it covers: Activities, the Embedded App SDK, URL mappings, CSP, local development, multiplayer, mobile, and the tutorials (linked roles, user-installable apps, Cloudflare Workers, community invites). |

## Bonus

### Bonus 1: Multimodal embeddings (CLIP)

Notebook section 12. Results are in [`traces/image_search_results.md`](traces/image_search_results.md).

- **Model:** `clip-ViT-B-32` through `sentence-transformers`. CLIP puts images and the texts that describe them in one 512-dimensional space, so a text question can find a picture.
- **Images:** all 45 images referenced by the Activities and Tutorials `.mdx` files (`![alt](/images/...)` and `<img src="/images/...">`, outside code blocks): 37 PNG, 3 WebP, 2 GIF, 1 JPG and 2 SVG. SVGs are converted to PNG with `cairosvg`, and transparent images get a white background.
- **Vector DB:** the same Chroma database as the text chunks, in a second collection `discord_images` with cosine distance. One collection holds vectors of one size, and CLIP (512) differs from nomic (768). The notebook checks Chroma's distance against `1 - cosine` computed by hand (0.2617 for both).
- **Image and caption:** docs screenshots are mostly small UI text, which CLIP reads poorly. So each stored vector is the normalized average of the image vector and the CLIP text vector of its caption (alt text, section and page title).
- **Tool:** `search_discord_images(query)` returns the matching images' URLs with the page and section they come from. For example, "URL Mappings settings in the Developer Portal" returns the URL Mapping images from the Local Development guide.

### Bonus 2: A running application (FastAPI)

Notebook section 13. A FastAPI app that runs inside the Colab session and serves the agent:
- `GET /` serves a chat page that shows each answer and displays images from bonus 1.
- `POST /chat` takes `{"message", "thread_id"}` and returns the answer, the tool calls with their arguments, and the `thread_id`, so the conversation can continue.
- `GET /health` lists the model and tools being served.

The notebook starts it with `uvicorn` in a background thread, tests it over HTTP (`HTTP 200`, with the tool calls and answer), and opens it through Colab's port proxy. The app only runs while the Colab session is running.

![The chat app](figures/Agent_App.png)

### Bonus 3: A live public API tool

Notebook section 14. `get_discord_status()` calls Discord's public status API (`https://discordstatus.com/api/v2/summary.json`). It returns the overall status, any component that isn't operational, and open incidents, live, with no API key. This lets the agent answer "Is Discord down right now?", which no document can.

**The full agent:** a separate agent with all four tools (`search_discord_docs`, `get_time`, `get_discord_status` and `search_discord_images`). It's separate so deliverables 1 to 7 use exactly the two required tools, and the FastAPI app switches to it. Its traces are in [`traces/bonus_traces.md`](traces/bonus_traces.md):

| Question | Tools called | Answer (short) |
|---|---|---|
| Is Discord having any outages right now? | `get_discord_status({})` | All systems operational, no incidents. Cites discordstatus.com |
| Show me a screenshot of where to set up URL Mappings in the Developer Portal. | `search_discord_images(...)`<br>`search_discord_docs(...)` | The steps (Activities → URL Mappings, prefix and target) with a URL Mapping image from the docs |
| Is the Discord API working right now, and which OAuth2 scopes does the first Activity tutorial use? | `get_discord_status(...)`<br>`search_discord_docs(...)` | Operational, and the scopes are `identify`, `guilds` and `applications.commands` |

![Full agent graph](figures/agent_bonus.png)
