# Changelog

All notable changes to this skill are documented here.

The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and
the skill uses semantic versioning for behavior changes in `SKILL.md`.

## [4.2.0] - 2026-11-24

### Fixed

- Register honest negative evidence reviews and audits without forcing
  `inventory_complete: true` or invented excerpts. Only `uncertain` assessments
  may omit excerpts; supported and contradicted claims still require them.
  Incomplete inventories remain explicit gate blockers and cannot close defect
  families. Rejected rounds can be consolidated and closed without approval.
- **Embedded Font in PDF Tables & Bullets (`scripts/pdf/render.py`)**: explicitly binds `("FONTNAME", (0, 0), (-1, -1), ...)` on all ReportLab `TableStyle` blocks and `bulletFontName` in `styles()`, eliminating `unembedded_fonts: page 1: /F1` failures on documents with tables or bullet lists.

### Added

- Incident-bound explicit user authorization for manual emergency resumption
  after escalation. Default automatic restart limits, checkpoint/diagnosis
  validation and the thirty-minute phase deadline remain enforced; authorizations
  cannot be replayed across incidents and are preserved in the emergency journal.
- Thirty-minute per-phase emergency deadlines, independent of heartbeats:
  cooperative pause requests, immutable checkpoints, runtime-stop acknowledgement,
  mandatory diagnosis/replanning and hash-checked resumption. Health and resume
  block progress while overdue/paused; a second restart of the same phase/cycle
  is refused. No agent execution, forced cancellation or quality approval is inferred.
- **Model Effort Calibration & Intra-Family Fallback (`scripts/checks/lint_agents.py`, `SKILL.md`)**: validates `reasoning_effort` (`low|medium|high|xhigh|max`), enforces same-family `fallback_model` parity (e.g. `gemini-4-hydrogen`, `grok-4.6`), and checks `--available-tools` compatibility (`apply_patch` for Codex models).
- **Parallel Audit DAG & Zero-LLM Markdown Rendering (`scripts/checks/cycle_artifacts.py`)**: `consolidate()` automatically ingests `reports/cycle-NN-*rubber-duck.json` alongside reviewer JSONs and renders Markdown views with zero LLM tokens, enabling simultaneous parallel execution of reviewers and `swarm-rubber-duck` without duplicate `.md` generation.

## [4.1.0] - 2026-11-12

### Added

- Goldfish `brief.md` isolation and Blind Paraphrase comprehension gate (`comprehension_contract: goldfish-v1` in `SKILL.md`, `scripts/checks/evidence.py`, `scripts/checks/gate.py`, `scripts/checks/cycle_artifacts.py`, `schemas/evidence/contract.json`, `docs/editorial-review.md`, and `docs/evidence.md`):
  - `evidence.py freeze` generates an immutable sanitized `reports/evidence/reader-context/<composition_id>-c<NN>.json` manifest (single-line audience, editorial profile, concise topic labels, and frozen artifact descriptors, never the `brief.md` prose body) and marks `editorial_reviewer` dispatches with `isolation: goldfish-v1` and `fresh_task_required: true`.
  - `editorial_reviewer` (`reviewer-*-clarity`) records `editorial.blind_paraphrase` (`reader_context`, `central_thesis`, `how_parts_connect`, `unconnected_sections`); `gate.py` and `evidence.py` reject verbatim copy-paste from the reviewed text (`exit 3`) and block any non-empty `unconnected_sections`.
  - `rubber-duck` confronts `blind_paraphrase` against the real `brief.md` via `paraphrase_check` (`reviewer`, `brief_sha256`, `matches_brief`, `justification`), enforcing `critical: true` and a structural gate block whenever `matches_brief` is `false`, while preserving exact backward compatibility for historical `3.x` and `4.0.0` swarms.
- Formal `CONTEST` and `ESCALATE` resolution protocol in `evidence.py resolution` (`scripts/checks/evidence.py`, `scripts/checks/final_report.py`, `schemas/evidence/contract.json`, `SKILL.md`, and `docs/evidence.md`):
  - Adds `status: "contested"` adjudicated exclusively by the independent auditor (`contest_rulings` with `verdict: "upheld"`), requiring line-verified span citations in the frozen candidate or source corpus (corpus source mandatory against `factual_reviewer`), rejecting author-intent excuses (`"foi intencional"` / `"this was intentional"`) and comprehension-gap contests against `editorial_reviewer`, and recording transparent `contested_override` provenance without mutating original reviewer JSONs.
  - Adds `status: "escalate"` (`pending_user` -> `ask_user` -> `decided` with `update_document` or auditor-confirmed `waive_finding` via `escalation_rulings`), preventing premature author capitulation or spurious 2-cycle `diagnosis_required` stalls on missing out-of-band business decisions while forbidding waivers on unsupported factual claims and surfacing all contested/escalated resolutions in `final-report.md`.
- Phase 0 `"Author Decides Architecture"` framing gate (`SKILL.md` Section 11, coordinator template, and checklist):
  - Separates mechanical defaults from open structural forks in prescriptive RFCs, architectures, and engineering playbooks (`technical-report`), presenting up to three neutral architectural options (mechanism, trade-offs, and failure conditions, with no `(Recomendado)` favorite) via `ask_user` before creating `brief.md` and agents, while converting them into formal evaluated alternatives without looping when the user delegates the recommendation.
- TRIZ-inspired False-Compromise Audit in `reviewer-*-decision` for `technical-report` and `textbook` modes (`SKILL.md` Sections 2.1, 6.2, 13, 15, `docs/editorial-review.md`, and `tests/fixtures/editorial/false-compromise-calibration.json`):
  - Distinguishes real theoretical, SLA, budget, or scope invariants from avoidable coupling solvable by established architectural patterns, enforces mandatory Step 0 anti-overengineering (`"Nenhum falso compromisso detectado"` when balanced), requires explicit secondary operational liabilities for any proposed pattern, keeps peripheral coupling advisory (`severity: minor`), and adds rubber-duck audit checks on both unexamined false dilemmas and speculative reviewer over-engineering.
- Book-mode (`pdf_profile: book` / `editorial_profile: progressive-book`) structural and literary completeness gates in `preflight_markdown(..., book_profile=True)`:
  - Enforces 100% `:::chapter-art` opening plates across all narrative H1 units (`Prólogo`, numbered chapters, `Interlúdios`, `Epílogo`), `:::footnote` and at least one editorial box (`:::callout`, `:::pullquote`, or `:::factbox`) per numbered chapter, and minimum prose word-count floors (`>= 1200` words per chapter; `>= 450` words per prologue/interlude/epilogue).
- CJK glyph coverage verification in `NativeTitleBanner.select_font()` (`scripts/pdf/render.py`) and `missing_native_title_glyphs` inspection check in `scripts/pdf/inspect.py`:
  - Probes macOS/Windows CJK font collections across TTC sub-font indices (`Songti TC Bold`, `Hiragino Sans GB`, `AppleSDGothicNeo`, `Yu Mincho`, `MS Mincho`) against empty/tofu `.notdef` masks, records `missing_glyphs` in `layout.json` placements, and fails `inspect_pdf()` if any `native_title` character lacks coverage.
  - Tracks multi-page `TableOfContents` splits (`_tracked_toc_split`), preserves running headers on TOC/LOI continuation pages (`current_heading_only`), enables drop caps after `:::chapter-art`, and labels `Pranchas` accurately for prologues, chapters, interludes, and epilogues.
- `fetch_media.py` enhancements for `FLUX.2-pro`:
  - Native macOS Keychain lookup via `Security.framework` (`ctypes`) alongside Windows Credential Manager (`CredReadW`), `--reference-image` alias for structural `img2img` reference grounding, `sanitize_flux_prompt()` to prevent false-positive HTTP 400 content filters on historical terms, and `auto_crop_engraving_bytes()` to strip idle outer margins/frames automatically.
- Immutable per-candidate inventory snapshots (`reports/evidence/inventories/<candidate_id>.json`) in `evidence.py` so recomposing within the same review cycle never invalidates earlier candidate inventory descriptors, plus unified `sources-check.json` schema (`results`/`sources` and `counts`/`summary`) across `verify_sources.py`, `final_report.py`, and `update_memory.py`.

## [4.0.0] - 2026-10-31

### Added

- `evidence-v1`: stdlib SQLite ledger with explicit candidate/source/claim/
  occurrence/assessment relationships, append-only transitions, checked exports
  and explicit recovery that never restores approval automatically.
- Frozen candidate manifests; full-document factual inventories, exact source
  excerpts, cross-occurrence judgments, independent auditor JSON and persistent
  defect families with owner/auditor reassessment.
- Recorded default ceiling of 10, explicit user extensions and diagnosis after
  two rounds without verified substantive evidence or resolved findings.
- Initial D route regression fixture retaining F16:141 and annotated conflict,
  integrity, missing-audit, four-veto and family-resolution controls.

### Changed

- Evidence-aware consolidation preserves originals and declared hashes; missing
  audits remain pending. Current gate, monitor, resume, final-report and memory
  paths share the same evidence validation.
- Source extraction also preserves content-addressed corpus versions; failed
  refreshes do not attest old content as new evidence.
- Unchanged passages may reopen a previous A on a newly discovered evidenced
  defect. Historical records remain readable, not certificates for new delivery.
- PDF text selection refuses ambiguous bundles rather than selecting by mtime.

## [3.6.0] - 2026-10-30

### Added

- Thermal bookbinding (`Mimo Binding Book`) layout and sheet architecture for A5 `book` and `almanac` profiles:
  - Mirrored inner spine (`46 pt`) and outer (`32 pt`) margins across odd (recto) and even (verso) pages in `BookDocument.handle_pageBegin()`, plus mirrored running header/folio coordinates;
  - Dedicated 210 g/m² white cover stock (`cover_bg_hex="#ffffff"`) with an automatic blank verso on Page 2 (`BlankPage`), 70 g/m² interior starting on Page 3 (odd recto), and `EvenBackCoverPad` + `BlankPage` before `:::back-cover` so the Back Cover always lands on an even total page count with a blank inside recto (`Total - 1`) and printed outside verso (`Total`);
  - Optional `"native_title"` field in `:::cover-art` (`NativeTitleBanner`) for rendering native-script titles (e.g. Japanese kanji/kana) on the front cover, and open-vignette border preservation in `_trim_engraving_border()`.
- A5 print-publishing upgrade for `book` and `almanac` profiles (`148 × 210 mm`):
  - Full 4-weight **IBM Plex Serif** family (`Regular`, `Bold`, `Italic`, `BoldItalic`) tuned for **papel Pólen** printing (`body_font="DSSerif"`), replacing sans-serif `Carlito` in book/almanac prose, quotes, lists, and callouts;
  - Dedicated **Primeira Capa (Front Cover)** on page 1 (`:::cover-art`, `# Title`, `## Subtitle`, and ornamental border/vignette, automatically breaking to page 2 before any introductory `Apresentação` paragraphs);
  - Dedicated **Contracapa (`:::back-cover`)** directive rendered on the final page with cover stock background, kicker, title/subtitle, synopsis, critical/editorial blurbs, highlights, and colophon;
  - Automatic stripping of inline `[Fxx]` bracket clusters from prose, captions, pullquotes, callouts, and factboxes in `book`, `almanac`, and `magazine` modes while preserving the full source bibliography at the end of the work.
- Three new publication modes and PDF visual profiles (`magazine`, `book`, and
  `almanac`) alongside `technical-report` and `textbook`:
  - `magazine` (`editorial_profile: magazine-feature`): narrative feature layout
    with warm editorial palette, continuous section flow, pull-quotes, backstage
    callouts, and verified photography/engravings;
  - `book` (`editorial_profile: progressive-book`): shelf-ready book layout with
    mandatory 3-layer progressive learning curve (Layer 1: beginner gateway;
    Layer 2: historical/conceptual progression; Layer 3: deep mastery &
    reference), warm paper cover, serif chapter headings, and didactic callouts;
  - `almanac` (`editorial_profile: illustrated-almanac`): modular compendium for
    non-linear browsing with catalog factboxes, *"Você Sabia?"* curiosity cards,
    timelines, and illustrated entries.
- New authored PDF blocks (`:::pullquote`, `:::callout`, `:::factbox`) and
  `credit` support on `:::figure` (`kind: "image"`), fully verified by
  `inspect_pdf` and `cycle_artifacts.py preflight`.
- `scripts/checks/fetch_media.py`: deterministic media acquisition, bespoke
  FLUX.2-pro engraving generation (`--flux-prompt`, `--flux-style` `engraving` |
  `manga-engraving` | `technical-cutaway` | `editorial-illustration`, with
  Windows Credential Manager `CredReadW` key retrieval for Azure APIM), and
  verification helper for normalizing (RGB PNG/JPEG) and recording SHA-256 +
  provenance metadata of photos and engravings in
  `sources/media/media-manifest.json`.
- Bespoke cover artwork (`:::cover-art` with optional JSON `{"style": "hero-image", "src": "sources/media/..."}` or title-seeded vector mountain/horizon plates) and heading-length guards (`heading_too_long` in `cycle_artifacts.py preflight` and `source.py`, plus word-boundary running header truncation in `render.py`).
- Local source corpus caching (`verify_sources.py --corpus-dir sources/corpus`):
  extracts readable plain text from verified HTML/text sources into
  `sources/corpus/<ID>.txt`, records `corpus_path`, `text_chars`, and
  `corpus_sha256` in `sources-check.json`, and warns on thin landing pages
  (`< 300` chars) so authors and fact reviewers can verify claims locally in
  milliseconds without repeated `web_fetch` calls across cycles.
- Fast Markdown/PDF preflight (`cycle_artifacts.py preflight` and automatic
  preflight in `assemble`): detects long dashes (`—`/`–`), unsupported PDF font
  glyphs (`²`, `³`, `ō`, `∞`, CJK), `flow` figure label overflows, and missing
  `:::cover-art` / `:::pagebreak` directives in `< 0.2 s` before invoking
  ReportLab/PDFium.
- Comparable source diffing and reviewer JSON validation in
  `cycle_artifacts.py`: preserves `reports/cycle-0N-source.md` so cross-cycle
  diffs always compare Markdown-to-Markdown (while syncing
  `cycle-0N-editorial-text.txt` from `output/pdf-cycle-0N/editorial-text.txt`),
  parses topic definitions from `brief.md` body when omitted from frontmatter,
  normalizes reviewer JSON alias keys (`id`/`justification`), and rejects
  blocking grades (`<= A-`) paired with non-blocking `"Aprovado"` or empty
  actions.
- `check_update.py`: checks whether the installed `<DOCSWARM>` clone is behind
  `origin/main` at the start of Phase 0 and, upon explicit user approval via
  `ask_user`, fast-forwards the clone (`--apply`) and reloads extensions
  in-place via `extensions_reload`.
- Real-time token accounting in `document-swarm-monitor`: listens to
  `session.usage_record` (and reconciles `subagent.completed`), displaying live
  per-agent token counters on graph cards and in the Details tab, plus round and
  cumulative token totals (`Input / Output / Cache`) in the top summary bar,
  and adapts the canvas layout vertically when resizing the window height.
- `cycle_artifacts.py` (`assemble`, `diff` and `consolidate`): deterministic
  section assembly, cross-cycle text/PDF-page diffing (`cycle-0N-diff.json` and
  `cycle-0N-diff.md`), automatic carry-forward of uncontested `>= A` grades on
  unchanged topics, automatic SHA-256 descriptor binding (`editorial` and
  `pdf_inspections`), and zero-token generation of `cycle-0N-<reviewer>.md`,
  `cycle-0N-review.md` and `cycle-0N-review.yaml`.
- Conditional rubber-duck cadence: cycles already rejected by the reviewer
  matrix record `rubberduck.skipped_reason: "matrix_rejected"` without
  dispatching the `rubber-duck` LLM agent, while `gate.py` strictly requires a
  real rubber-duck audit before any `approved` outcome (`exit 0`).
- Cross-cycle grade stability in `gate.py`: lowering a topic or editorial
  surface that the same reviewer already graded `A` or `A+` in cycle `N-1`
  (without a rubber-duck challenge in cycle `N-1`) now requires a verified
  `regression` block (`text_changed_regression` or
  `factual_or_cross_table_contradiction`) proving either that the cited quote
  changed in cycle `N` or that a factual/cross-table contradiction exists.
- Deterministic inventory and reference checks in `verify_tables.py`:
  `rows`, `match_keys` and `refs` validate row counts, primary-key uniqueness,
  key-sequence parity across paired tables and canonical entity references in
  action plans before reviewers are dispatched.

### Fixed

- Reject (`exit 3`) incoherent editorial reviews that record only `minor`
  findings (zero `blocking` findings) while assigning blocking grades (`< A`)
  to editorial surfaces or topics.
- Preserve native Space activation on focused presentation controls, scope the
  position counter to support pages, and prevent delayed dialog-close events
  from undoing subsequent navigation.
- Keep disabled HTML controls fully opaque and add alternative descriptions to
  saved PowerPoint controls and the faithful deck's page images.
- Exercise keyboard activation against a non-adjacent index destination, with
  deliberately broken keyboard and support-counter controls in regression tests.

## [3.5.0] - 2026-10-05

### Added

- Execution health measured outside the agent loop: the monitor extension tracks
  the age of the newest observation and publishes `health.json` per execution,
  so a wedged session that keeps reporting `processing` is still seen as stalled.
- `health.py`: stdlib health table composed from artifacts, the resume projection
  and the extension record; prints "not observed" instead of a plausible value.
- `resume.py`: stdlib projection of the next deterministic step of the cycle
  contract plus a durable `reports/resume.json` bound to artifact hashes, so a
  fresh session can continue and a changed artifact forces a recomputation.
- Watchdog protocol in `SKILL.md` section 2.6: a five-minute scheduled prompt
  that prints the table, a recovery catalogue R1 to R5, forbidden actions and
  ceilings of one action per tick, two per agent per cycle and six per execution.
- `docswarm_monitor` operation `recovery`, journaled per event and capped by the
  extension, plus a recovery section in `final-report.md` so a resumed execution
  never looks clean.
- Stall and lost-observation indicators in the monitor panel.

### Changed

- Restrict `SKILL.md` frontmatter trigger description to explicit swarm
  requests and add a mandatory Phase 0 opt-in prompt (`ask_user`) whenever the
  skill is loaded on a general document review/modification request without an
  explicit `"swarm"` / `"document-swarm"` mention.
- The health classification no longer trusts the session label over the
  measurement: `processing` beyond the threshold with no running agent is
  reported as stalled, and a running agent earns grace only up to three
  thresholds.
- A health file the extension stopped refreshing is discarded in favour of
  artifact ages, and the report says so.
- The monitor's internal read failure channel was renamed from `health_error`
  to `reader_error`, to separate it from execution health.

## [3.4.0] - 2026-10-05

### Added

- Optional presentation delivery: one authored DeckSpec produces offline
  interactive HTML, an image-faithful PowerPoint file and an editable PowerPoint
  file with native title, text, tables, shapes and anchored connectors.
- Strict JSON deck schema with a stdlib schema subset validator, a redistributable
  neutral theme and standard-library TrueType metrics shared by all three outputs.
- One resolved composition plan: pages, lines, reading order, support pagination
  per origin and a reconstructed navigation graph including disabled extremes.
- Offline HTML runtime with a strict content policy, no inline styles, modal
  support dialogs, focus return, keyboard sequence and separate presenter notes.
- Artifact inspection of the saved files: delivered markup, OOXML inventory,
  notes, hidden support slides, anchored connectors, stage bounds, package safety
  and real browser interaction in a pinned Chromium.
- Environment qualification that measures the installed PowerPoint, rehearses
  edit/save/reopen on copies and calibrates the visual difference per page.
- `presentation_contract.py`: stdlib gate validation that rebuilds pages,
  materialisations, navigation and the review domain from the deck itself.
- `preflight`, `build`, `inspect` and `publish` operations plus acceptance
  recording and an all-or-nothing promotion to a new destination.

### Changed

- `artifact_type: presentation` selects the new delivery; absent it, historical
  entries stay documental and legacy slide fields keep their original meaning.
- Presentation reviews cover a closed set of dimensions per topic, per page and
  per format; none of them accepts `not_applicable`, and `editorial-v1` still
  applies to the full delivered text.
- Non-terminal inspection states (`pending`, `not_evaluated`, `unsupported`,
  `stale`) never approve: the gate returns 3 instead of a grade.
- The document path is unchanged and gains no mandatory dependency; the
  presentation libraries stay outside `scripts/checks`.

## [3.3.0] - 2026-10-05

### Added

- Optional portable Markdown-to-PDF engine using ReportLab/Platypus, with textbook
  and technical-report profiles sharing a common visual identity.
- Original vector cover artwork, justified flowing text, navigable contents,
  multipage tables, literal code, Unicode formulas and source-authored vector figures.
- Bundled unmodified OFL fonts, their licenses and pinned upstream hash manifest.
- Artifact-based PDFium inspection of text/operator fidelity, glyph bounds,
  raster visibility, table/figure layout, links, navigation and font embedding.
- PDF/PNG/inspection/manifest bundles and stdlib gate validation of their hashes.
- `docswarm_pdf` render/inspect extension and opt-in personal installation.
- Reference fixtures and deliberately damaged PDFs covering text/operator loss,
  missing pages, invisible text, margin overflow and erased vector ink.

### Changed

- New PDF deliveries are composed and mechanically inspected before full
  editorial/visual review. The engine neither rewrites source content nor grades it.
- PDF dependencies remain optional and outside `scripts/checks`; existing
  pre-3.3 historical documents keep their original validation contract.
- Installation examples, workflow diagrams and output trees include the optional
  PDF bundle and the current inspection/review order.
- Git preserves original font and license bytes, preventing platform line-ending
  conversion from invalidating the pinned artifact hashes.

## [3.2.2] - 2026-10-02

### Changed

- Public documents prefer descriptive names; required acronyms and local codes
  need first-use definitions, consistent meanings and self-contained visual legends.
- Internal swarm IDs remain in control artifacts. Renderers consume approved
  labels instead of inventing abbreviations during composition.
- Clarity review and rubber-duck audits explicitly cover opaque codes, late
  definitions, conflicting meanings and unsupported claims of market standards.
- Declaration templates and existing-declaration guidance include nomenclature
  duties without adding agents or changing the `editorial-v1` data contract.
- Declaration linting rejects duplicate frontmatter keys instead of silently
  allowing a stale guidance version or model field to override the intended value.

### Added

- Stdlib `inspect_nomenclature.py` reports lexical candidates and source locations
  without guessing definitions, assigning grades or claiming complete coverage.
- Nine annotated nomenclature calibration cases, including correctly defined
  local codes, and scanner/reader/editorial regression coverage.

## [3.2.1] - 2026-10-02

### Changed

- Editorial justifications now explicitly address wording, referents, tone and
  standalone meaning, independently of technical correctness or decision quality.
- Authoring guidance converts internal directions into stated application
  conditions, limitations and consequences without inventing customer requirements.
- Visual evolutions preserve facts, logic, scope and caveats while permitting
  wording corrections, followed by renewed review and artifact binding.
- Rubber-duck audits compare grades with passages and justifications and return
  unsupported editorial approvals to the responsible reviewer without silently
  replacing the grade.
- Declaration templates and profile-reuse metadata carry the guidance version;
  existing declarations must be updated explicitly.

### Added

- Annotated calibration pairs across titles, openings, prose, cards, captions and
  conclusions, including a technically valid shared-AKS recommendation with
  unsuitable wording and an acceptable negative statement.
- Regression cases distinguish annotated editorial judgments from mechanical
  schema/hash validation. The `editorial-v1` data contract is unchanged.

## [3.2.0] - 2026-10-02

### Added

- Explicit `editorial-v1` review contract for new documents and evolutions,
  covering titles, openings, prose, captions and conclusions.
- Current-cycle, full-document editorial assessments with concrete quotations,
  independent wording grades and unresolved-finding vetoes.
- Delivery/text hash verification and agreement with the assigned reviewer's
  original JSON before approval, final reporting or profile reuse.
- Annotated generic/specific wording fixtures and end-to-end editorial gate tests.

### Changed

- Authors and coordinators must keep editorial wording in the source document;
  renderers cannot introduce unreviewed slogans, headings or callouts.
- Visual quality and historical approval no longer substitute for the current
  editorial assessment. Targeted/layout-only editorial reviews are invalid.
- Monitor, final report and memory eligibility share current-artifact validation.
- Historical pre-contract reviews keep their original semantics; existing PDFs
  and prior grades are not silently rewritten.

The checks validate review records and artifact identity, not AI authorship or
writing quality inferred from a blacklist. Semantic judgment remains explicit.

## [3.1.0] - 2026-10-01

### Added

- Read-only local swarm monitor with agent graph, live runtime states, cycles,
  per-reviewer scores, artifact details and execution history.
- Compact 720x480 default panel with a short indicator strip, accessible tabs,
  in-panel scrolling and an expand/compact control.
- DPI-aware fitting of the native Copilot canvas window on Windows, bound to the
  host process and a unique execution title. Expansion/compaction resize only
  that window; ordinary browser tabs retain host-managed sizing.
- Copilot canvas extension with automatic local-browser fallback, explicit task
  correlation, native lifecycle observation and task-state reconciliation.
- Versioned per-execution journals and atomic snapshots, with replay, writer
  ownership and stale-observation handling.
- Structured individual reviewer artifacts and a stdlib artifact projection reader.
- Optional `gate.py --output` records tied to the exact review bytes.
- Native Node, Python, installer and isolated demonstration fixtures.

### Changed

- The skill publishes actual coordinator milestones and registers dispatches
  before invoking the real task tools. The monitor never controls agents.
- Installers register the personal extension by default, with document-only
  opt-out, managed-link preflight and non-destructive collision handling.
- Personal registration yields to a project copy to avoid duplicate global tool
  names when both extension sources are loaded.
- Idle agents are labeled as available rather than implying a user response.
  Principal-session activity is observed separately, follow-up correlation uses
  native task/turn identities, and new finish requests wait for `session.idle`
  instead of freezing observation before the runtime settles.
- Python-to-Node transport explicitly preserves UTF-8. Machine-readable JSON
  output is encoding-independent; files retain readable UTF-8 text.
- Source documents, approvals and historical deliverables remain authoritative;
  unavailable monitoring never relaxes the document quality gate.

## [3.0.0] - 2026-10-01

### Removed

- Presentation creation and evolution, PPTX triggers, slide-author and deck-builder
  templates, content/design reviewer variants, rendering workflow and deck example.
- Presentation toolchain checks and installation from both installers, including
  `-WithPresentation` and `--with-presentation`.

### Changed

- The skill now creates and evolves documents only; the Principal Cloud Solution
  Architect editorial profile and document quality workflow remain in place.
- Document final reports omit slide and deck sections when the review has no such
  fields. Historical deck reviews retain their original grades and blocking rules.
- Unsupported installer arguments fail before installation instead of being ignored.
- Existing deliverables, reports and historical changelog entries are preserved;
  previously installed presentation tools are not uninstalled.

## [2.1.0] - 2026-10-01

### Added

- Shared Principal Cloud Solution Architect editorial profile for cloud
  architecture documents and presentations, with audience-specific depth.
- Explicit editorial profile in new briefs and role-specific contracts in
  declarative agents, including reused profiles.

### Changed

- Existing authors apply the profile; clarity, decision-completeness and factual
  reviewers assess their own dimensions without rewriting the content.
- Editorial criteria feed the existing topic grades and quality gate instead of
  introducing a separate editor, agent or approval stage.
- Coordinators align voice and terminology without inventing facts or silently
  resolving technical disagreements.
- Slide authors preserve decision context and visible conditions; deck builders
  preserve meaning, sources, caveats and speaker notes from the specs.
- Instruction-only updates preserve historical deliverables and approvals;
  applying the profile to existing content requires the evolution workflow.
- README and document/deck examples describe the new editorial responsibilities.

## [2.0.0] - 2026-07-13

### Added

- Deterministic source verification with cache and auditable JSON.
- Deterministic arithmetic checks for marked Markdown tables.
- Structured review YAML and an executable quality gate for documents and decks.
- Generated factual skeleton for `final-report.md`.
- Agent frontmatter linting and session model provenance rules.
- Curated cross-swarm memory with proposal-first updates.
- Skill version stamps in briefs and final reports.
- Python stdlib test suite and real arithmetic regression fixtures.

### Changed

- Evidence requirements are now proportional to the reviewer role.
- The cycle order now runs source and table checks before reviewers.
- The final decision follows `gate.py` exit codes instead of prose interpretation.
- Escalation now generates the deterministic final report before notifying the user.
- Unattached table-check markers fail instead of silently disabling arithmetic checks.
- README is an entry point; `SKILL.md` is the sole behavioral specification.
- Repository paths use `/` except in Windows-specific commands.

## [1.2.0] - 2026-07-07

### Added

- PowerPoint presentation mode with slide authors, deck builder, content review,
  multimodal design review, native rendering and speaker notes.
- Optional presentation toolchain installation.

## [1.1.0] - 2026-06-29

### Added

- Explicit model selection, reasoning effort, context tier and rationale per
  declarative agent.
- Document evolution workflow and worked CoE de Nuvem example.

## [1.0.0] - 2026-06-29

### Added

- Initial standalone Document Swarm skill with authors, reviewers, coordinator,
  rubber duck, evidence tracking and the `A` quality gate.
