# Project workflow

- Keep [PRD.md](PRD.md) current during discussions and implementation. Record the source of requirements, separate proposals from decisions and flag unknowns. Do not open the timed challenge unless explicitly instructed.
- For each feature discussed, copy [the template](specs/TEMPLATE.md) to `specs/<feature-slug>/README.md` and link it from the PRD. Reuse that folder as the feature evolves. Keep behavior, acceptance criteria, decisions and verification results current.
- Review [system.excalidraw](system.excalidraw) alongside each change. Update editable elements for confirmed changes to boundaries, components and flows. Keep speculative architecture out of the diagram.
- Before committing, check links, validate edited diagram JSON and review the staged diff. Make small, focused local commits with clear, concise messages as work progresses, keeping related documentation in sync with the change.
- Check Git status before and after work. Stage only intended paths, preserve unrelated user changes and leave the branch clean of your own uncommitted work. Push only when requested.
- Use only the configured Git author. Never add co-author attribution or Co-authored-by trailers to commits. Before pushing, check outgoing commits for co-author trailers and flag any found without rewriting history.
