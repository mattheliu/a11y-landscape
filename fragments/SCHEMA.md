# Fragment schema (one YAML file per agent)

> 这是 2026 年 12 月收集条目时各分片用的格式，留作记录。`data.yml` 现在的字段（`logo`、基石、缺口等）见 [CONTRIBUTING.md](../CONTRIBUTING.md)。<br>
> <span lang="en">This is the format the collection fragments used in December 2026, kept as a record. The fields `data.yml` uses now (`logo`, cornerstones, gaps and so on) are in [CONTRIBUTING.en.md](../CONTRIBUTING.en.md).</span>

Top level is a YAML list of categories. Use EXACTLY the category and subcategory names you were given.
Quote every string with double quotes. No logo field (added later).

```yaml
- name: "辅助技术软件 Assistive Software"
  subcategories:
    - name: "读屏 Screen Readers"
      items:
        - name: "NVDA"
          homepage_url: "https://www.nvaccess.org/"
          repo_url: "https://github.com/nvaccess/nvda"      # ONLY if a public source repo exists (GitHub preferred); omit otherwise
          project: "open-source"                            # ONLY if OSI-licensed source is public; use "archived" if discontinued/retired; omit for proprietary products, orgs, laws, standards
          description: "Windows 上免费开源的读屏软件，由非营利组织 NV Access 维护。/ Free, open-source screen reader for Windows, maintained by the non-profit NV Access."
          extra:
            specification: true                             # ONLY for standards/specs
            summary_tags: "视障, blind, Windows"            # comma-separated: disability types (视障 blind, 低视力 low vision, 听障 deaf/HoH, 肢体 mobility, 言语 speech, 认知 cognitive, 老年 aging, 通用 cross-disability) + platform/region keywords
            annotations:
              kind: "project"          # project | product | org | standard | law | dataset | event | fund | service | program
              region: "global"         # global | CN | US | EU | UK | JP | IN | KR | CA | AU | other ISO code
              status: "active"         # active | archived | ending | unknown
              source: "https://..."    # URL you used to verify the item exists / status (homepage itself is fine)
```

Rules
- Real entities only. Each must have an official homepage URL that you confirmed (WebFetch it, or it appears as the official site in search results). Never guess a URL. If unsure, drop the item.
- Discontinued items are welcome (they show the ecosystem's fragility): set project "archived", status "archived", and say when it ended in the description.
- No individual people as items, and do not name individual maintainers/founders in descriptions. Organizations, projects, products, standards, laws, datasets, events, funds only.
- Descriptions: bilingual, Chinese first then " / " then English, total under ~220 characters, factual and neutral (no marketing). For contested products (e.g., overlays) state the controversy neutrally with a source.
- Chinese entities: name as "中文名 English name" if an English name exists, else Chinese only.
- Aim for breadth: global coverage plus China (中国) coverage; open source and commercial; include the important incumbents and notable small projects.
- Cross-listing: if an item clearly belongs in another category too, add `second_path: ["Category name / Subcategory name"]` using names from the master taxonomy below — but list each item only once overall in your file.
