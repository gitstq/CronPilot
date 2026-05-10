# Contributing to CronPilot

Thank you for your interest in contributing to CronPilot! 🎉

## Development Setup

1. **Fork** the repository
2. **Clone** your fork locally
3. **Set up** the development environment:

```bash
# No external dependencies needed! Just Python 3.9+
python3 -m venv venv
source venv/bin/activate  # Linux/Mac
# or: venv\Scripts\activate  # Windows

# Run tests
python3 -m pytest tests/ -v

# Run CLI in development mode
PYTHONPATH=src python3 cronpilot.py --help
```

## Project Structure

```
cronpilot/
├── cronpilot.py          # Main entry point
├── src/
│   ├── cli.py            # CLI argument parsing & command handlers
│   ├── cron_parser.py    # Cron expression parser & scheduler
│   ├── database.py       # SQLite database layer
│   ├── executor.py       # Job execution engine
│   ├── ai_engine.py      # Natural language to cron converter
│   ├── notifier.py       # Multi-channel notification system
│   ├── tui_dashboard.py  # Terminal UI dashboard
│   └── utils.py          # Terminal output utilities
├── tests/
│   ├── test_cron_parser.py
│   ├── test_ai_engine.py
│   └── test_database.py
├── pyproject.toml
├── LICENSE
└── README.md
```

## Coding Standards

- **Python 3.9+** compatibility required
- **Zero external dependencies** - use only Python standard library
- Follow PEP 8 style guidelines
- Add docstrings to all public functions and classes
- Write tests for new features

## Commit Messages

Follow the [Conventional Commits](https://www.conventionalcommits.org/) specification:

- `feat:` New features
- `fix:` Bug fixes
- `docs:` Documentation updates
- `refactor:` Code refactoring
- `test:` Test additions/updates
- `chore:` Maintenance tasks

## Pull Request Process

1. Create a feature branch from `main`
2. Write tests for your changes
3. Ensure all tests pass: `python3 -m pytest tests/ -v`
4. Update documentation if needed
5. Submit a PR with a clear description

## Reporting Issues

Please use GitHub Issues to report bugs or request features. Include:
- OS and Python version
- Steps to reproduce
- Expected vs actual behavior
- Error messages or logs

## License

By contributing, you agree that your contributions will be licensed under the MIT License.
