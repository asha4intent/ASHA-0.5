# core

`core.md` is Trunk 1 (business logic, §1–§11), plus the front matter, §12–§13, profiles and validation rules.

Each trunk sits in it as a slot, `<!-- asha:slot id=<trunk> -->`, filled by `tools/compose.py compose`.

The first-pass checks are data, in the asha-checks blocks of the core and each trunk. See Depth and scores in the template.

Edit `core.md`, then rebuild:

```
python3 tools/compose.py compose core/core.md trunks -o ASHA_intent.md
python3 tools/compose.py verify ASHA_intent.md
```
