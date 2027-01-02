---
name: update-sequencer-encyclopedia
description: Bring the Sequencer Encyclopedia website in step with the VCV Library, by adding new sequencer modules and rechecking entries whose plugin was updated. Use when asked to update, refresh or sync the encyclopedia, to see what changed in the VCV Library, to decide about modules waiting for a decision, or to set up, check, change or stop the daily update.
---

# Update the Sequencer Encyclopedia

`scripts/update.py` does everything except the judgement: it compares the VCV Library with the site, downloads the exact source code the Library was built from, fills in usage, panel widths and the Library's dates, fetches pictures, checks the format, and publishes. You read the modules.

It works in its own copy of the repository, in `~/.cache/sequencer_encyclopedia/update/site`. Never edit the user's working folder for an update.

It needs git, Python 3.10 or later, Pillow, and permission to push to the repository. The daily update also needs the `claude` command.

## Updating

Run each command as `python3 <this skill's folder>/scripts/update.py <command>`.

1. `prepare`. If it says NOTHING TO DO, tell the user and stop. It can take several minutes when the Library has changed.
2. For each folder listed after READ, read its `rules.md` and follow it: write `results.json`.
3. Do the "Second check" in `rules.md` as a separate pass once everything is written. Open the sources again instead of relying on memory.
4. `verify`, and correct what it reports until nothing is left.
5. `apply`. Plugins with unfinished results are left for the next update.
6. If the user asked to see the changes first, show them with `git -C ~/.cache/sequencer_encyclopedia/update/site diff --stat` and a short description of each new or changed entry, and wait. Otherwise run `publish`. It refuses unusually large updates; show those to the user before using `--large`.

Then tell the user which modules were added or changed, and anything listed as ASK, LATER or no longer in the Library. Entries are never removed automatically: the user decides.

`prepare --ask` also brings back modules that are waiting for a decision. Put the user's decision in `results.json`.

## Daily update

- `schedule 05:30` runs the update every day at that time, or at the next login if the computer was off. `schedule off` stops it. Only do this when the user asks.
- The scheduled run is `daily`. If the Library hasn't changed, it only publishes the new scan time, without starting Claude. Otherwise it starts two separate Claude sessions for each folder, one to read and one to check. They can only read and write files in that folder, with no commands and no web access, because the source code comes from strangers.
- `daily --no-publish` does the same but stops before the commit.
- `status` shows each of the last 14 days: whether the update ran, what it added, changed or left out and why, problems, days it didn't run, and the next run. `status 60` goes back further. Use it when the user asks how the daily update is doing. The history is in `~/.local/state/sequencer_encyclopedia/history.jsonl`.
- When something changed, went wrong or needs a decision, a desktop notification appears.
- For a problem, look at `journalctl --user -u sequencer-encyclopedia` and at Claude's own words in `~/.cache/sequencer_encyclopedia/update/claude.log`. The log covers only the last run that read something.

## The data

- `data/modules.json` follows `data/modules.schema.json`, and other people's programs rely on it. Within version 2, never remove, rename or change the meaning of a field. `data.html` states the promise. After changing it by hand, set `changed_at` to the current UTC time. Leave `scanned_at` alone: it is when the Library was last read with every plugin handled.
- `data/reviewed.json` in this folder lists every module already looked at, so only new ones are read. `ask` lists those waiting for the user's decision.
- `data/usage-model.json` holds the fixed numbers behind the usage score. The method is explained in `about.html`.
- The script sets `paid` and `open_source` for each plugin. `paid` comes from the Library’s Premium list and is checked on every run, even when the Library’s own data hasn’t changed. `open_source` needs an open source license and source code that can be reached.
- The script also finds each open source plugin’s license when it fetches the source (`find_license`), and links to the license file at the commit it read. If that file and `plugin.json` disagree, the file counts and `license_note` says so.
- Some plugins keep their real module code in other repositories, included as git submodules. The updater fetches those too, at the commits the plugin uses, notices changes in them, and stores the files read there as `submodule_files`. Submodules inside submodules are not fetched.
- Rules for reading modules: [references/rules.md](references/rules.md).
