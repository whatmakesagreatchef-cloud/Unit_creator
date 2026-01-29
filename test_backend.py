#!/usr/bin/env python3
"""
North Metro TAFE Unit Generator - Backend Test Suite
Tests all core functionality without requiring UI
"""

import sys
import os
from pathlib import Path
import time

# Add python_backend to path
sys.path.insert(0, str(Path(__file__).parent / 'python_backend'))

def print_header(text):
    """Print formatted header"""
    print("\n" + "=" * 60)
    print(f"  {text}")
    print("=" * 60)

def print_success(text):
    """Print success message"""
    print(f"✓ {text}")

def print_error(text):
    """Print error message"""
    print(f"✗ {text}")

def print_info(text):
    """Print info message"""
    print(f"ℹ {text}")

def test_imports():
    """Test that all modules can be imported"""
    print_header("TEST 1: Module Imports")
    
    try:
        from database import Database
        print_success("database.py imported")
    except Exception as e:
        print_error(f"Failed to import database.py: {e}")
        return False
    
    try:
        from scraper import TrainingGovScraper
        print_success("scraper.py imported")
    except Exception as e:
        print_error(f"Failed to import scraper.py: {e}")
        return False
    
    try:
        from generator import ContentGenerator
        print_success("generator.py imported")
    except Exception as e:
        print_error(f"Failed to import generator.py: {e}")
        return False
    
    try:
        from document_builder import DocumentBuilder
        print_success("document_builder.py imported")
    except Exception as e:
        print_error(f"Failed to import document_builder.py: {e}")
        return False
    
    return True

def test_database():
    """Test database operations"""
    print_header("TEST 2: Database Operations")
    
    try:
        from database import Database
        
        # Create test database
        test_db_path = 'test_data/test.db'
        os.makedirs('test_data', exist_ok=True)
        
        db = Database(test_db_path)
        print_success("Database initialized")
        
        # Test stats
        stats = db.get_stats()
        print_success(f"Stats retrieved: {stats['total_units']} units")
        
        # Test adding a unit
        test_unit = {
            'unit_code': 'TEST001',
            'unit_title': 'Test Unit',
            'generated_by': 'Test Script',
            'context': 'Testing',
            'delivery_mode': 'Test',
            'student_cohort': 'Test',
            'delivery_hours': 60,
            'file_path': '/test/path',
            'recipes_included': [],
            'metadata': {}
        }
        
        unit_id = db.add_generated_unit(test_unit)
        print_success(f"Test unit added with ID: {unit_id}")
        
        # Test retrieval
        retrieved = db.get_unit_by_id(unit_id)
        if retrieved and retrieved['unit_code'] == 'TEST001':
            print_success("Unit retrieved successfully")
        else:
            print_error("Unit retrieval failed")
            return False
        
        # Test cache
        test_uoc = {
            'unit_code': 'TEST001',
            'unit_title': 'Test Unit',
            'release': 1,
            'raw_data': {},
            'elements': [],
            'performance_criteria': [],
            'knowledge_evidence': [],
            'assessment_requirements': []
        }
        
        db.cache_uoc(test_uoc)
        print_success("UOC cached")
        
        cached = db.get_cached_uoc('TEST001')
        if cached:
            print_success("Cached UOC retrieved")
        else:
            print_error("Cache retrieval failed")
            return False
        
        # Cleanup
        os.remove(test_db_path)
        print_success("Database test completed")
        
        return True
        
    except Exception as e:
        print_error(f"Database test failed: {e}")
        return False

def test_scraper():
    """Test web scraper"""
    print_header("TEST 3: UOC Scraper")
    
    try:
        from scraper import TrainingGovScraper
        
        scraper = TrainingGovScraper()
        print_success("Scraper initialized")
        
        # Test validation
        valid_code = scraper.validate_unit_code('SITHCCC036')
        if valid_code:
            print_success("Unit code validation works")
        else:
            print_error("Unit code validation failed")
            return False
        
        # Test fetching (this hits real training.gov.au)
        print_info("Fetching SITHCCC036 from training.gov.au...")
        uoc_data = scraper.fetch_uoc('SITHCCC036')
        
        if uoc_data:
            print_success(f"UOC fetched: {uoc_data['unit_title']}")
            print_info(f"  Elements: {len(uoc_data['elements'])}")
            print_info(f"  Performance Criteria: {len(uoc_data['performance_criteria'])}")
            print_info(f"  Knowledge Evidence: {len(uoc_data['knowledge_evidence'])}")
            return uoc_data  # Return for next test
        else:
            print_error("UOC fetch failed - may be network issue")
            return None
        
    except Exception as e:
        print_error(f"Scraper test failed: {e}")
        return None

def test_generator(uoc_data):
    """Test content generator"""
    print_header("TEST 4: Content Generator")
    
    if not uoc_data:
        print_error("No UOC data provided - using mock data")
        uoc_data = {
            'unit_code': 'SITHCCC036',
            'unit_title': 'Prepare meat dishes',
            'elements': [
                {
                    'number': '1',
                    'description': 'Prepare for meat cookery',
                    'performance_criteria': [
                        'Select correct type and cut of meat',
                        'Identify quality issues'
                    ]
                }
            ],
            'performance_criteria': [
                {'element': '1', 'criteria': 'Select correct type and cut of meat'}
            ],
            'knowledge_evidence': [
                'Methods of meat cookery',
                'Meat quality indicators'
            ]
        }
    
    try:
        from generator import ContentGenerator
        
        generator = ContentGenerator()
        print_success("Generator initialized")
        
        customization = {
            'context': 'The Pavilion Restaurant',
            'delivery_mode': 'Face-to-face',
            'delivery_hours': 60,
            'generated_by': 'Test Script'
        }
        
        print_info("Generating content package...")
        package = generator.generate_unit_package(uoc_data, customization)
        
        if package:
            print_success("Content package generated")
            print_info(f"  Unit outline: {package['unit_outline']['unit_code']}")
            print_info(f"  Session plans: {len(package['session_plans'])}")
            print_info(f"  Learning activities: {len(package['learning_activities'])}")
            print_info(f"  Assessments: {len(package['assessments']['observation_checklists'])}")
            return package  # Return for next test
        else:
            print_error("Content generation failed")
            return None
        
    except Exception as e:
        print_error(f"Generator test failed: {e}")
        import traceback
        traceback.print_exc()
        return None

def test_document_builder(package_data):
    """Test document builder"""
    print_header("TEST 5: Document Builder")
    
    if not package_data:
        print_error("No package data provided - skipping document test")
        return False
    
    try:
        from document_builder import DocumentBuilder
        
        # Create test output directory
        output_dir = 'test_output'
        os.makedirs(output_dir, exist_ok=True)
        
        builder = DocumentBuilder(output_dir)
        print_success("Document builder initialized")
        
        customization = {
            'context': 'The Pavilion Restaurant',
            'generated_by': 'Test Script'
        }
        
        print_info("Building document package...")
        folder_path = builder.build_unit_package(
            'SITHCCC036',
            package_data,
            customization
        )
        
        if folder_path and Path(folder_path).exists():
            print_success(f"Documents created in: {folder_path}")
            
            # Check for expected files
            folder = Path(folder_path)
            
            files_to_check = [
                'Unit_Outline.docx',
                'session_plans',
                'assessments',
                'student_resources',
                'trainer_resources'
            ]
            
            for item in files_to_check:
                path = folder / item
                if path.exists():
                    if path.is_dir():
                        num_files = len(list(path.glob('*.docx')))
                        print_success(f"  {item}/: {num_files} documents")
                    else:
                        print_success(f"  {item}")
                else:
                    print_error(f"  {item} missing")
            
            return True
        else:
            print_error("Document creation failed")
            return False
        
    except Exception as e:
        print_error(f"Document builder test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_full_pipeline():
    """Test complete generation pipeline"""
    print_header("TEST 6: Full Pipeline")
    
    try:
        from scraper import TrainingGovScraper
        from generator import ContentGenerator
        from document_builder import DocumentBuilder
        
        print_info("Running complete pipeline for SITHCCC036...")
        
        # Step 1: Fetch UOC
        print_info("Step 1: Fetching UOC data...")
        scraper = TrainingGovScraper()
        uoc_data = scraper.fetch_uoc('SITHCCC036')
        
        if not uoc_data:
            print_error("Pipeline failed at fetch step")
            return False
        
        print_success(f"Fetched: {uoc_data['unit_title']}")
        
        # Step 2: Generate content
        print_info("Step 2: Generating content...")
        generator = ContentGenerator()
        package = generator.generate_unit_package(uoc_data, {
            'context': 'The Pavilion Restaurant',
            'delivery_mode': 'Face-to-face',
            'delivery_hours': 60
        })
        
        if not package:
            print_error("Pipeline failed at generation step")
            return False
        
        print_success(f"Generated {len(package['session_plans'])} session plans")
        
        # Step 3: Build documents
        print_info("Step 3: Building documents...")
        builder = DocumentBuilder('test_output')
        folder = builder.build_unit_package('SITHCCC036', package, {})
        
        if not folder:
            print_error("Pipeline failed at document building step")
            return False
        
        print_success(f"Complete unit package created: {folder}")
        
        return True
        
    except Exception as e:
        print_error(f"Full pipeline test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def run_all_tests():
    """Run all tests in sequence"""
    print("\n" + "=" * 60)
    print("  NORTH METRO TAFE UNIT GENERATOR - TEST SUITE")
    print("=" * 60)
    print("\nTesting backend functionality...\n")
    
    results = {}
    
    # Test 1: Imports
    results['imports'] = test_imports()
    
    # Test 2: Database
    if results['imports']:
        results['database'] = test_database()
    else:
        results['database'] = False
    
    # Test 3: Scraper
    if results['imports']:
        uoc_data = test_scraper()
        results['scraper'] = uoc_data is not None
    else:
        uoc_data = None
        results['scraper'] = False
    
    # Test 4: Generator
    if results['imports']:
        package = test_generator(uoc_data)
        results['generator'] = package is not None
    else:
        package = None
        results['generator'] = False
    
    # Test 5: Document Builder
    if results['generator']:
        results['documents'] = test_document_builder(package)
    else:
        results['documents'] = False
    
    # Test 6: Full Pipeline
    if all([results['imports'], results['scraper']]):
        results['pipeline'] = test_full_pipeline()
    else:
        print_header("TEST 6: Full Pipeline")
        print_error("Skipped due to previous failures")
        results['pipeline'] = False
    
    # Summary
    print_header("TEST SUMMARY")
    
    total = len(results)
    passed = sum(1 for v in results.values() if v)
    
    for test_name, passed_test in results.items():
        status = "✓ PASS" if passed_test else "✗ FAIL"
        print(f"{status:10} - {test_name.replace('_', ' ').title()}")
    
    print("\n" + "-" * 60)
    print(f"Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("\n🎉 All tests passed! Backend is fully functional.")
        print("\nNext steps:")
        print("  1. Check test_output/ for generated documents")
        print("  2. Start the Flask API: python python_backend/app.py")
        print("  3. Test API endpoints at http://localhost:5000/api/health")
    else:
        print("\n⚠️  Some tests failed. Check error messages above.")
        print("\nCommon issues:")
        print("  - Missing dependencies: pip install -r requirements.txt")
        print("  - Network issues: training.gov.au may be unreachable")
        print("  - File permissions: check write access to test_output/")
    
    print("=" * 60 + "\n")
    
    return passed == total

if __name__ == '__main__':
    success = run_all_tests()
    sys.exit(0 if success else 1)
