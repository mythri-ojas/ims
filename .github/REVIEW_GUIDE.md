# Code review guide — OjasIMS

## Branching

1. Create a feature branch from `main` (example: `feature/enquiry-filters`, `fix/login-redirect`).
2. Open a pull request into `main`.
3. Request review before merge. Do not push unfinished secrets or `.env` files.

## Reviewer checklist

- [ ] Change matches the PR summary and is scoped appropriately
- [ ] Business rules respected (roles, Director-only cancellation, receipt/`MOT` sequencing when finance lands)
- [ ] Validation and permissions covered for new forms/views
- [ ] Migrations are safe and reversible where practical
- [ ] Tests added/updated for behaviour changes
- [ ] No hardcoded secrets; settings stay environment-driven
- [ ] Templates/UI remain consistent with the shared Bootstrap layout

## Author checklist

- [ ] PR template filled out
- [ ] Self-review of the diff completed
- [ ] Linked issue / task noted (if any)
- [ ] Screenshots for UI changes (optional but helpful)

## Enabling required reviews on GitHub

Repo admin settings → **Settings → Branches → Add branch protection rule** for `main`:

1. Require a pull request before merging
2. Require approvals: **1** (increase when the team grows)
3. Require review from Code Owners (after `CODEOWNERS` usernames are real)
4. Dismiss stale reviews when new commits are pushed
5. Do not allow force pushes / deletions on `main`

## Updating CODEOWNERS

Edit `.github/CODEOWNERS` and replace `@REPLACE_WITH_GITHUB_USERNAME` with real handles or `@org/team` names. Owners must have write access to this repository.
