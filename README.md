# Sequencer Encyclopedia

A searchable list of VCV Rack modules that generate a series of voltages, gates or triggers, whether or not they are tagged as sequencers.

**Open it here: https://cosinekitty.github.io/sequencer_encyclopedia/**

This is an early prototype with 25 modules. The layout, categories and filters are still being worked out before the rest are added. It was requested in [this VCV Community thread](https://community.vcvrack.com/t/sequencers-an-ai-generated-list/26575), which is the best place for suggestions. For a mistake in an entry, you can also open an issue here.

The entries were compiled with AI help, mostly from each module's source code, and may contain mistakes. The NYSTHI entries rely on [gabe.roth's NYSTHI documentation](https://gabriel-roth.github.io/nysthi-docs). This is not an official VCV project.

## Files

- `data/modules.json`: the facts about each module. Edit this one.
- `template.html`: the page's layout and filters.
- `build.py`: checks the data, then writes `index.html` and `sequencers.csv`. Run it with `python3 build.py` after any change.
