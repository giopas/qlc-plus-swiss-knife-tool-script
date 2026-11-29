### Added: resize the stage and refit what is on it

- **Stage & Meshes, tab Stage.** When the size changes, the meshes and fixtures can *squeeze or stretch with it* (each keeps its share of the room on every side: one against a wall stays against it, one in the middle stays in the middle, a light under the ceiling stays under the new ceiling), *keep their distance from the centre*, or *keep their distance from the left and back edges* (as before). Sizes never change. The choice is remembered. Fixtures now follow the stage too, not only the meshes.
- **Off the stage.** What reaches past the stage is drawn in red beside it (the views grow to show it) and listed in a card that says which side it is past. *Select them*, *Bring all inside* (the shortest way back; too high is lowered, never below the floor) and *Delete these meshes*.
- **Delete meshes.** A *Delete* button for one mesh, *Delete N mesh(es)* for several, and the Delete key. Fixtures are never removed here; Undo brings the meshes back.
- Tests: `tests/test_stage_refit_3240.py` (6). Wiki *Stage and Meshes*: *Resize the stage* and *What no longer fits*. 36 new screen strings in the seven languages.

---

Downloads for macOS, Windows and Linux, the Claude Desktop file (.mcpb) and the checksums are below. The whole history is in the [CHANGELOG](https://github.com/giopas/qlc-plus-swiss-knife-tool-script/blob/main/CHANGELOG.md).
