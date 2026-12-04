## What the project is
Code - OSS is the open-source repository where Microsoft and the community develop Visual Studio Code. It is a lightweight, extensible code editor covering editing, navigation, lightweight debugging, and integration with existing tools. It also includes the built-in extensions in `extensions/` (language grammars, snippets, and `*-language-features` extensions).

## In scope (issues it fixes or accepts)
- Reproducible bugs in the editor, workbench, and built-in features, including built-in language extensions, that persist with all extensions disabled.
- Feature requests that fit the product direction of a lightweight, extensible editor. The team must also be able to afford to build and maintain them, and ideally they align with the roadmap. Requests with 20+ upvotes can move to the Backlog.
- Improvements to implementation or architecture (`debt`), polish of existing features, and performance problems.
- Important problems such as data loss, extension breakage, critical security or performance issues, and UI problems that make a feature unusable.

## Out of scope (issues it declines or redirects)
- Usage questions: redirected to Stack Overflow (`visual-studio-code` tag). Extension development questions and ideas go to vscode-discussions.
- Problems caused by an installed extension: file them in that extension's repo.
- Features better implemented as an extension (`extension-candidate`).
- Features that don't match the product direction, such as turning VS Code into a web browser platform, or that are too costly to maintain (`out-of-scope`).
- Behavior that is working as designed.
- Bugs in upstream components such as Electron or Chromium, which are tracked upstream.
- Bugs whose fix risks regressions that outweigh the benefit (`wont-fix`).
- Issues for components that live in other repositories (see the Related Projects list, e.g. the node and mono debug adapters).
- Off-topic or invalid reports unrelated to the project's goals.
