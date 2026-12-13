---
name: coding_and_workspace
description: Scaffold projects, edit code, run terminal commands/tests, execute Python, and commit Git changes.
triggers:
  - scaffold
  - create a fastapi
  - create a react
  - write tests
  - test it
  - run tests
  - commit and push
  - git commit
  - open in vscode
  - compute and copy
  - adb
  - adb devices
tools:
  - scaffold_project
  - apply_code_patch
  - run_terminal_command
  - execute_python_code
  - open_project_in_editor
  - git_quick_action
escalate: true
---

1. When creating a new project (`fastapi`, `react_vite`, `python_cli`), call `scaffold_project(template_type=..., project_name=..., target_dir=...)` first.
2. When modifying existing files, inspect/read the target snippet and apply surgical edits with `apply_code_patch`.
3. After writing or editing code, verify it by running tests or checks via `run_terminal_command` (or `execute_python_code` for quick calculations/scripts) before reporting success.
4. Only run `git_quick_action(action="commit_all"|"push", ...)` when the user explicitly asks to commit or push.
5. If the user asks to open the project afterward, call `open_project_in_editor(directory_path=..., editor="code")`.
