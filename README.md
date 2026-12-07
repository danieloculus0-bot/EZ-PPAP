# EZ-PPAP

Supplier-side PPAP completion workbench. Development prototype, not a qualified submission system.

## Run

    python -m venv .venv
    .venv\Scripts\python -m pip install -r requirements.txt
    .venv\Scripts\python -m tools.make_demo
    .venv\Scripts\python -m ezppap.app

Open http://127.0.0.1:8770. Import the generated synthetic workbook from the path printed by the demo tool. Select candidate mappings, verify target cells, save the profile, enter sourced facts, then export a review-required workbook.

The UI uses the existing EZ FAIR palette and a compact CAD-style workbench layout. Recognition is strict structural fingerprint matching plus generic label heuristics. Learned mappings are stored outside the checkout in the local user profile; revised layouts require review. The exporter edits targeted worksheet XML, preserving all other ZIP member payloads. Real Excel opening, macro-bearing fixtures and signature handling require further qualification.

Evidence intake currently registers hashes and names only; no extraction or AI connectivity is implemented. Projects are in memory; profiles persist. No customer data belongs in this repository, including derived mappings or screenshots.

Run python -m pytest -q. See ROADMAP.md and CLAUDE.md for implementation priorities.
