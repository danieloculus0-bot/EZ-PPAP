# EZ-PPAP Development Roadmap

Status: proposed development plan; no implementation or production qualification is implied.

## Mission
Reduce supplier-side labor required to complete customer-provided PPAP packages. The customer controls the submission format. Import that format, populate it from supplied evidence, generate reviewable supporting documents, and return the original format with minimal manual re-entry. This is a completion workbench, not an ERP or APQP administration replacement.

## P0: Confidentiality and repository boundaries
- This public repository contains generic source, independently authored documentation and fabricated test fixtures only. Never publish real company/customer names, drawings, templates, part identifiers, proprietary process data, completed packages, customer-derived mappings, screenshots, logs, prompts or metadata.
- The owner-designated private and confidential repository is the sole permitted GitHub destination for customer or proprietary material. Verify private visibility and access before any authorized transfer. Never upload such material automatically.
- Keep actual working documents and learned mappings in a user-selected private local workspace outside public repository checkouts. Do not rely on Git ignore alone.
- Public issues, PRs, CI logs, release bundles, Pages, caches, screenshots and artifacts use only independently fabricated inputs. No private file links or identifying metadata.
- Default to local processing with no telemetry. Remote AI transmission requires explicit project-level authorization and organizational permission. No arbitrary filesystem access or uncontrolled data egress.
- Treat imported files as untrusted data. Do not execute macros, embedded instructions or external links on import. Preserve them where export fidelity requires it.
- Keep secrets outside Git. Add pre-commit and CI sensitive-file checks, synthetic-fixture allowlists and release-content inspection. These checks are defense in depth, not proof of confidentiality.
- Preserve the working EZ FAIR baseline. Reuse via a version-pinned adapter; do not modify its existing workflow.

## P0: Shared UI and product identity
Use the existing EZ FAIR and EZ CAD interface as the visual and interaction source of truth, not a newly invented dashboard theme. Inspect the current applications before implementing.
- Match the established dark theme, typography, colors, spacing, icon treatment, buttons, dialogs, menus, input controls, file selection, progress indicators and error presentation.
- Reuse common UI tokens/components where practical. Preserve EZ FAIR's direct import/review/export workflow and EZ CAD's compact workbench conventions.
- Local Python backend with a browser-based workbench; loopback binding by default. Windows-first. No mandatory cloud account.
- Compact ribbon/actions, project/document navigator, central editable worksheet or evidence preview, contextual properties and exception review, and status/progress area. Adapt layout to actual PPAP tasks without adding irrelevant CAD tools.
- Drag-and-drop templates and evidence; persistent local projects; accessible keyboard navigation, clear selection state and readable dialogs. No placeholder controls advertised as working.
- Qualify screenshots against both existing applications using synthetic projects only. Provide real screenshots of the running prototype rather than mockups presented as implementation.

## Workflow
1. Create a project and drop in a customer workbook or set of forms.
2. Recognize the learned template revision or inspect a new template and propose a mapping.
3. Drop in drawings, routing/travelers, orders, inspection results, material/test reports, prior approved submissions and applicable specifications.
4. Extract facts with provenance; populate matching fields; generate reviewable draft supporting documents where evidence permits.
5. Review grouped exceptions and unresolved requirements, not every already-confirmed repeated field.
6. Validate applicable submission requirements and export in the original customer format, with internal review reports separate.

## Architecture
Python backend, local SQLite project store, immutable original files, private workspace and browser UI. Typed canonical data model for part identity, revisions, characteristics, operations, evidence, measurements and approvals.
- Intake: hashing, file inventory, revision and duplicate detection.
- Template engine: semantic field roles, sheet/cell/range mappings, repeating tables, conditional requirements, protected fields and version fingerprints.
- Evidence engine: extraction, source locations, conflict detection and editable verified facts.
- EZ FAIR adapter: native PDF/OCR, characteristic candidates, tolerances, ballooning and dimensional reports.
- Population engine: deterministic writes, preview, change journal, undo and provenance.
- Export adapters: XLSX/XLSM first; later DOCX, fillable PDF and multi-file packaging.
- Validation: completeness, cross-document consistency, revision checks, required evidence and approvals.
- AI gateway: provider-neutral bounded tools, Perplexity first, deterministic offline operation retained.

## Phase 0 | Foundation (P0)
Build runnable application shell, shared UI styling, project creation, drag-and-drop file inventory, local data boundary, synthetic fixture generator and automated tests.
Exit: run locally on Windows, demonstrate import without copying private data into a repository, verify build artifacts and capture actual synthetic UI screenshots.

## Phase 1 | Workbook completion prototype (P0)
Inspect XLSX/XLSM sheets, merged cells, formulas, named ranges, hidden sheets, validation, protection, links, embedded objects and macro package presence without executing active content.
Build reusable mapping editor and semantic dictionary. Map common part, revision, supplier, submission reason and repeated fields across tabs. Preview changes and export a new file.
Use targeted OOXML edits or qualified Excel-native export as appropriate. Preserve untouched package members, VBA, formatting, formulas, print settings, objects and links. Flag unsupported cases, signatures, protection and recalculation requirements; never silently alter the master.
Exit: synthetic XLSX/XLSM regression fixtures, unchanged untargeted package members and VBA bytes where applicable, real Excel opening without repair, verified formatting, formulas and validation.

## Phase 2 | Evidence and template learning (P0/P1)
Connect the approved EZ FAIR extractor. Add searchable PDFs, optional offline OCR, spreadsheet inputs and document extraction. Retain source references and confidence; allow manual corrections.
Train a handful of authorized template families privately through confirmed mappings rather than requiring model fine-tuning. Save field semantics, repeated tables, conditional requirements and approved corrections; detect changed revisions and propose new mappings for unfamiliar templates.
Exit: demonstrate repeat import, version detection, evidence-linked population and unresolved-field handling. Never invent measurements, certifications, process settings or approval signatures.

## Phase 3 | Perplexity-first AI connectivity (P1)
Provide a documented, authenticated, provider-neutral MCP tool contract and optional API adapters. Verify actual Perplexity corporate connector capabilities, entitlements, authentication, transport and data-handling permissions before claiming live integration. A browser window alone does not grant local file access.
Tools: list_project, inspect_template, list_evidence, propose_mapping, propose_field_updates, preview_changes, apply_approved_changes, calculate_statistics, validate_package, export_package. Use typed schemas, project-scoped access, bounded operations, transaction receipts and audit history. Never permit arbitrary code or filesystem access. Require explicit authorization for remote document access and final approval.
Exit: real authenticated round trip using synthetic data; verify tool results, denied access, conflict handling and provider-independent fallback.

## Phase 4 | Linked PPAP documents (P1)
Generate draft dimensional results, process flow, PFMEA, control plans, PSW and submission checklist using a shared operation/characteristic model. Reuse approved process libraries and prior confirmed answers privately. Support customer-specific document applicability rather than assuming every element is always required. Review risk rankings, controls, frequencies and reaction plans; do not autonomously approve.
Exit: demonstrate that confirmed changes propagate consistently and that missing data is not masked as complete.

## Phase 5 | Statistics and package assembly (P2)
Add validated measurement import, applicable MSA/Gage R&R, capability calculations, material/test evidence, sample tracking and capacity/run-at-rate support. Use deterministic calculations with documented method and assumptions; verify against independent reference datasets. Add DOCX/PDF adapters and multi-document export, checklist and package manifest.
Exit: reproducible results, correct applicability, original-format fidelity and consistent revision identity.

## Phase 6 | Qualification and release (P2)
Run synthetic public regression suite plus separately authorized private qualification. Compare generated submissions against approved historical packages using the original blank template and evidence. Measure field accuracy, completeness, false-fill rate, manual corrections, export fidelity and hands-on preparation time. Distinguish administrative time from actual inspection/testing and waiting for evidence.
Targets (not achieved results): 100% preservation of untouched supported workbook content, zero fabricated evidence, zero unapproved private data in public artifacts, and at least 75% reduction in hands-on administrative preparation for learned templates with complete evidence. Report sample size and failures.
Release gate: real Windows smoke test, workbook qualification, privacy review, reproducible tests, UI parity screenshots, known limitations and owner approval.

## Initial implementation order
1. Shared UI review, data boundary, synthetic fixture and runnable workbench.
2. XLSX/XLSM inventory and deterministic mapping/export.
3. Evidence intake and EZ FAIR adapter.
4. Private template learning and exception review.
5. Perplexity MCP integration and provider fallback.
6. Linked supporting documents, calculations and package qualification.

Do not expand scope into a general enterprise quality platform before the supplier completion workflow is demonstrably useful.
