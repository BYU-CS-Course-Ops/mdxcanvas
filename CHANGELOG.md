# Changelog

## 0.8.17 - 2026-12-14

### Added

- Added the Jinja `read_frontmatter(path)` helper, which returns a Markdown file's YAML frontmatter mapping or `{}` when no complete block is present.
- `<include>` now omits Markdown YAML frontmatter from included content. `lines` ranges continue to address absolute source-file lines, including frontmatter.

## 0.8.16 - 2026-12-03

### Fixed

- An assignment group's `weight` accepts a decimal, such as `weight="0.5"`. A whole
  weight parses as before.

## 0.8.15 - 2026-11-20

### Changed

- A resource can now indicate `reapply_on_update=True` which will cause the resource to be updated if any of its dependencies are updated.
  - Before this release, resources were updated only if a dependency was created.
- Quiz question-order postprocessing now runs after related questions are created,
  updated, or deleted. 
  - This fixes a race-condition between updating questions and setting the total points for a quiz.
- Update states are now ordered before referring resources in the deployment (before it was just Create states that came before)
  - This should address the module-item ordering problem
- Changes to `title`, `uri`, `page_url` now trigger updates in resources that use those attributes in a reference.
  - This addresses a bug with stale `course-link` displayed-text updates
- Bump `pymarkdown` version to `11.0.2` to address a security vulnerability

### Upgrade note

- We now track resource dependencies in the ledger. This is so resources that must update when a dependency is deleted—and must run AFTER the deletion has run in Canvas—can identify the specific resource deletion events they are waiting on.
  - Errors cause by this lack of information before this release will have to be addressed manually.

## 0.8.14 - 2026-11-09

### Added

- More complete content-authorings skills

## 0.8.13 - 2026-11-03

### Added

- Quiz question and quiz-total `points` values now accept finite decimal numbers.
  Multiple-true-false totals are distributed evenly across their generated questions.

## 0.8.12 - 2026-10-21

### Fixed

- A deploy that cannot find referenced files now reports all of them at once rather than stopping at the first. A file included by several pages is reported once.

### Changed

- `img`, `file`, `zip` and `course-settings` raise `FileNotFoundError` for a missing file, matching `include` and `md-page`. Code catching `ValueError` on those tags must catch `FileNotFoundError` instead.

## 0.8.11 - 2026-09-24

### Added

- `<group-category>` declares a student group category, with `name`, `self_signup`, `group_limit` and `auto_leader`, inside a `<group-categories>` block. An `<assignment>` joins one by id through `group_category`, the way `assignment_group` already works. Groups and their membership are still managed in Canvas.

## 0.8.10 - 2026-09-22

### Changed

- Remove `is_section_specific` attribute from `announcment` tag; this field is derived from the presence of the `specific_sections` attribute.

## 0.8.9 - 2026-09-22

### Changed

- Tag attribute parsing is now strict. Unknown attributes used to log a warning, but will now raise a `ValueError`. Courses with misnamed or hallucinated tag attributes will no longer deploy.

### Fixed

- `answer_comments` on a `<pair>` in a matching question no longer reports as unprocessed. It was read correctly but never declared.

## 0.8.8 - 2026-09-22

### Added

- `is_section_specific` and `specific_sections` on `<announcement>` send an announcement to named sections instead of the whole course.

## 0.8.7 - 2026-09-21

### Fixed

- Quarto slides were rebuilding on every deploy regardless of what files were changed; now they only rebuild when files used by the slide deck are changed.

## 0.8.6 - 2026-09-18

### Added

- Programmatic support for skilldir, e.g. `from mdxcanvas import skilldir`

## 0.8.5 - 2026-09-17

### Fixed

- `points` on a `file-upload` question is now honoured (previously only recognized `points_possible`). 

## 0.8.4 - 2026-09-15

### Added

- `mdxcanvas --version` prints the version
- `mdxcanvas --skilldir` prints the location of installed `myteam`-compatible skills (these skills are agent-legible without `myteam`)

## 0.8.3 - 2026-09-15

### Fixed

- Human-facing report had too-much inactionable error content; dependency-failed errors are now summarized.

## 0.8.2 - 2026-09-14

### Added

- Exceptions originating in Jinja template rendering now give a best-effort attempt at including the template line causing the error. Helps with debugging.

## 0.8.1 - 2026-09-11

### Fixed

- Quarto slide rendering now includes local project assets before embedding them in standalone HTML, and asset changes trigger redeployment.

## 0.8.0 - 2026-09-10

While a major version increase (0.7 → 0.8), 0.8 does not introduce any breaking changes in syntax or behavior. It involved a significant re-write of the deployment machinery, so there is some risk of new bugs. Keep this in mind when upgrading from 0.7.x. 

### Added

- Added deterministic deployment planning shared by dry-run and live deployment, with dependency-aware concurrent execution, cycle handling, progress logging, and partial-success reporting.
- Added nested JSON deployment reports with per-action outcomes, contextual errors, manual-review metadata, and grouped Canvas links in human output.
- Added versioned ledger validation and migration, including rejection of ledgers created by newer MDXCanvas versions.

### Changed

- Made source authoritative by default: omitted tracked resources are deleted or untracked according to resource policy. Use `--no-cleanup` for targeted deployments; the former `--cleanup` option is removed.
- Made `--dry-run` read-only for Canvas resources and the deployment ledger while reporting the exact planned actions.
- Updated deployment and erase behavior to use the unified resource-handler pipeline and deterministic ledger state.

### Fixed

- `--dry-run` now correctly reports expected changes without changing Canvas resources.

## 0.7.11 - 2026-09-10

### Fixed

- Made Quarto slide downloads self-contained by bundling local JavaScript, CSS, images, and other assets into the generated HTML file.

## 0.7.10 - 2026-09-02

### Fixed

- Changed Quarto slide links to open standalone Reveal.js decks in a new browser tab instead of Canvas's file preview pane.

## 0.7.9 - 2026-09-02

### Added

- Added control for Canvas Course Navigation using `<navigation>` and ordered `<tab name="..."/>` elements.

## 0.7.8 - 2026-08-21

### Fixed

- Stopped reporting `answer_comments` as an unprocessed field on fill-in-the-blank, fill-in-multiple-blanks, and numerical answers. The attribute was always applied -- `_add_answer_comments` reads it directly from the tag -- but the three question types that also run `parse_settings` over their `<correct>` tags did not list it, so every answer carrying feedback logged a spurious warning. Parsed answers are unchanged.

## 0.7.7 - 2026-08-18

### Added

- Added `mdxcanvas skilldir` to print the installed MDXCanvas skills directory for use with tools such as `myteam`.

### Fixed

- Corrected normal stale-resource cleanup to remove stale quiz questions rather than entire stale quizzes. Stale module items continue to be removed by default.
- Updated CLI help to describe the corrected default cleanup behavior.
