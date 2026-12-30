# Project workflow

- Work directly on `main` in its existing checkout. Check the branch before editing. If this session opens in another worktree, locate `main` with `git worktree list` and work there. Branch only if strictly necessary and explain why.
- Keep [PRD.md](PRD.md) current during discussions and implementation. Record the source of requirements, separate proposals from decisions and flag unknowns. Do not open the timed challenge unless explicitly instructed.
- For each feature discussed, copy [the template](specs/TEMPLATE.md) to `specs/<feature-slug>/README.md` and link it from the PRD. Reuse that folder as the feature evolves. Keep behavior, acceptance criteria, decisions and verification results current.
- Review [system.excalidraw](system.excalidraw) alongside each change. Update editable elements for confirmed changes to boundaries, components and flows. Keep speculative architecture out of the diagram.
- Before committing, check links, validate edited diagram JSON and review the staged diff. Make small, focused local commits with clear, concise messages as work progresses, keeping related documentation in sync with the change.
- Check Git status before and after work. Stage only intended paths, preserve unrelated user changes and leave the branch clean of your own uncommitted work. Push only when requested.
- Use only the configured Git author. Never add co-author attribution or Co-authored-by trailers to commits. Before pushing, check outgoing commits for co-author trailers and flag any found without rewriting history.

## Who makes changes

- Codex owns frontend changes, function and file documentation, the PRD, specs, diagrams, supporting project files and focused local commits with descriptive messages.
- The project owner writes backend code and corrections, including functional changes to APIs, business logic and database behavior. Before the owner edits, identify the files and functions, explain the change, and provide exact edits, commands and expected results. Review the owner's diff and run verification when asked. Apply backend code changes only when the owner explicitly delegates them for that task.
- Codex owns automated tests, including backend, frontend, integration and end-to-end tests. Write, maintain and run tests and fixtures, and report any backend defects with exact correction steps.
- Codex may add descriptions to backend files and functions without changing behavior. Commit the owner's completed changes when handed back for review and commit. Preserve unrelated work.

## Small, runnable steps

- Build the smallest useful behavior first. Keep each step independently runnable and easy to review. A step may take several small commits.
- Limit each commit to 50 lines of code, including test code. Count added and removed code lines. Exclude blank lines, comments and descriptive documentation. Check the staged diff and split larger changes without sacrificing tests or readability.
- With every commit, check the editable system diagram against the change and keep it current. For every plan change, feature change or addition, update the PRD, affected specs and system diagram together. Mark proposals clearly and distinguish planned behavior from implemented behavior. Refresh affected workflow previews too.
- Run the step yourself. Provide the exact commands to run and test it, sample input, expected results, what passed and any limitations. Walk through the backend changes function by function, including how data moves, why each piece exists, failure paths and the tests. Keep frontend explanations brief unless requested.
- Stop after each runnable step. Wait for the project owner to run it and explicitly confirm before starting the next step. Fix issues within the current step and repeat verification.

## Function documentation and tests

- Document every authored function at its definition, including helpers, handlers and callbacks. Use `@main` for a primary operation or `@helper` for supporting work. Name the operation a helper supports.
- Describe purpose, each input and its meaning, context or external data read, output and its meaning, side effects and failure behavior. Explicitly identify no inputs or no return value where applicable. Use the language’s documentation format.
- Write relevant unit tests alongside each new or changed function in the same change. Cover normal behavior, edge cases, boundaries, invalid or missing inputs and failures as applicable. Verify helper behavior too. Run the tests before committing and record results in the feature spec. Never report unrun tests as passing.
