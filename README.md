err-cards-tester
================

*This is a plugin for [errbot](https://errbot.io/)
to test the Errbot cards feature and card templates.*

Here is an example screenshot under Slack. Other backends that support cards would look similar.

![Slack](slack.png)


Installation
------------

### Using Errbot's `!repos install`

Execute `!repos install errbotio/err-cards-tester`.

### Using `pip` (entry point package)

```bash
pip install git+https://github.com/errbotio/err-cards-tester.git
```

Errbot will automatically discover the plugin via the `errbot.plugins` entry point.


Usage
-----

Execute `!help CardsTests` to get an overview of available commands.

### Examples

```text
!cards
```

`!cards` renders a set of cards exercising all card options (body, title, thumbnail, link, image, summary, fields, and colors).


Testing & Development
---------------------

Requires Python 3.12 or newer.

1. Create a virtual environment and install the plugin with development dependencies:

   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   pip install ".[dev]"
   ```

2. Run the test suite:

   ```bash
   pytest -v
   ```

3. Run linting, import sorting, and formatting checks (or install the git pre-commit hook):

   ```bash
   ruff check .
   ruff format --check .
   ```

   To run checks automatically before every commit:

   ```bash
   pre-commit install
   pre-commit run --all-files
   ```
