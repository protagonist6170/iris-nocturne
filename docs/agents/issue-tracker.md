# Issue tracker

Track work in https://github.com/protagonist6170/iris-nocturne/issues.

Run `gh` from the repository root. Before filing the first issue in a session,
verify that `gh repo view --json nameWithOwner --jq .nameWithOwner` returns
`protagonist6170/iris-nocturne`.

- To publish a ticket, use `gh issue create --title "..." --body-file <path>`.
- To fetch a ticket, use `gh issue view <number> --json title,body,labels,comments`.
- To find work by triage state, use `gh issue list --label <label>`.
- To change triage state, use `gh issue edit` with `--add-label` and `--remove-label`.
- Use GitHub sub-issues for parent and child tickets and native issue dependencies
  for blockers. A ticket is unblocked when all its blockers are closed.
- When closing a ticket, post the resolution with `gh issue comment` before
  running `gh issue close`.

**PRs as a request surface: no.**
