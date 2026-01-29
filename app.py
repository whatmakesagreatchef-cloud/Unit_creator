"""
Flask API Server for North Metro TAFE Unit Generator
Provides endpoints for Electron frontend to interact with backend
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
from pathlib import Path
import sys

# Add current directory to path for imports
sys.path.append(str(Path(__file__).parent))

from database import Database
from scraper import TrainingGovScraper
from generator import ContentGenerator
from document_builder import DocumentBuilder

app = Flask(__name__)
CORS(app)  # Enable CORS for Electron app

# Initialize components
db = Database('data/unit_tracker.db')
scraper = TrainingGovScraper()
generator = ContentGenerator()
doc_builder = DocumentBuilder('generated_units')

# ============ DASHBOARD ENDPOINTS ============

@app.route('/api/stats', methods=['GET'])
def get_stats():
    """Get dashboard statistics"""
    try:
        stats = db.get_stats()
        cache_stats = db.get_cache_stats()
        
        return jsonify({
            'success': True,
            'data': {
                **stats,
                'cache': cache_stats
            }
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/units', methods=['GET'])
def get_units():
    """Get all generated units with optional filtering"""
    try:
        status = request.args.get('status')
        sort_by = request.args.get('sort_by', 'date_generated')
        order = request.args.get('order', 'DESC')
        
        units = db.get_all_units(status, sort_by, order)
        
        return jsonify({
            'success': True,
            'data': units,
            'count': len(units)
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/units/<int:unit_id>', methods=['GET'])
def get_unit(unit_id):
    """Get specific unit by ID"""
    try:
        unit = db.get_unit_by_id(unit_id)
        
        if unit:
            return jsonify({'success': True, 'data': unit})
        else:
            return jsonify({'success': False, 'error': 'Unit not found'}), 404
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/units/<int:unit_id>', methods=['PUT'])
def update_unit(unit_id):
    """Update unit status"""
    try:
        data = request.json
        status = data.get('status')
        
        if not status:
            return jsonify({'success': False, 'error': 'Status required'}), 400
        
        db.update_unit_status(unit_id, status)
        
        return jsonify({'success': True, 'message': 'Unit updated'})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/units/<int:unit_id>', methods=['DELETE'])
def delete_unit(unit_id):
    """Delete a unit"""
    try:
        db.delete_unit(unit_id)
        return jsonify({'success': True, 'message': 'Unit deleted'})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


# ============ UOC ENDPOINTS ============

@app.route('/api/uoc/validate', methods=['POST'])
def validate_uoc():
    """Validate unit code format"""
    try:
        data = request.json
        unit_code = data.get('unit_code', '').upper()
        
        is_valid = scraper.validate_unit_code(unit_code)
        
        return jsonify({
            'success': True,
            'valid': is_valid,
            'unit_code': unit_code
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/uoc/fetch', methods=['POST'])
def fetch_uoc():
    """Fetch UOC data from training.gov or cache"""
    try:
        data = request.json
        unit_code = data.get('unit_code', '').upper()
        force_refresh = data.get('force_refresh', False)
        
        if not scraper.validate_unit_code(unit_code):
            return jsonify({
                'success': False,
                'error': 'Invalid unit code format'
            }), 400
        
        uoc_data = scraper.fetch_uoc(unit_code, force_refresh)
        
        if uoc_data:
            return jsonify({
                'success': True,
                'data': uoc_data,
                'cached': not force_refresh and db.is_cache_fresh(unit_code)
            })
        else:
            return jsonify({
                'success': False,
                'error': 'Could not fetch UOC data. Unit may not exist.'
            }), 404
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/cache/clear', methods=['POST'])
def clear_cache():
    """Clear UOC cache"""
    try:
        db.clear_cache()
        return jsonify({'success': True, 'message': 'Cache cleared'})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/cache/stats', methods=['GET'])
def cache_stats():
    """Get cache statistics"""
    try:
        stats = db.get_cache_stats()
        return jsonify({'success': True, 'data': stats})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


# ============ GENERATION ENDPOINTS ============

@app.route('/api/generate/preview', methods=['POST'])
def generate_preview():
    """Generate content preview without creating files"""
    try:
        data = request.json
        uoc_data = data.get('uoc_data')
        customization = data.get('customization', {})
        
        if not uoc_data:
            return jsonify({'success': False, 'error': 'UOC data required'}), 400
        
        # Generate content structure
        package = generator.generate_unit_package(uoc_data, customization)
        
        # Create preview summary
        preview = {
            'unit_code': uoc_data['unit_code'],
            'unit_title': uoc_data['unit_title'],
            'num_sessions': len(package['session_plans']),
            'num_activities': len(package['learning_activities']),
            'num_assessments': len(package['assessments']['observation_checklists']),
            'session_titles': [s['title'] for s in package['session_plans']],
            'estimated_hours': package['unit_outline']['delivery_hours']
        }
        
        return jsonify({
            'success': True,
            'preview': preview,
            'package': package
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/generate/unit', methods=['POST'])
def generate_unit():
    """Generate complete unit package with documents"""
    try:
        data = request.json
        uoc_data = data.get('uoc_data')
        customization = data.get('customization', {})
        
        if not uoc_data:
            return jsonify({'success': False, 'error': 'UOC data required'}), 400
        
        unit_code = uoc_data['unit_code']
        
        print(f"Starting generation for {unit_code}...")
        
        # Generate content
        package = generator.generate_unit_package(uoc_data, customization)
        
        # Build documents
        folder_path = doc_builder.build_unit_package(unit_code, package, customization)
        
        # Save to database
        unit_record = {
            'unit_code': unit_code,
            'unit_title': uoc_data['unit_title'],
            'generated_by': customization.get('generated_by', 'Unknown'),
            'context': customization.get('context', 'Generic'),
            'delivery_mode': customization.get('delivery_mode', 'Face-to-face'),
            'student_cohort': customization.get('student_cohort', 'Certificate III'),
            'delivery_hours': customization.get('delivery_hours', package['unit_outline']['delivery_hours']),
            'file_path': folder_path,
            'recipes_included': customization.get('recipes_included', []),
            'metadata': {
                'num_sessions': len(package['session_plans']),
                'num_assessments': len(package['assessments']['observation_checklists'])
            }
        }
        
        unit_id = db.add_generated_unit(unit_record)
        
        return jsonify({
            'success': True,
            'message': 'Unit package generated successfully',
            'unit_id': unit_id,
            'folder_path': folder_path
        })
    except Exception as e:
        print(f"Error generating unit: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500


# ============ SETTINGS ENDPOINTS ============

@app.route('/api/settings', methods=['GET'])
def get_settings():
    """Get application settings"""
    # In a real app, these would be stored in a settings file
    settings = {
        'trainer_name': 'Ben Marshall',
        'organization': 'North Metro TAFE',
        'output_dir': 'generated_units',
        'template_dir': 'data/templates',
        'recipe_library_dir': 'data/recipes',
        'cache_expiry_days': 30,
        'default_context': 'The Pavilion Restaurant',
        'default_delivery_mode': 'Face-to-face'
    }
    
    return jsonify({'success': True, 'data': settings})


@app.route('/api/settings', methods=['POST'])
def update_settings():
    """Update application settings"""
    try:
        data = request.json
        # In a real app, save to settings file
        return jsonify({
            'success': True,
            'message': 'Settings updated'
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


# ============ HEALTH CHECK ============

@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'success': True,
        'status': 'running',
        'version': '1.0.0'
    })


# ============ ERROR HANDLERS ============

@app.errorhandler(404)
def not_found(error):
    return jsonify({'success': False, 'error': 'Endpoint not found'}), 404


@app.errorhandler(500)
def internal_error(error):
    return jsonify({'success': False, 'error': 'Internal server error'}), 500


# ============ MAIN ============

if __name__ == '__main__':
    print("=" * 60)
    print("North Metro TAFE Unit Generator - Backend API")
    print("=" * 60)
    print("Starting Flask server on http://localhost:5000")
    print("Endpoints available:")
    print("  GET  /api/health - Health check")
    print("  GET  /api/stats - Dashboard statistics")
    print("  GET  /api/units - List all units")
    print("  POST /api/uoc/fetch - Fetch UOC data")
    print("  POST /api/generate/unit - Generate unit package")
    print("=" * 60)
    
    # Create directories if they don't exist
    Path('data').mkdir(exist_ok=True)
    Path('generated_units').mkdir(exist_ok=True)
    
    # Initialize database
    db.init_database()
    
    app.run(debug=True, host='0.0.0.0', port=5000)
