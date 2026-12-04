# Watson Family Tree: project brief

## What this project is

A genealogy research and publishing project for **Matt Watson** (Matthew Allen Watson, born 2002, Orlando, FL). It has three goals:

1. **Keep one trustworthy dataset** of Matt's ancestors, with a confidence status and sources for every fact.
2. **Keep extending and verifying the tree**, especially the open branches listed below.
3. **Publish it**: an interactive pedigree page (`site/index.html`), plus a GEDCOM export Matt can bring into his Ancestry.com tree.

The project started in a claude.ai chat on 2026-12-02, which used Matt's Ancestry app screenshots, public web records and his mother's handwritten family record book. All of that context is in this folder.

## Folder layout

```
CLAUDE.md                  this brief
data/ancestors.json        direct ancestors (94 people), Ahnentafel-numbered: the dataset
data/relatives.json        aunts, uncles, cousins and siblings from the record book (inlined into the page)
data/dna.json              Matt's DNA ethnicity results (16 regions, from his screenshot of 2026-12-03)
data/origins.json          educated-guess origin per edge ancestor (NOT DNA, NOT proven), with the basis for each
site/assets/origins-map.json  pre-projected map paths for the Origins section (made by scripts/gen_origins_map.mjs)
docs/research-notes.md     detailed findings, sources, conflicts and the research log. Read this first.
site/template.html         page source: design, styles and chart code (edit this, not index.html)
site/index.html            generated page: template + inlined dataset (self-contained HTML)
scripts/build_site.py      rebuilds site/index.html from the dataset (--check verifies it's current)
sources/record-book/       13 photos of Nancy N. Watson's "Our Family Tree" book (begun June 11, 2000)
sources/ancestry-screenshots/  5 screenshots of Matt's Ancestry app tree (the state before this research)
```

The page is also published as a Claude artifact: https://claude.ai/artifact/VKjghxaa6qeKtNCUaEGsSF

## Key people and sources

- **Nancy Ann (Noyes) Watson**, Matt's mother, compiled the record book. It's the main source for the maternal side and goes back to Julia Ann Tarleton (born 1797, Baltimore). It's strongest for people Nancy knew. Older dates are family tradition, so treat them as good leads.
- **Matt's Ancestry.com tree** is the working tree he maintains. It has gaps and a few errors (see "Conflicts" in `docs/research-notes.md`).
- **Ancestry public index pages** (`ancestry.com/genealogy/records/...`) are built from member trees. They're leads, not proof.
- **Find a Grave and BillionGraves** are good for dates and burials. Their family links are user-contributed.

## Data model (`data/ancestors.json`)

- `ahnentafel`: 1 = Matthew; the father of n is 2n and the mother is 2n+1. `generation` 0 = Matthew.
- `status` is one of:
  - `book_and_records_agree`: highest confidence so far
  - `mom_record_book`: from Nancy's book only
  - `ancestry_or_public_records_only`
  - `unconfirmed_lead`: plausible, not proven. Never show it as fact.
- `needs_check: true` means the sources disagree. See the conflict table in `docs/research-notes.md`.
- Structured fields (schema version 2; see `conventions` in the file):
  - `name`: `full` (display), `given`, `middle`, `surname` (birth surname), plus `nickname`, `married_surname`, `prefix`, `suffix`, `given_alternatives`, `also_recorded_as[]` and `note` where they apply.
  - `birth`, `death`, `burial` and `marriages[]` are events with `date` (partial ISO: `YYYY`, `YYYY-MM` or `YYYY-MM-DD`), `qualifier` (`about`, `estimated`, `uncertain`), `date_text` for dates that can't be written as ISO, `place`, `note` and `sources` (ids). A marriage also has `spouse_ahnentafel`.
  - When sources disagree, the event keeps one version and lists the others in `alternatives[]`, each with its own sources. Neither is picked as correct.
  - `sources[]` holds citations (`source` id, `citation`, and `page`, `url` or `image` where known). Ids refer to the top-level `source_catalog`.
  - Leads stay leads: Henry D Clayton's best public match is under `candidate_match`, and the unnamed son of the General lists `candidates`. Neither is copied into birth or death.
  - `display.summary` and `display.facts` are the card subtitle and the detail-panel bullets, and `note` is the reasoning. They're shown on the page verbatim. `display.chart_anchor` is the id a branch chip jumps to.
- **Editing the tree:** change `data/ancestors.json`, then run `python3 scripts/build_site.py` and commit both files. Keep the structured fields and the display text in step.
- `open_slots` lists ancestor positions with no name yet.

## Rules for working on this project

1. **Never promote a lead to confirmed without a record**, such as a census, vital record, military record or obituary. When sources disagree, record both versions with their sources. Don't silently pick one.
2. **Cite everything.** Every new fact gets a source: a URL, a record-book page or a collection name.
3. **Privacy.** Living people appear by name and relationship only (birth years are OK for Matt's parents and grandparents, who are already in the tree). Don't research living people online. Roz (Jones) Watson's parents may be living, so ask the family instead. Keep this repository private.
4. **Don't change Matt's Ancestry tree directly.** Produce a change list or a GEDCOM, and he applies the changes himself, or approves each one first.
5. **Accounts.** Never enter Matt's passwords. Ancestry and FamilySearch need him to sign in himself. Don't bypass CAPTCHAs; MyHeritage shows one.
6. **Fetching sites.** Plain fetches of Find a Grave, Ancestry and MyHeritage were blocked in the first session. Find a Grave worked through a real browser session (a same-origin `fetch()` of `/memorial/search?...` and `/memorial/<id>`). Web search snippets of Ancestry's public record pages were also useful.

## Where each branch stands (as of 2026-12-02, second session)

See section 9 of `docs/research-notes.md` for details and sources.

| Branch | Status | Furthest back |
|---|---|---|
| Noyes | Book and graves agree; parents from trees | Israel Noyes (1775–1826) and Elizabeth Prince (leads) |
| Browne and Swanton | Graves agree; dates conflict | Stephen William Browne (lead); Patience Swanton (d. 1901, NE); William Hutchinson Swanton (b. ~1820, Ireland) |
| Dunbar and Close | Book and graves agree | Nicholas Dunbar (1771–1856); Michael Close (d. 1812) and Hannah Tschumi |
| Hoobler, Harlan, Tarleton | Book and graves agree | William Hoobler (b. 1790, Berks Co., PA); James Tarlton (lead) |
| Williams and Richardson | Book and graves agree | Lt. Seth Williams (1746–1818, Revolutionary War); Nathaniel Williams (lead) |
| Wright, Tuton, Carlton | Book plus members' trees | Thomas Wright and Elizabeth McGehee (~1740, leads) |
| Gauthier and DesJardins | Book and graves agree | Jules Gauthier (b. 1868, Saint-Jérôme, QC) |
| Watson (paternal) | Ancestry and records only | John Watson (1884–1954) and Lizzie Russell, Ontario |
| **Clayton** | **Identified** (trees + graves); General link unproven | Thomas N Clayton Sr. (1858–1941) and Nora Jennings; Dr. Leonidas Jennings |
| Icard | Members' trees | John Icard (1847–1930) (lead) |
| Jones (Grandma Roz) | Unknown | Ask family |

## Backlog, in priority order

### Research
1. **Clayton:** Henry D = Henry Delamar Clayton (1898–1960), son of Thomas N Clayton Sr. and Nora Jennings; "Lekerd" = Icard (section 9.1 of the notes). Next: back this with a record (1940 census, Henry's 1960 NC death certificate), then find Thomas N Clayton's parents (1860/1870 Barbour Co. census, his 1941 AL death certificate) to test the cousin link to the General.
2. **Resolve the conflict table** in `docs/research-notes.md`: Charlotte Browne's birth year, Stephen Browne W. vs. L. (and a possible duplicate generation), Anna Swanton's birth year, Jesse Lee Wright 1907 vs. 1908, Charles Nelson Dunbar's death year (1984?), and Arthur W vs. William Arthur Watson.
3. **Watson in Ontario:** find John and Lizzie Watson with baby William in the 1921 Census of Canada; find William C Watson's US Army WWII records (he was a captain); find his immigration or naturalization record.
4. **Gauthier and DesJardins:** search the Drouin Collection (Quebec Catholic records) for their ~1897 marriage and baptisms.
5. **Extend the blank parents:** Strange W. Noyes and Relda Courtney; Christine Carlson; George Taylor Dunbar's parents; Darius Williams; Royal Olin Richardson and Susan Carey.

### Engineering
1. ~~**Make the dataset the source of truth.**~~ Done: `data/ancestors.json` is normalized and `scripts/build_site.py` inlines it into the page.
2. **Add a validation script:** flag a parent born less than ~14 years before the child, a death before birth, a missing source, or an `unconfirmed_lead` shown without its label.
3. **Export GEDCOM 5.5.1** from the dataset so Matt can import it into Ancestry or compare it with his tree. Include sources and notes, and leave out leads unless a flag is set.
4. **Generate an "Ancestry change list"**: a checklist of the edits Matt should make in the app (renames, added parents, corrected dates), produced from the differences between the dataset and his tree.
5. **Keep the page design** (see below) when regenerating it.

## Page design notes (`site/template.html` → `site/index.html`)

The app is called **Ancestry AI** (renamed 2026-12-04 at Matt's request; the header reads "Ancestry AI · Watson family").

Redesigned 2026-12-03 ("modern, futuristic"; screenshots in `docs/screenshots/`).

- Look: dark-first "research instrument" style (deep navy, faint grid, aurora glow, glass panels) with a full light theme and a toggle. Fonts: Space Grotesk (headings), Inter (text), JetBrains Mono (dates and data).
- Status colours keep their meaning: green = book and records agree; copper = Mom's book; slate = Ancestry or records only; amber dashed/hatched = lead (never shown as fact; the detail panel adds a warning banner); coral "Check" = sources disagree (both versions shown with sources).
- Four views of the same data: **Pedigree** (left to right, Matthew on the left, nested flex with CSS connectors, branch chips, zoom buttons, mouse-wheel zoom toward the cursor, click-and-drag panning), **Fan** (SVG, 10 rings), **Lifespans** (timeline grouped by generation, with war-era bands), **People** (searchable, filterable directory by family line and confidence).
- A "Viewing" picker at the top of the tree panel (and "View …'s ancestry" in a person's panel) re-roots Pedigree, Fan, Lifespans and People on any ancestor who has known parents. Ahnentafel numbers stay global; `ROOT`, `inRoot(a)` and `lgen(a)` handle the re-rooting, and the choice is remembered in localStorage (`wt-root`). Insights and Origins stay about Matthew.
- **Saved trees** (header tree button): the built-in Watson research tree plus any number of trees Matt starts for other people. A new tree has a name and a starting person; people are added from "+ Add father/mother" cards or the person panel ("Edit details"). Custom trees are saved privately to the viewer's account through the artifact `db` capability (`data/users/<uid>/t_*`, plus `prefs` for the open tree) and mirrored in localStorage (`ai-trees`, `ai-tree`); without db they stay in that browser. A custom tree is converted to the same data shape (`window.__treeToD`) and the app re-boots in place (`window.__boot`, with the pristine `#app` HTML restored and listeners removed). Watson-only sections (findings, Clayton, origins, relatives, next steps, sources) hide in custom trees. Publish with `capabilities: {sample: {}, db: {}, user: {}}`.
- A full-screen button (or the F key; Esc exits) makes the tree panel fill the window in Pedigree, Fan and Lifespans.
- Tapping anyone opens a person panel (side drawer on desktop, bottom sheet on phones): status and confidence meter, highlights (`display.facts`), life-events timeline with per-event sources and alternatives, parents/spouse/child links, "how you connect" path, research note, name variations, full source list, prev/next. Deep links: `#person-<ahnentafel>`. Search: `/` or Ctrl+K.
- Insights: coverage by generation and birthplace breakdown, computed from the data.
- Origins section: Matt's DNA results (grouped like his Ancestry screen), a map with a British Isles inset, "Tree guess vs DNA", and an estimate per great-grandparent line. Each person's panel has an "Estimated origin" block tagged "Educated guess · not DNA": edge ancestors use `data/origins.json`, everyone else averages their parents. Keep the guess label wherever estimates appear, and update `origins.json` when a new edge ancestor is added.
- **Ask about your family** (floating button, plus "Ask Claude about …" in each person panel): a chat that uses the artifact `sample` capability, so it only appears when the page is opened as the Claude artifact (published with `capabilities: {sample: {}}`). Each question sends a compact text digest of the whole dataset, relatives and DNA, built in the page, with rules: answer only from the data, never state a lead as fact, origins are guesses, living people by name and relationship only. The model tags people as `[[#N]]`, which the page turns into chips that open that person.
- Static sections in the template: findings, "The Clayton question", next steps, sources. "Also in Mom's book" is built from `data/relatives.json`, which `build_site.py` now inlines too.
- Matt mostly views it on an Android phone: check 412px width (no horizontal page scroll) after changes.
