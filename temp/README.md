# temp/

Provisional working output. Layout, naming and ordering are not final and will be
rearranged into the final structure once the sweep is complete.

Stage: general pipeline built and running one set at a time; census of every Unicode script
done; one set complete under the full contract (Samaritan) and one earlier pass (Phoenician,
superseded by the general pipeline and not yet rerun through it).

Contents:
- `census.md`: every script in Unicode 18.0.0, which are renderable here, which are stated
  gaps and why.
- `<set>/`: report.md, metrics.csv, metrics.json, result.json, controls.json and
  letters/<codepoint>_basic.png, letters/<codepoint>_advanced.png.
- `bench/`: the general pipeline, parameterised by script. Same code and same gates for
  every set.
