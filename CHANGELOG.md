# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### To Be Added
- Complete Electron frontend JavaScript
- Recipe library integration
- PDF export functionality
- Bulk unit generation
- Template customization UI

## [0.8.0] - 2026-01-29

### Added
- Complete Python backend with Flask REST API
- SQLite database with tracking and caching
- training.gov.au web scraper for UOC data
- AI-powered content generator for teaching materials
- Word document builder with institutional branding
- Comprehensive test suite (`test_backend.py`)
- Electron desktop application shell
- Complete UI design (HTML/CSS)
- GitHub-ready repository structure

### Backend Modules
- `database.py` - SQLite wrapper (300 lines)
- `scraper.py` - UOC data fetcher (250 lines)
- `generator.py` - Content generation (400 lines)
- `document_builder.py` - Document creation (400 lines)
- `app.py` - Flask REST API (300 lines)

### Features
- Automatic UOC fetching from training.gov.au
- Generation of 15+ professional teaching documents
- Customizable delivery contexts and modes
- Local caching system (30-day expiry)
- Complete unit package generation
- North Metro TAFE branding

### Documentation
- README.md with setup instructions
- CONTRIBUTING.md for developers
- Test suite with 6 comprehensive tests
- GitHub Actions workflow for CI

## Project Status

**Backend**: 100% Complete (1,650+ lines)
**Frontend UI**: 100% Complete (HTML/CSS)
**Frontend JS**: 0% Complete (needs implementation)
**Overall**: ~80% Complete

## Version History

### Version Numbering
- Major version (1.x.x) - Breaking changes
- Minor version (x.1.x) - New features
- Patch version (x.x.1) - Bug fixes

### Milestones
- v0.8.0 - Initial release with complete backend
- v0.9.0 - Complete frontend implementation (planned)
- v1.0.0 - First stable release (planned)

## Notes

This is a beta release. The backend is fully functional and tested, but the Electron frontend JavaScript needs completion for the full desktop application experience.

Current functionality:
- ✅ Generate units via Python scripts
- ✅ REST API for integration
- ⏳ Desktop UI (needs JavaScript)

## Links

- Repository: https://github.com/yourusername/nmt-unit-generator
- Issues: https://github.com/yourusername/nmt-unit-generator/issues
- Documentation: See README.md

---

**For details on contributing, see [CONTRIBUTING.md](CONTRIBUTING.md)**
