# Sequencer Encyclopedia

A searchable list of VCV Rack modules that generate a series of voltages, gates or triggers, whether or not they are tagged as sequencers.

**Open it here: https://cosinekitty.github.io/sequencer_encyclopedia/**

It covers modules in the VCV Library that run in Rack 2 and make their own series of voltages, gates or triggers. Left out are plain clocks, clock dividers, switches and quantizers, add-ons that only work with another module, and synth voices whose built-in sequencer has no output for other modules. It was requested in [this VCV Community thread](https://community.vcvrack.com/t/sequencers-an-ai-generated-list/26575), which is the best place for suggestions. For a mistake in an entry, you can also open an issue here.

The entries were compiled with AI help, mostly from each module's source code, and may contain mistakes. When the code isn't public, the facts come from the manual, the VCV Library and the panel. The NYSTHI entries rely on [Gabriel Roth's NYSTHI documentation](https://gabriel-roth.github.io/nysthi-docs). This is not an official VCV project.

## Files

- `data/modules.json`: the facts about each module. Edit this one.
- `data/modules.schema.json`: the exact format of `modules.json`, as a JSON Schema. The format is stable, so other programs can rely on it.
- `data.html`: explains every field in `modules.json`, for people who use the data. `build.py` checks that none is missing.
- `template.html`: the page's layout and filters.
- `about.html`: where the facts come from, which modules are included, how usage is estimated, and credits.
- `screenshots.py`: fetches any missing panel pictures from the VCV Library into `screenshots/`. Needs Pillow.
- `build.py`: checks the data, then writes `index.html` and `sequencers.csv`. Run it with `python3 build.py` after any change.
- `skills/update-sequencer-encyclopedia`: a Claude Code skill that updates the encyclopedia when the VCV Library changes.

What each field means, including `null` and the usage fields, is explained on [the data page](https://cosinekitty.github.io/sequencer_encyclopedia/data.html).

## License

[MIT](LICENSE). This doesn't cover the pictures in `screenshots/`: they come from the VCV Library, and the panel designs belong to their makers. The modules have their own licenses. The title font in `fonts/` is under the [SIL Open Font License](fonts/OFL.txt).
