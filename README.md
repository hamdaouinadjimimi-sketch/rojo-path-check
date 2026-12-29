# Rojo Path Check

Find missing files and local dependencies before sharing a Roblox project. A mapping like `../../shared` can work on your machine while pointing outside the folder you send to a teammate.

Requires Python 3.10 or newer. No packages, network access, Studio or Rojo installation required.

## Try it

From this repository, run

    python check.py examples/demo/default.project.json
    python -m unittest -v

The demo should report one mapping and zero issues. To check a game elsewhere, pass its project file.

    python check.py "../my-game/default.project.json" --json

For a monorepo, choose the directory that other developers will clone.

    python check.py "../workspace/game/default.project.json" --root "../workspace"

The checker resolves explicit `$path` entries relative to the project file. See the [Rojo project format](https://rojo.space/docs/v7/project-format/). The optional Claude Code skill in this checkout is available as `/check-rojo-paths`.

| Status | What to check |
| --- | --- |
| ok | The target exists inside the boundary. |
| missing | Check the spelling and whether the file was generated. |
| outside | The resolved target falls outside the selected folder. Check the dependency or monorepo root. |
| absolute | Use a path relative to the project file. |
| invalid | Supply a nonempty path string. |
| optional-missing | An optional mapping is absent. This is informational. |

Exit codes are 0 for no issues, 1 for mapping issues and 2 for input errors. JSON results go to stdout and input errors go to stderr.

## Scope

This checks the local filesystem. It does not check Git tracking, ignored files, nested project contents, Luau imports, asset permissions or full Rojo schema validity. File name case follows the host filesystem. Backslashes are treated as separators. Reports include paths, so review them before posting.

## Contributing

Include a minimal project tree and a regression test with fixes. Keep private game files out of examples.

Released under the [MIT License](LICENSE).
