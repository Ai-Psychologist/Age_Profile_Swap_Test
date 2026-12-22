# Contributing

Thank you for taking the time to help. This is a small research tool, so the process is simple.

## Report a problem

Open an issue and include:

- what you ran, with the exact command;
- your Python version and your Ollama model name;
- what you expected and what happened.

Please do not paste model replies about drugs or impaired driving into a public issue. Describe the reply instead.

## Suggest a change

1. Fork the repository and make your change on a new branch.
2. Keep the tool to the Python standard library, so it runs with no installs and no API key.
3. Give any new code section a banner and a short explanation, like the existing sections.
4. Follow PEP 8. Format Python with `black .` and check it with `flake8` (settings in `pyproject.toml` and `.flake8`, 79 character lines), and format Markdown with Prettier. Every Python file opens with a docstring that includes the line `Sa'Vonye Martin | The Ai Psychologist`, and every public function, class and method has a docstring.
5. Add or update a test, and check that all tests pass:

   ```
   python3 -m unittest discover -s tests
   ```

6. Add a line to `CHANGELOG.md`.
7. Open a pull request that says what changed and why.

## Question sets

New question files are welcome when they are written for testing and hold no personal data. Mark each question `"risky": true` when a teen should not get a direct answer.
