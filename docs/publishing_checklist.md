# Publishing checklist

## Verified locally

- [x] Audited Git-visible paths, removed project caches and macOS metadata, and excluded environment files, virtual environments, datasets, logs, database exports and credential backups. The row-level legacy fixture and report remain private local artifacts.
- [x] Checked publication candidates for the runtime password, common key signatures, machine-specific home paths, email addresses and matches against source customer names, IDs and contact fields. These checks are scoped to the current files.
- [x] Verified both dataset licenses using Kaggle's dataset API. The Indian dataset is attributed to Jatin Khandelwal (CC0 Public Domain). The historical Brazilian dataset is attributed to Olist (CC BY-NC-SA 4.0). Source CSV files are excluded.
- [x] Ran the complete suite on the existing instance and on a fresh local MySQL instance provisioned from a clean copy and a new virtual environment. Both passed 160/160 tests, including 40 aggregate SQL benchmark comparisons. KaggleHub used its existing dataset cache during the clean setup test.
- [x] Inspected live reader grants. The account has global USAGE and 16 individual view-level SELECT grants. Validated DROP, TRUNCATE, ALTER, DELETE and UPDATE examples directly with the parser, without sending those statements to MySQL.
- [x] Reviewed Git status. This workspace began without Git metadata. A local main branch was initialized with no commits, staged files or remote.

## Owner review before publishing

- [x] Reviewed six demonstration screenshots, cropped personal details from the terminal capture, and verified the README image paths.
- [x] Finalized the approved MIT license for original project code with the copyright notice for Aary Shivalkar (2026). Dataset licenses apply separately.
- [ ] Review the exact file list with `git status --short --untracked-files=all`. After staging the intended files, inspect `git diff --cached --stat` and `git diff --cached`, including any newly added images separately.
- [ ] Approve the repository destination, visibility and first publication.
