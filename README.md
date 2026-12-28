# Sequencer Encyclopedia

A searchable list of VCV Rack modules that generate a series of voltages, gates or triggers, whether or not they are tagged as sequencers.

**Open it here: https://cosinekitty.github.io/sequencer_encyclopedia/**

This is a trial with 100 modules, chosen by a mix of forum recommendations, quality and variety. The layout, categories and filters are still being worked out before the rest are added. It was requested in [this VCV Community thread](https://community.vcvrack.com/t/sequencers-an-ai-generated-list/26575), which is the best place for suggestions. For a mistake in an entry, you can also open an issue here.

The entries were compiled with AI help, mostly from each module's source code, and may contain mistakes. The NYSTHI entries rely on [gabe.roth's NYSTHI documentation](https://gabriel-roth.github.io/nysthi-docs). This is not an official VCV project.

## Files

- `data/modules.json`: the facts about each module. Edit this one.
- `template.html`: the page's layout and filters.
- `screenshots.py`: fetches any missing panel pictures from the VCV Library into `screenshots/`. Needs Pillow.
- `build.py`: checks the data, then writes `index.html` and `sequencers.csv`. Run it with `python3 build.py` after any change.

`inputs` and `outputs` in `modules.json` were mostly read by loading each plugin outside Rack. `width` is the panel width in HP, worked out from the pictures. In most fields, `null` means unknown or not applicable.

The popularity fields are an opinion, not a fact:

- `used_by` and `used_of`: how many of the sampled Patchstorage authors have the module in a patch, out of those who posted after it was released. The sample is 353 authors who posted since Rack 2 came out, mostly one patch each.
- `popularity`: 1 to 5, from that count, a little credit for downloads, and the plugin's VCV Library subscribers compared with plugins of a similar age. `popularity_score` is the finer number used for sorting.
- `popularity_basis`: `use` if a sampled patch has the module, `plugin` if none does (so the score mostly comes from its plugin), or `new` if fewer than 100 sampled authors posted after its release.

## License

[MIT](LICENSE). This doesn't cover the pictures in `screenshots/`: they come from the VCV Library, and the panel designs belong to their makers. The modules have their own licenses.
