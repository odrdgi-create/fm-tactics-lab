# FM Tactics Lab

[English](README.md) | [Türkçe](README.tr.md)

A Claude **Skill** and a local **MCP server** for Football Manager 27 tactics. Give it a team theme (for example "underdog with fast wingers" or "dominant favorite") and a short squad profile, and it proposes tactic variations with formations, mentality, team instructions and roles, ranked with a reliability-adjusted view of community test results. It was built with the Turkish Süper Lig in mind, but nothing in it is limited to one league.

The goal is not to find "the best tactic". It is to give you a few well-reasoned candidates, tell you how much evidence stands behind each one, and give you a test plan so your own results can settle the question.

## What is in this repo

| Folder | What it is | Where it runs |
|---|---|---|
| `skill/fm-tactics-lab` | The Skill: FM27 mechanics notes, formation and role knowledge, team themes, evaluation method, output template | Claude.ai (upload as a skill) |
| `mcp/` | The MCP server (Python, FastMCP): collects community tactic metadata, scores it, generates variations, stores your own test log | Claude Desktop (runs on your computer) |
| `scripts/install_claude_config.py` | Registers the MCP server in Claude Desktop's config file | Your computer |

The two parts work together but are independent. The Skill alone gives you the method and template-based suggestions. Add the MCP server and the suggestions are weighed against community data and your own history.

## How it works

1. **Context.** You describe your team, theme and squad (orientation: midfield creativity, pressing capacity, wide quality, wing-back quality, centre-back pace, striker pair, each 1 to 5).
2. **Evidence.** The MCP server holds tactic metadata collected from public community pages. Raw win rates are misleading, so results are adjusted: small samples are pulled toward an average, results from older match-engine patches count for less, and results are compared against what a team of that strength is expected to achieve.
3. **Variations.** Nine formation templates (4-3-3, 4-2-3-1, 3-4-2-1, 3-4-3, 3-4-1-2, 4-4-2, 4-2-2-2, 4-2-4, 3-3-3-1) are ranked by theme fit (50%), squad fit (30%) and community evidence (20%, scaled down when confidence is low). Each comes with in-possession and out-of-possession shapes, instructions, roles, risks and Conservative / Base / Aggressive dials.
4. **Test and log.** You test one variable at a time over 30+ matches and record the result with `log_my_test`. Over time this becomes the most reliable data you have.

## Installation

### 1. The Skill (Claude.ai)

```bash
cd skill
zip -r fm-tactics-lab-skill.zip fm-tactics-lab
```

On Windows you can right-click the `fm-tactics-lab` folder and choose "Compress to ZIP file". The zip must contain the `fm-tactics-lab` folder itself, with `SKILL.md` inside it.

Then in Claude.ai open **Settings > Capabilities > Skills** and upload the zip. (Menu names can change between releases.)

### 2. The MCP server (Claude Desktop)

Requirements: Python 3.10 or newer and Claude Desktop.

**macOS / Linux**

```bash
git clone https://github.com/odrdgi-create/fm-tactics-lab.git
cd fm-tactics-lab/mcp
python3 -m venv .venv
.venv/bin/pip install -e .
cd ..
python3 scripts/install_claude_config.py
```

**Windows (PowerShell)**

```powershell
git clone https://github.com/odrdgi-create/fm-tactics-lab.git
cd fm-tactics-lab\mcp
python -m venv .venv
.venv\Scripts\pip install -e .
cd ..
python scripts\install_claude_config.py
```

The last command adds the server to `claude_desktop_config.json` (it keeps your other servers, makes a backup first, and refuses to touch a file that is not valid JSON). Use `--data-dir` to choose where the database is stored; the default is a `data` folder in the repo.

Then **fully quit** Claude Desktop (Cmd+Q on macOS, quit from the tray on Windows) and reopen it. The server shows up as `fm-tactics-lab`.

If you prefer to edit the config by hand, add this under `mcpServers` (adjust the paths):

```json
"fm-tactics-lab": {
  "command": "/path/to/fm-tactics-lab/mcp/.venv/bin/python",
  "args": ["-m", "fm_tactics_mcp.server"],
  "env": { "FM_TACTICS_HOME": "/path/to/fm-tactics-lab/data" }
}
```

On Windows use `...\\mcp\\.venv\\Scripts\\python.exe` and escape backslashes.

### 3. First run

Ask Claude:

> Sync the sources with dry_run first.

You should see a record count per source. Then run it again without dry run (for example `max_pages` 2) to store the data. After that:

> Trabzonspor, my wing-backs are weak but I have two good strikers. Suggest 4 tactic variations.

## MCP tools

| Tool | Purpose |
|---|---|
| `sync_sources` | Collects tactic metadata from four community sites (slow, honors robots.txt) |
| `ingest_tactic`, `import_csv` | Add records by hand or from CSV (also the fallback if a site changes) |
| `search_tactics` | Search by formation, club, league, minimum matches; ranked with reliability adjustment |
| `meta_snapshot` | Current meta by formation pair, attacking formation or family (back 3 / 4 / 5) |
| `compare_formations` | Compare two formations with their evidence level |
| `suggest_variations` | Theme + squad profile to ranked tactic variations |
| `log_my_test`, `my_results` | Your own test history |
| `add_patch` | Register a new match-engine patch; older data is down-weighted automatically |
| `list_themes` | Available themes and squad axes |

Themes: `dominant_favorite`, `strong_challenger`, `mid_table_balanced`, `underdog_counter`, `relegation_survival`.

## Keeping it current

Tactics meta depends on the match-engine patch. After a new patch: run `add_patch`, then `sync_sources` again. The Skill holds the slow-changing knowledge (mechanics, method); the MCP database holds the fast-changing part (what currently performs).

## Limitations, please read

- **Süper Lig evidence is thin.** Community data is mostly generic FM27 data. The Süper Lig layer is a bridge (club theme to team strength), and it is labeled as an assumption in the output. Your own logged tests are the real Süper Lig evidence.
- **Scoring constants are starting assumptions.** The expected points per game by club level (elite 2.30, upper 1.90, mid 1.50, lower 1.10) and the shrinkage strength are defaults. Tune them in `mcp/fm_tactics_mcp/scoring.py` as your data grows.
- **Some source data is self-reported.** For sortitoutsi, wins/draws/losses are reconstructed from win percentage and points per game, so they are approximate. theFMU results are user-reported. fmscout list pages carry no result statistics. ffscout entries are real-manager style tactics, not match tests.
- **Scrapers depend on page structure.** If a source returns 0 records, the site probably changed; the report says so, and `ingest_tactic` / `import_csv` still work.
- **Role and instruction names** come from community sources and may differ from in-game names. Verify them in the game.
- The club to theme mapping in `skill/fm-tactics-lab/references/superlig_themes.md` is a starting guess, not a statement about real squads.

## Responsible use of sources

The server reads only public list pages, waits between page requests, honors `robots.txt`, and stores metadata and links back to the original pages, never full tactic files or page content. Please keep it that way, and check each site's terms before changing this behavior. This repo contains no scraped data.

## Development

```bash
cd mcp
python3 -m venv .venv && .venv/bin/pip install -e . pytest
.venv/bin/python -m pytest tests
```

Contributions are welcome, especially parser fixes when a site changes, better baselines, and new theme templates.

## Disclaimer

This is an independent fan project. It is not affiliated with or endorsed by Sports Interactive, SEGA or Football Manager. Football Manager is a trademark of its respective owners.

## License

MIT. See [LICENSE](LICENSE).
