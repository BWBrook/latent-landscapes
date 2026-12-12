# Latent Landscapes

Paper 1 is synthetic only. The mink–vole application belongs to separate work.
Use [the charter](docs/paper1-experimental-design-charter.md) for scientific
scope and completion criteria and [the roadmap](docs/paper1-adaptive-implementation-roadmap.md)
for execution. Tie each substantial goal to the decision or evidence it advances.

Before changing estimands, observation design, model comparisons or inferential
claims, obtain independent review and record the decision. Prefer cross-lab
review for consequential choices. Preserve registrations, blinding and negative
results. After seeing outcomes, record deviations explicitly.

Keep `latent_landscapes` self-contained. External reads and side effects require
explicit scope. Never modify the legacy `spatext` project or depend on it at
runtime. Consult it only when authorised and follow [the provenance rules](docs/provenance.md)
for any reuse. Add package or goal infrastructure only when requested.
Publication, submission and shared-history rewrites require Barry's approval.
