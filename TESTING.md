# GitHub Testing Instructions

## Quick Clone and Test

```bash
# Clone the repository
git clone https://github.com/yourusername/nmt-unit-generator.git
cd nmt-unit-generator

# Quick setup (Linux/Mac)
chmod +x setup.sh
./setup.sh

# Or manual setup
pip install -r requirements.txt

# Run tests
python test_backend.py
```

## Expected Test Results

The test suite (`test_backend.py`) runs 6 comprehensive tests:

### Test 1: Module Imports
- ✅ Verifies all Python modules can be imported
- ✅ Checks dependencies are installed

### Test 2: Database Operations
- ✅ Creates test SQLite database
- ✅ Tests CRUD operations
- ✅ Verifies caching functionality

### Test 3: UOC Scraper
- ✅ Validates unit code format
- ✅ Fetches real data from training.gov.au
- ✅ Parses elements, performance criteria, knowledge evidence

### Test 4: Content Generator
- ✅ Generates session plans
- ✅ Creates learning activities
- ✅ Builds assessment tools

### Test 5: Document Builder
- ✅ Creates Word documents
- ✅ Applies institutional branding
- ✅ Organizes output folder structure

### Test 6: Full Pipeline
- ✅ End-to-end generation test
- ✅ Produces complete unit package

## Test Output Location

```
test_output/SITHCCC036_TEST/
├── Unit_Outline.docx
├── session_plans/
│   ├── Session_01_*.docx
│   └── ... (10+ files)
├── assessments/
│   ├── Observation_Checklists.docx
│   ├── Knowledge_Test.docx
│   └── Practical_Assessment_Tasks.docx
├── student_resources/
│   └── Student_Workbook.docx
└── trainer_resources/
    └── Trainer_Delivery_Guide.docx
```

## Success Indicators

✅ **All tests pass** = Backend is fully functional  
✅ **15+ documents created** = Generation pipeline works  
✅ **Word files open correctly** = Document formatting is correct

## Testing the API

After running tests, start the API server:

```bash
cd python_backend
python app.py
```

Test endpoints:

```bash
# Health check
curl http://localhost:5000/api/health

# Get statistics
curl http://localhost:5000/api/stats

# Fetch UOC data
curl -X POST http://localhost:5000/api/uoc/fetch \
  -H "Content-Type: application/json" \
  -d '{"unit_code": "SITHCCC036"}'
```

## Troubleshooting

### Import Errors
```bash
pip install -r requirements.txt --force-reinstall
```

### Network Errors (training.gov.au)
- Tests 3 and 6 require internet access
- If training.gov.au is down, these tests will fail
- Other tests will still pass

### Permission Errors
```bash
chmod 755 test_backend.py
mkdir -p test_output generated_units data
```

### Python Version
Requires Python 3.8+
```bash
python --version  # Check version
```

## What to Expect

**Total Runtime**: ~30-60 seconds  
**Files Created**: 15-20 Word documents  
**Success Rate**: 100% (with internet access)

## CI/CD Integration

GitHub Actions automatically runs tests on:
- Every push to main/develop
- Every pull request
- Multiple Python versions (3.8-3.11)

See `.github/workflows/test.yml` for configuration.

## Manual Testing Checklist

- [ ] Clone repository
- [ ] Install dependencies
- [ ] Run test_backend.py
- [ ] All 6 tests pass
- [ ] Check test_output/ folder
- [ ] Open generated Word documents
- [ ] Start API server
- [ ] Test API health endpoint
- [ ] Review generated content quality

## Next Steps After Testing

1. **Backend Works** ✅
   - All Python modules functional
   - Documents generated correctly
   - API endpoints responding

2. **Frontend Needed** ⏳
   - Complete `electron_app/renderer/app.js`
   - Wire up UI to API endpoints
   - Add event handlers

3. **Deploy** 🚀
   - Package as Electron app
   - Create installer
   - Distribute to educators

## Questions?

- Check [README.md](README.md) for full documentation
- See [CONTRIBUTING.md](CONTRIBUTING.md) for development guide
- Open an issue for bugs or questions

---

**Ready to test? Run `python test_backend.py`** 🧪
