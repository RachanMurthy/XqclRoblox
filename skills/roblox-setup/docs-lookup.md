# Looking things up in the official Roblox docs

Your training data about Roblox is probably out of date: APIs get renamed, deprecated and added
every few weeks. Before you use a class, method, property, event or service you have not already
used in this project, look it up. Never guess a docs URL; start from the index or the search.

Addresses seen Dec 2026; if one stops working, start again from `llms.txt`.

## The lookup order

1. **Agent index:** `https://create.roblox.com/docs/llms.txt`. Built for code agents; lists the
   sections and where to find things.
2. **Search:** `https://create.roblox.com/docs/api/search?q=<your question>` (for example
   `?q=raycast params exclude`).
3. **Class page as Markdown:** add `.md` to any docs URL. For engine classes:
   `https://create.roblox.com/docs/reference/engine/classes/<ClassName>.md`
   (for example `.../classes/Workspace.md`). Read the member you need, including whether it is
   marked deprecated, which side it runs on, and whether it yields.
4. **Deprecated list:** `https://create.roblox.com/docs/reference/engine/deprecated.md`. Check it
   whenever you are about to use an API you learned long ago.
5. **Best practices file:** `https://create.roblox.com/docs/best-practices.json` (updated
   2026-12-03). Read the entry for a feature area (data, text, input, UI) before writing feature
   code there. Each entry says what it replaces and gives guidance. Examples seen Dec 2026:
   filter text on the server; rate-limit on the server; do not use `SetNetworkOwner` as
   anti-cheat; `ContextActionService` is being replaced by Input Contexts and Input Actions;
   `UserInputService.PreferredInput` instead of `TouchEnabled`; hover tweens become
   `SetPropertyTransitions`. Re-read the file rather than trusting this list.

## Engine API versus Open Cloud

These are two separate systems. Code inside the game uses the **Engine API**
(`https://create.roblox.com/docs/reference/engine/llms.txt`). Web requests from outside the game
(publishing, headless tests) use **Open Cloud** (`https://create.roblox.com/docs/cloud/llms.txt`).
Never mix their names.

## When you have no web access

The Studio MCP has an `http_get` tool that fetches allowed Roblox docs URLs, and a `skill` tool
that serves Studio's built-in skills. Use them when your own web tools are not available.

## Useful pages by topic

- Studio MCP: `https://create.roblox.com/docs/studio/mcp.md`
- Coding with an AI harness: `https://create.roblox.com/docs/ai/coding-harness.md`
- Rojo in Roblox's docs: `https://create.roblox.com/docs/projects/rojo`
- Script Sync: `https://create.roblox.com/docs/scripting/sync.md`
- Luau language: `https://create.roblox.com/docs/en-us/luau.md` and `https://luau.org/syntax`
- Remote events: `https://create.roblox.com/docs/scripting/events/remote`
- Security tactics: `https://create.roblox.com/docs/scripting/security/security-tactics`
- Data store limits: `https://create.roblox.com/docs/cloud-services/data-stores/error-codes-and-limits`
- Developer products: `https://create.roblox.com/docs/production/monetization/developer-products`
- Performance: `https://create.roblox.com/docs/performance-optimization/improve` and
  `https://create.roblox.com/docs/performance-optimization/identify`
- Streaming: `https://create.roblox.com/docs/workspace/streaming`

## Rules that follow from this

- If the type checker says a member is unknown, assume you invented or misremembered it until the
  docs prove otherwise.
- Names that are commonly made up and do not exist: `game:GetService("DataStore")` (it is
  `DataStoreService`), `Player:SaveData`, `workspace:FindPartOnRayAsync`, `task.sleep`,
  `RemoteEvent:InvokeServer` (only `RemoteFunction` has `InvokeServer`).
- When the docs and this kit disagree, the docs win; write a one-line lesson in
  `docs/notes/lessons.md` so the kit can be corrected.
