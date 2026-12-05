# Tutorial

Install uv once:

```bash
pip install uv
```

Then run these commands from `tutorial/`.

```bash
make preview
```

Open <http://localhost:4200>. The preview rebuilds when you edit a lesson.
Press **Ctrl+C** in the terminal to stop it.

Other commands:

- `make up`: same as `make preview`.
- `make setup`: sync dependencies with uv.
- `make build`: render all lessons into `docs/`.
- `make test`: render all lessons and test the tutorial examples and item endpoints.
- `make clean`: remove generated pages and the Quarto cache.

The test command uses the repository's development environment, managed by uv.
