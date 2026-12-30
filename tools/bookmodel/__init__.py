"""bookmodel — typed models + validators for the gamebook data formats.

Evidence tiers and vocabularies live in engine_vocab.py; per-format parsers in
campaign.py (manifest), lvl.py (user-built levels), enc.py (encounter DSL).
The CLI runner is tools/validate_book.py. Unknowns are tolerated with warnings —
the model only hard-errors on loader-observed behavior (see docs/open-questions.md).
"""
