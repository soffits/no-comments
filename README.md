# no-comments

A GitHub Action that fails when the tracked code of a repository has comments. It reads each file with
[ast-grep](https://ast-grep.github.io/) (tree-sitter), so a `#` or `//` inside a string is never a comment.

```yaml
- uses: actions/checkout@v7
- uses: soffits/no-comments@v1
```

Python, JavaScript and TypeScript, shell, CSS, HTML (Svelte and Astro markup included) and YAML.

Allowed: Python docstrings, `/** */` doc comments, shebangs, `# /// script` blocks, the directives tools
read (`noqa`, `type:`, `shellcheck`, `@ts-*`, `eslint`, `svelte-ignore` and the like), licence headers,
and a comment that starts with `why:`, for the rare case the code cannot say it.

Files marked `linguist-generated` or `linguist-vendored` in `.gitattributes` are skipped, as are `dist/`,
`vendor/`, `node_modules/` and `third_party/`. Astro frontmatter is not read.

Locally, from a clone: `AST_GREP='uvx --from ast-grep-cli ast-grep' python3 check.py <repository>`.

MIT.
