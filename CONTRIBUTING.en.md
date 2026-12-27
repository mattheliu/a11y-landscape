<a href="CONTRIBUTING.md" lang="zh-CN" hreflang="zh-CN">简体中文</a> | English

# Contributing

Thank you for helping. This landscape gets more complete and more correct through contributions, and the page itself has to work for everyone.

## Ways to help

- **Add or fix an entry**: choose the "Add an entry" or "Fix an entry" form on the [new issue page](https://github.com/mattheliu/a11y-landscape/issues/new/choose), or edit `data.yml` and open a pull request.
- **Report an accessibility problem on the page**: choose the "Accessibility problem on the page" form. No screenshot is needed; describe in words what you were doing, which assistive technology you use, and what went wrong.
- **Change the page or the scripts**: open a pull request and go through the "Changing the page" checks below.

You do not need to know GitHub well: every field in the forms explains what to write.

## Changing the data

The data is in `data.yml` (CC BY 4.0); edit only this file. The fragments in `fragments/` are a record of the first collection and are not kept in step with it. Add or edit entries under the right subcategory:

```yaml
- name: "NVDA"
  homepage_url: "https://www.nvaccess.org/"
  logo: "nvda.svg"                 # <slug>.svg; <slug> is also the icon file name, icons/<slug>.png
  repo_url: "https://github.com/nvaccess/nvda"   # only if the source is public
  project: "open-source"           # only for open source; "archived" if it has ended
  description: "Windows 上免费开源的读屏软件，由非营利组织 NV Access 维护。/ Free, open-source screen reader for Windows, maintained by the non-profit NV Access."
  extra:
    summary_tags: "视障, blind, Windows"
    annotations:
      kind: "project"              # project | product | org | standard | law | dataset | event | fund | service | program
      region: "global"             # global | CN | US | EU | UK | JP | ...
      status: "active"             # active | archived | ending | unknown
      source: "https://..."        # the link you used to verify it
      review_by: "2027-03-31"      # optional: when to check again, if the description mentions something that will date
```

How to write an entry:

- **Only real** organisations, projects, products, standards, laws, datasets, events and funding programmes **with an official homepage**. No individuals, and no individuals named in descriptions. Being listed is not an endorsement.
- **Names in both languages**: write Chinese organisations and products as "中文名 English name", using the English name they use themselves. If there is no official English name, add a plain descriptive English rendering, so English readers can read every tile. The Chinese page shows the name up to its last Chinese character and the English page the part after it, so the English name must be complete: a brand, model or standard number the Chinese name starts with (such as "GB/T 37668—2026" or "HarmonyOS") goes in the English name too. Japanese and Korean names work the same way ("original name English name"). An English product name followed by a Chinese gloss is shown in full on the Chinese page and without the gloss on the English page. `validate_data.py` warns about a name with no English, or an English name that leaves out the start of the Chinese one.
- **Descriptions: Chinese first, then ` / `, then English**, under about 220 characters in total, factual and neutral, with no marketing. For contested products (overlays, for example), state the controversy neutrally with a source.
- Discontinued entries are welcome (they show how fragile the ecosystem is): set both `project` and `status` to `archived`, and say in the description when it ended.
- If the description mentions something that has not happened yet ("due to become official in early 2027", "runs 22–24 Jan 2027"), add `review_by`: the day after it happens, when the description should be updated. A check every Monday lists the entries that are due; after updating the description, move the date on, or remove it once the wording no longer depends on a date.
- If an entry clearly belongs in another subcategory too, add `second_path: ["Category name / Subcategory name"]`.
- **`logo` is also the page address**: an entry's address on the page is `#e-<slug>` (for example `#e-nvda`), and shared links rely on it. Do not change the `logo` of an entry that is already live, even when renaming it; with `--against origin/main` the check script lists entries whose address changed or that were removed.
- **Cornerstones (optional)**: set `annotations.cornerstone` to one of these and the entry is drawn as a big tile. The list is chosen by hand, so say why in an issue first.
  - `law`: a standard or law that laws and procurement cite directly;
  - `platform`: an operating system's own accessibility API;
  - `at`: assistive technology built into a major OS, or among the most used in public surveys;
  - `tool`: a de facto standard tool for building, testing or publishing;
  - `org`: an international or national umbrella body, conference or key dataset;
  - `maker`: a widely recognised leader in its product segment;
  - `place`: the largest open accessibility map.
- **Standards and specifications** add `specification: true` under `extra`.
- **Gaps** go in the "缺口与空位 Gaps" category with `kind: "gap"` and `status: "open"`; `homepage_url` points to the strongest public evidence, and `second_path` is required: the subcategory the gap is drawn in. A gap cannot be a cornerstone.
- One homepage or repository per entry: two entries that share a repository show the same stars and last commit in their details. A module inside a big project (a browser's accessibility code, say) gets no `repo_url`, or it would show the whole project's stars; for its homepage, link a folder or document inside that repository, not the repository's front page.
- Icons (optional): `python3 -I scripts/fetch_icons.py <a separate download folder>` fetches an entry's own site icon or GitHub organisation avatar into `icons/`. Pages on shared domains, hosting platforms, personal GitHub accounts, government and intergovernmental bodies, laws, standards and gaps get no icon. Check the results by eye and record unsuitable ones in `icons/OVERRIDES.tsv` (`slug<TAB>skip<TAB>reason`, or `slug<TAB>icon URL<TAB>reason`). Icons belong to their owners and are not covered by CC BY 4.0.

## Changing the page

The page is generated by `scripts/make_atlas.py`; styles and behaviour are in `web/`. The target is WCAG 2.2 AA, and a change must not make it worse:

- **Both languages**: every piece of text a person can see or a screen reader can read needs Chinese and English, but the Chinese page carries only Chinese and the English page only English. In the template in `scripts/make_atlas.py` write `⟦中文‖English⟧`, and in code `bi(chinese, english)`; the build splits the one page into `site/index.html` and `site/en/index.html`. `bi()` cannot be nested: put each language's text together first and wrap it once at the end. Text in `web/atlas.js` uses `tr(chinese, english)`. Text that is not in the page's language (such as a Japanese name or the language switch link) gets its own `lang`.
- **Keyboard**: every control can be reached with <kbd>Tab</kbd> and used with <kbd>Enter</kbd> or <kbd>Space</kbd>; the focus outline is visible; focus order follows the visual order.
- **Names**: every button and link has a name that starts with its visible text (WCAG 2.5.3), and link text says where it goes.
- **Contrast**: at least 4.5:1 for text and 3:1 for graphics and control borders; never show a state with colour alone.
- **Zoom and reflow**: no sideways scrolling at 320px wide or at 400% browser zoom; controls at least 24×24px.
- **Motion**: respect `prefers-reduced-motion`.

If you can, go through the change with the keyboard, then listen to it with a screen reader (VoiceOver, NVDA or a phone screen reader), and say in the pull request what you tested and what you did not.

## Build and check

```sh
python3 -I scripts/validate_data.py # checks data.yml: required fields, values, both languages, dates, repeated links
python3 -I scripts/validate_data.py --against origin/main  # also lists entries whose page address changed or that were removed
./build.sh                          # builds site/
python3 -m http.server -d site 8000 # local preview
python3 -I scripts/review_due.py    # lists entries whose review_by date has come
python3 -I scripts/check_urls.py    # optional: check links
```

You need only Python 3 and Ruby; no npm. Every pull request runs `validate_data.py` (comparing page addresses with the branch it targets), a syntax check of the page script and `./build.sh` on GitHub Actions, and the pull request shows why if one fails. After a push to `main`, GitHub Actions republishes the page with the same `./build.sh`.

## Languages of the documents

`README.md` and `CONTRIBUTING.md` are in Chinese; `README.en.md` and `CONTRIBUTING.en.md` are in English. When you change one, please update the other. In `research/`, the research report and the cross-check record were written in Chinese; `research/en/` holds English translations. Where they differ, the Chinese original prevails.

## Pull requests

The pull request template has a short checklist: sources for data, both languages in descriptions, and the accessibility checks done for page changes. For data changes, give your sources; for page changes, say which browsers, screen widths and assistive technologies you checked.
