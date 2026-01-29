# Contributing to NMT Unit Generator

Thank you for your interest in contributing to the North Metro TAFE Unit Generator!

## Getting Started

1. Fork the repository
2. Clone your fork: `git clone https://github.com/yourusername/nmt-unit-generator.git`
3. Create a branch: `git checkout -b feature/your-feature-name`
4. Make your changes
5. Test thoroughly: `python test_backend.py`
6. Commit: `git commit -m "Add: your feature description"`
7. Push: `git push origin feature/your-feature-name`
8. Open a Pull Request

## Development Setup

```bash
# Install dependencies
pip install -r requirements.txt

# Run tests
python test_backend.py

# Start backend server
cd python_backend
python app.py
```

## Code Standards

### Python
- Follow PEP 8 style guide
- Use type hints where appropriate
- Add docstrings to all functions/classes
- Keep functions focused and under 50 lines

### Testing
- All new features must include tests
- Existing tests must pass
- Aim for >80% code coverage

### Commits
- Use clear, descriptive commit messages
- Prefix commits: `Add:`, `Fix:`, `Update:`, `Remove:`
- Reference issues: `Fix: database connection issue (#123)`

## Areas for Contribution

### High Priority
- [ ] Complete Electron frontend JavaScript (app.js)
- [ ] Add unit tests with pytest
- [ ] Improve error handling
- [ ] Add logging throughout

### Medium Priority
- [ ] Recipe library integration
- [ ] PDF export functionality
- [ ] Bulk unit generation
- [ ] Template customization

### Documentation
- [ ] API documentation
- [ ] Code examples
- [ ] Video tutorials
- [ ] FAQ section

## Bug Reports

When reporting bugs, please include:
- Python version
- Operating system
- Steps to reproduce
- Expected vs actual behavior
- Relevant error messages
- Output from `python test_backend.py`

## Feature Requests

We welcome feature suggestions! Please:
- Check existing issues first
- Describe the use case
- Explain the expected benefit
- Provide examples if possible

## Pull Request Process

1. Update README.md with any new dependencies or steps
2. Update documentation for any changed functionality
3. Ensure all tests pass
4. Request review from maintainers
5. Address any feedback
6. Squash commits if requested

## Code Review

All submissions require review. We look for:
- Code quality and readability
- Test coverage
- Documentation
- Backwards compatibility
- Performance impact

## Questions?

- Open an issue with the `question` label
- Email: [contact info]
- Check existing documentation first

## License

By contributing, you agree that your contributions will be licensed under the MIT License.

Thank you for helping improve the NMT Unit Generator! 🎓
