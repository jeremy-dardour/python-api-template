---
name: close-session
description: Record completed project work and verification when the user asks to close or log a working session.
---

# Close the session

1. Review the current diff, relevant commits or pull request, and the checks that ran. Update the README if the session
   changed how contributors install, run, or verify the template. Put durable conventions in the relevant standard and
   architectural decisions in an ADR.
2. Create an entry in [docs/sessions](../../../docs/sessions/). Use `YYYY-MM-DD-NN-slug.md` and the next sequence number
   for that date. Record the outcome, verification results and blockers, and any remaining work. Link to the PR, ADRs,
   and standards that hold the details. Keep credentials, personal information, and draft material out of the entry.
   Keep past entries as written.
3. Report the entry and any remaining work. Commit only when the user has asked for a commit, following the [commit
   format](../../../docs/standards/commit-format.md).
