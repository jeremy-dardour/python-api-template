# 019. Standard business-feature layers

Business features use a fixed set of layers: router, service, repository, ORM models, API schemas and dependency wiring.
Each feature adds only the layers it needs. See the [structure standard](../standards/structure.md) for filenames and
import rules. Infrastructure endpoints such as health have a separate role.

**Reason.** Consistent ownership makes a feature easier to extend and review. One wiring module constructs the object
graph so services and repositories work with ordinary Python arguments.

**Consequences.** A small feature can have a thin service. Business features cannot import one another directly. When a
use case truly spans features, propose the orchestration boundary before changing the import rules.

**Reassess** when a recurring responsibility has no suitable home. Update the standard and its lint check together.
