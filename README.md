# North Metro TAFE Unit Generator

![Python](https://img.shields.io/badge/python-3.8+-blue.svg)
![License](https://img.shields.io/badge/license-MIT-green.svg)
![Status](https://img.shields.io/badge/status-beta-yellow.svg)

Automatically generate complete teaching unit packages from Units of Competency (UOC) data.

## 🎯 Overview

This desktop application fetches UOC data from training.gov.au and generates professional teaching materials including:
- Unit outlines
- Session plans
- Learning activities
- Assessment tools (observation checklists, knowledge tests, practical tasks)
- Student workbooks
- Trainer guides

All documents are generated as editable Word files with North Metro TAFE branding.

## ✨ Features

- 🔍 **Auto-fetch UOC data** from training.gov.au
- 📝 **Generate complete unit packages** (15+ documents)
- 💾 **Local SQLite database** for tracking and caching
- 🎨 **Professional formatting** with institutional branding
- ⚙️ **Customizable** delivery contexts and modes
- 📦 **Standalone desktop app** (Electron + Python)

## 🚀 Quick Start

### Prerequisites

- Python 3.8+
- Node.js 16+ (for Electron UI)
- pip and npm

### Installation

```bash
# Clone the repository
git clone https://github.com/yourusername/nmt-unit-generator.git
cd nmt-unit-generator

# Install Python dependencies
pip install -r requirements.txt

# Install Node.js dependencies (for UI)
cd electron_app
npm install
cd ..
```

### Running Tests

```bash
# Test backend only (no UI needed)
python test_backend.py
```

This will:
1. Test database connectivity
2. Fetch a sample UOC (SITHCCC036)
3. Generate content
4. Create Word documents
5. Output results to `test_output/`

### Running the Full Application

**Option 1: Backend Only (Headless)**
```bash
cd python_backend
python app.py
```

API available at: http://localhost:5000

**Option 2: Full Desktop App**
```bash
# Terminal 1 - Start backend
cd python_backend
python app.py

# Terminal 2 - Start Electron
cd electron_app
npm start
```

**Option 3: Windows Easy Start**
```bash
START_APP.bat
```

## 📋 Example Usage

### Generate a Unit via Python

```python
from python_backend.scraper import TrainingGovScraper
from python_backend.generator import ContentGenerator
from python_backend.document_builder import DocumentBuilder

# Fetch UOC data
scraper = TrainingGovScraper()
uoc_data = scraper.fetch_uoc('SITHCCC036')

# Generate content
generator = ContentGenerator()
package = generator.generate_unit_package(uoc_data, {
    'context': 'The Pavilion Restaurant',
    'delivery_mode': 'Face-to-face',
    'delivery_hours': 60
})

# Build documents
builder = DocumentBuilder('output')
folder = builder.build_unit_package('SITHCCC036', package, {})

print(f"Generated: {folder}")
```

### Generate via REST API

```bash
# Start backend
python python_backend/app.py

# In another terminal
curl -X POST http://localhost:5000/api/uoc/fetch \
  -H "Content-Type: application/json" \
  -d '{"unit_code": "SITHCCC036"}'
```

## 🏗️ Project Structure

```
nmt-unit-generator/
├── python_backend/
│   ├── app.py                  # Flask REST API
│   ├── database.py             # SQLite wrapper
│   ├── scraper.py              # training.gov.au scraper
│   ├── generator.py            # Content generation
│   └── document_builder.py     # Word document creation
├── electron_app/               # Desktop UI (optional)
│   ├── main.js                 # Electron main process
│   ├── package.json
│   └── renderer/
│       ├── index.html
│       ├── styles.css
│       └── app.js (TODO)
├── data/                       # Auto-created
│   ├── unit_tracker.db         # SQLite database
│   └── cache/                  # UOC cache
├── generated_units/            # Output folder
├── test_backend.py             # Test script
├── requirements.txt            # Python dependencies
└── README.md
```

## 🧪 Testing

Run the comprehensive test suite:

```bash
python test_backend.py
```

**Tests include:**
- ✅ Database initialization
- ✅ UOC scraping from training.gov.au
- ✅ Content generation
- ✅ Document creation
- ✅ File system operations
- ✅ API endpoints (if server running)

**Expected output:**
```
test_output/SITHCCC036_TEST/
├── Unit_Outline.docx
├── session_plans/ (10+ files)
├── assessments/ (3 files)
├── student_resources/
└── trainer_resources/
```

## 📊 Generated Output Example

Each unit generates:

- **Unit_Outline.docx** - Complete unit information
- **Session_Plans/** - Individual session documents (10-15)
- **Assessments/**
  - Observation_Checklists.docx
  - Knowledge_Test.docx
  - Practical_Assessment_Tasks.docx
- **Student_Resources/**
  - Student_Workbook.docx
- **Trainer_Resources/**
  - Trainer_Delivery_Guide.docx

## 🔧 Configuration

Edit `python_backend/app.py` to customize:
- Port (default: 5000)
- Database location
- Output directory
- Cache expiry time

## 📖 API Documentation

### Endpoints

**Health Check**
```
GET /api/health
```

**Fetch UOC Data**
```
POST /api/uoc/fetch
Body: {"unit_code": "SITHCCC036", "force_refresh": false}
```

**Generate Unit Package**
```
POST /api/generate/unit
Body: {
  "uoc_data": {...},
  "customization": {
    "context": "The Pavilion Restaurant",
    "delivery_mode": "Face-to-face",
    "delivery_hours": 60
  }
}
```

**Get Statistics**
```
GET /api/stats
```

See [API.md](docs/API.md) for full documentation.

## 🤝 Contributing

This is currently an internal project for North Metro TAFE. For contributions:

1. Fork the repository
2. Create a feature branch
3. Test thoroughly with `test_backend.py`
4. Submit a pull request

## 🐛 Known Issues

- Frontend JavaScript (app.js) not yet implemented
- training.gov.au structure changes may break scraper
- Limited to text-based UOC parsing (no PDF support)

## 🗺️ Roadmap

- [ ] Complete Electron frontend JavaScript
- [ ] Add recipe library integration
- [ ] PDF export option
- [ ] Bulk unit generation
- [ ] Template customization UI
- [ ] Multi-language support

## 📄 License

MIT License - See LICENSE file for details

## 👥 Authors

**Ben Marshall** - North Metro TAFE
- Culinary educator and technology developer
- Team coach for Australia's 2026 Culinary World Cup entry

## 🙏 Acknowledgments

- North Metro TAFE for supporting educational innovation
- training.gov.au for providing public UOC data
- Python and Electron communities

## 📞 Support

For issues or questions:
- Open an issue on GitHub
- Check the [troubleshooting guide](docs/TROUBLESHOOTING.md)
- Review test output for diagnostics

## 🎓 For Developers

### Backend Development
```bash
cd python_backend
python -m pytest tests/
```

### Frontend Development
```bash
cd electron_app
npm run dev
```

### Building Executable
```bash
cd electron_app
npm run build
```

---

**Built with ❤️ for North Metro TAFE educators**

*Transforming Units of Competency into ready-to-teach packages*
