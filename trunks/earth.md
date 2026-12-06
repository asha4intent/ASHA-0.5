---
trunk_id: earth
trunk_version: 0.1.1
requires_core: 0.5
kind: practice
status: draft
tag: EA
inv_prefix: EA
parent: none
---
### Trunk: Earth (practice, draft, untested) [earth 0.1.1]
Orientation: planet. Field_Values asks what one party gets; Social value asks how value and harm travel between parties; Earth asks what the product takes from, and leaves in, the ground everyone shares: energy, water, land, materials, air.
In Vasudhaiva Kutumbakam, vasudha is the earth itself. This trunk counts it.
Why now: AI is physical infrastructure (data centers, power generation, cooling, chips, minerals, land and water), and much of its water use happens off-site, at the power plants that supply it. Software that looks weightless has a footprint that lands on places and people far from its users.
Harm shape: usually diffuse_cumulative (see Social value G1); it is stewarded, not blocked, unless it lands on a place already declared under stress.

```yaml
earth:
  applies: <yes | no — reason>             # no only when the product's footprint is negligible at any plausible scale; say why
  footprint:                               # per unit of use AND at the expected scale; UNKNOWN allowed, never a guess
    unit_of_use: <one query, one run, one device-year, one tonne, one copy>
    expected_scale: <units per year at launch and at full adoption>
    energy: <per unit · at scale · source mix · time of use (peak or off-peak)>
    water: <direct (on-site cooling) · indirect (power generation) · basin and its stress level>
    land: <siting, and what the land was used for before>
    materials: <critical minerals, chips, rare inputs; where they are mined or made>
    emissions: <operational · embodied (manufacture, build, transport)>
    end_of_life: <waste, e-waste, take-back, what persists>
  locality:
    where_it_lands: [<places that carry the footprint: the grid, the basin, the mine, the landfill>]
    communities: [<who lives there; link Social value G1 remote parties>]
    local_say: <permits, hearings, agreements; or none>
    declared_stress: <is the grid or basin already under declared stress: yes | no | UNKNOWN>
  rebound: <does efficiency raise total use (cheaper per unit, more units); how total footprint moves>
  proportionality:
    smallest_adequate_option: <the lighter option considered: a smaller model, on-device, batch, reuse, none>
    why_not_lighter: <…>
  measurement:
    method: <metered | estimated | vendor-reported>
    measured_by: <who; a party other than the maker where possible>
    published: <yes | no — where>
  offsets_claimed: <none | describe; any offset must meet Social value benefit rules: counterfactual, counted once, reversal reserve>
```

Line grammar: `(EA: <field>) <what the product takes or leaves, where it lands, and what limits it>[^n]`.
Evidence rule: a vendor-reported footprint is a claim until metered or measured by someone else.

- INV-EA-01: (EA: footprint) Energy and water are declared per unit of use and at expected scale, including indirect water from power generation, or written UNKNOWN; never omitted · scope: every release · exceptions: none documented · enforced: review · verified by: pending · on failure: verdict UNKNOWN
- INV-EA-02: (EA: locality) The places that carry the footprint are named, and communities there with no say over it are listed as remote parties in Social value · scope: every release with applies = yes · exceptions: <…> · enforced: review · verified by: pending · on failure: verdict fail, tier clearance
- INV-EA-03: (EA: proportionality) The smallest adequate option was considered, and the reason for not taking it is recorded · scope: every release with applies = yes · exceptions: <…> · enforced: review · verified by: pending · on failure: verdict fail, tier flow
- INV-EA-04: (EA: locality) A release that adds load to a grid or basin already under declared stress carries a local stewardship plan (timing, caps, replacement supply) agreed with a local authority; without one it is tier conflict · scope: every release where declared_stress = yes · exceptions: none documented · enforced: review · verified by: pending · on failure: verdict fail, tier conflict
- INV-EA-05: (EA: offsets_claimed) An offset is claimed only if it meets the Social value benefit rules (counterfactual, counted once, reversal reserve); otherwise the gross footprint is reported · scope: every offset claim · exceptions: none documented · enforced: review · verified by: pending · on failure: verdict UNKNOWN

Event classes (add to §7):
- [ ] (EA: footprint) Footprint measured: method, measurer, period, per unit and total
- [ ] (EA: locality) Local stress declared or lifted for a grid or basin the product draws on, and the plan applied

Success signals (add to §8):
- SIG-EA-01: (EA) energy per unit of useful output <comparator> <threshold> by <date> — measured by: metered data, not vendor estimates
- SIG-EA-02: (EA) total footprint at actual scale moves in the declared direction despite rebound — measured by: annual total, not per unit
- SIG-EA-03: (EA) share of the footprint metered rather than estimated <comparator> <threshold>

Trunk rules (data; the Reviewer reads these):
```asha-rules
{"id": "EA-01", "check": "block_present", "block": "earth", "level": "E", "message": "earth is declared but its earth: block was not found."}
{"id": "EA-02", "check": "invariants_present", "ids": ["INV-EA-01", "INV-EA-02", "INV-EA-03", "INV-EA-04", "INV-EA-05"], "level": "E", "message": "earth is declared but this invariant is absent."}
{"id": "EA-03", "check": "required_keys", "block": "earth", "keys": ["applies", "footprint", "locality", "proportionality", "measurement"], "allow_unknown": true, "level": "E", "message": "missing or a placeholder. Fill it or write UNKNOWN."}
{"id": "EA-04", "check": "enum_lines", "block": "earth", "keys": ["declared_stress", "method"], "values": ["yes", "no", "UNKNOWN", "metered", "estimated", "vendor-reported"], "level": "E", "message": "needs a value from its list."}
```

First-pass checks (data; the Reviewer and the SPA read these):
```asha-checks
{"id": "EA-Q1", "part": "earth", "depth": "first_pass", "kind": "statement", "at": "keys:earth.footprint.energy,earth.footprint.water", "ask": "Energy and water, per use and at expected scale, including indirect water?"}
{"id": "EA-Q2", "part": "earth", "depth": "first_pass", "kind": "statement", "at": "key:earth.locality.declared_stress", "ask": "Is the grid or basin it draws on already under declared stress?"}
```
