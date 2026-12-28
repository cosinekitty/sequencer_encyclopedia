# Sequencer Encyclopedia

A searchable list of VCV Rack modules that generate a series of voltages, gates or triggers, whether or not they are tagged as sequencers.

**Open it here: https://cosinekitty.github.io/sequencer_encyclopedia/**

It covers modules in the VCV Library that run in Rack 2 and make their own series of voltages, gates or triggers. Left out are plain clocks, clock dividers, switches and quantizers, add-ons that only work with another module, and synth voices whose built-in sequencer has no output for other modules. It was requested in [this VCV Community thread](https://community.vcvrack.com/t/sequencers-an-ai-generated-list/26575), which is the best place for suggestions. For a mistake in an entry, you can also open an issue here.

The entries were compiled with AI help, mostly from each module's source code, and may contain mistakes. When the code isn't public, the facts come from the manual, the VCV Library and the panel. The NYSTHI entries rely on [gabe.roth's NYSTHI documentation](https://gabriel-roth.github.io/nysthi-docs). This is not an official VCV project.

## Files

- `data/modules.json`: the facts about each module. Edit this one.
- `template.html`: the page's layout and filters.
- `screenshots.py`: fetches any missing panel pictures from the VCV Library into `screenshots/`. Needs Pillow.
- `build.py`: checks the data, then writes `index.html` and `sequencers.csv`. Run it with `python3 build.py` after any change.

`inputs` and `outputs` in `modules.json` come from the modules' own names for their jacks; `null` means they weren't read. `width` is the panel width in HP, worked out from the pictures. In most fields, `null` means unknown or not applicable. `incomplete` names lists that may lack something, and `steps_unknown` marks a missing step count, as opposed to a module without fixed steps.

The popularity fields are an opinion, not a fact:

- `used_by` and `used_of`: how many of the sampled Patchstorage authors have the module in a patch, out of those who posted after it was released. The sample is 353 authors who posted since Rack 2 came out, mostly one patch each.
- `popularity`: 1 to 5, from that count, a little credit for downloads, and the plugin's VCV Library subscribers compared with plugins of a similar age. `popularity_score` is the finer number used for sorting.
- `popularity_basis`: `use` if a sampled patch has the module, `plugin` if none does (so the score mostly comes from its plugin), `none` if none does and the plugin is paid (the Library shows no subscriber numbers for those, so they are treated as average), or `new` if fewer than 100 sampled authors posted after its release.

## License

[MIT](LICENSE). This doesn't cover the pictures in `screenshots/`: they come from the VCV Library, and the panel designs belong to their makers. The modules have their own licenses.
