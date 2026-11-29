# Names of Egypt — Instructions for Future Sessions

These project rules supplement the global coding, security, testing, and Git instructions.

1. Read `HANDOFF.md` and `README.md` before making changes.
2. Treat `HANDOFF.md` as a living project record. Update it in the same commit as every material
   code, design, behavior, dependency, test, deployment, or marketing-asset change.
3. Do not mark work complete when the handoff no longer describes the current project.
4. The owner requires every completed change to be committed and pushed to `origin/main`.
5. Preserve unrelated user files. In particular, do not add, delete, or modify the untracked
   `الاسماء المستخدمة في الدعاية/` directory without an explicit request.
6. Keep portrait style independent from decoration-frame style; never force one from the other.
7. Describe Coptic and hieroglyphic output as phonetic approximation, not official translation.
8. Run the `?test=1` browser self-test and relevant export/UI checks for behavior changes.
9. Before committing, run `git diff --check`, inspect `git status`, and check for secrets or personal
   data. Stage only files belonging to the requested change.
10. Keep the UI understandable for non-technical Arabic and English users.

GitHub also runs `.github/workflows/handoff-check.yml` to detect project changes that do not update
`HANDOFF.md`.
