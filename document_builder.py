"""
Document Builder - Creates Word documents from generated content
"""

from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from pathlib import Path
import json
from datetime import datetime

class DocumentBuilder:
    def __init__(self, output_dir='generated_units'):
        self.output_dir = Path(output_dir)
        self.nmt_blue = RGBColor(0, 51, 102)  # North Metro TAFE blue
    
    def build_unit_package(self, unit_code: str, package_data: dict, customization: dict):
        """
        Build complete unit package with all documents
        Returns the folder path containing all generated files
        """
        # Create unit folder
        unit_folder = self.output_dir / f"{unit_code}_{datetime.now().strftime('%Y%m%d')}"
        unit_folder.mkdir(parents=True, exist_ok=True)
        
        # Create subfolders
        (unit_folder / 'session_plans').mkdir(exist_ok=True)
        (unit_folder / 'assessments').mkdir(exist_ok=True)
        (unit_folder / 'student_resources').mkdir(exist_ok=True)
        (unit_folder / 'trainer_resources').mkdir(exist_ok=True)
        
        print(f"Building documents in: {unit_folder}")
        
        # Generate documents
        files_created = []
        
        # 1. Unit Outline
        outline_path = self.create_unit_outline(package_data['unit_outline'], unit_folder)
        files_created.append(outline_path)
        
        # 2. Session Plans
        session_paths = self.create_session_plans(package_data['session_plans'], unit_folder / 'session_plans')
        files_created.extend(session_paths)
        
        # 3. Assessment Package
        assessment_paths = self.create_assessment_package(package_data['assessments'], unit_folder / 'assessments')
        files_created.extend(assessment_paths)
        
        # 4. Student Workbook
        workbook_path = self.create_student_workbook(package_data, unit_folder / 'student_resources')
        files_created.append(workbook_path)
        
        # 5. Trainer Guide
        guide_path = self.create_trainer_guide(package_data, unit_folder / 'trainer_resources')
        files_created.append(guide_path)
        
        # Save metadata
        metadata = {
            'unit_code': unit_code,
            'generated_date': datetime.now().isoformat(),
            'customization': customization,
            'files_created': [str(f) for f in files_created]
        }
        
        with open(unit_folder / 'metadata.json', 'w') as f:
            json.dump(metadata, f, indent=2)
        
        print(f"Package complete: {len(files_created)} files created")
        return str(unit_folder)
    
    def create_unit_outline(self, outline_data: dict, folder: Path) -> Path:
        """Create unit outline document"""
        doc = Document()
        self._add_nmt_header(doc, 'Unit Outline')
        
        # Title
        title = doc.add_heading(f"{outline_data['unit_code']} - {outline_data['unit_title']}", 0)
        title.alignment = WD_ALIGN_PARAGRAPH.CENTER
        
        # Unit Information Table
        doc.add_heading('Unit Information', 1)
        table = doc.add_table(rows=5, cols=2)
        table.style = 'Light Grid Accent 1'
        
        rows_data = [
            ('Unit Code:', outline_data['unit_code']),
            ('Unit Title:', outline_data['unit_title']),
            ('Delivery Context:', outline_data['context']),
            ('Delivery Mode:', outline_data['delivery_mode']),
            ('Estimated Hours:', str(outline_data['delivery_hours']))
        ]
        
        for i, (label, value) in enumerate(rows_data):
            table.rows[i].cells[0].text = label
            table.rows[i].cells[1].text = value
        
        # Application
        if outline_data.get('application'):
            doc.add_heading('Application', 1)
            doc.add_paragraph(outline_data['application'])
        
        # Learning Outcomes
        doc.add_heading('Learning Outcomes', 1)
        doc.add_paragraph('Upon successful completion of this unit, students will:')
        for outcome in outline_data.get('learning_outcomes', []):
            doc.add_paragraph(outcome, style='List Bullet')
        
        # Elements
        doc.add_heading('Elements and Performance Criteria', 1)
        for element in outline_data.get('elements', []):
            doc.add_heading(f"Element {element['number']}: {element['description']}", 2)
            doc.add_paragraph('Performance Criteria:')
            for pc in element.get('performance_criteria', []):
                doc.add_paragraph(pc, style='List Bullet 2')
        
        # Assessment Overview
        doc.add_heading('Assessment Overview', 1)
        assessment = outline_data.get('assessment_overview', {})
        doc.add_paragraph('Assessment Methods:')
        for method in assessment.get('methods', []):
            doc.add_paragraph(method, style='List Bullet')
        
        # Resources Required
        doc.add_heading('Resources Required', 1)
        resources = outline_data.get('resources_required', {})
        
        if resources.get('facilities'):
            doc.add_paragraph('Facilities:', style='List Bullet')
            for facility in resources['facilities']:
                doc.add_paragraph(facility, style='List Bullet 2')
        
        if resources.get('equipment'):
            doc.add_paragraph('Equipment:', style='List Bullet')
            for equip in resources['equipment'][:10]:  # Limit to first 10
                doc.add_paragraph(equip, style='List Bullet 2')
        
        # Footer
        self._add_nmt_footer(doc)
        
        # Save
        filepath = folder / 'Unit_Outline.docx'
        doc.save(filepath)
        print(f"Created: {filepath.name}")
        return filepath
    
    def create_session_plans(self, sessions_data: list, folder: Path) -> list:
        """Create individual session plan documents"""
        filepaths = []
        
        for session in sessions_data:
            doc = Document()
            self._add_nmt_header(doc, f"Session {session['session_number']}")
            
            # Session title
            doc.add_heading(f"Session {session['session_number']}: {session['title']}", 0)
            
            # Session info table
            table = doc.add_table(rows=3, cols=2)
            table.style = 'Light Grid Accent 1'
            table.rows[0].cells[0].text = 'Duration:'
            table.rows[0].cells[1].text = f"{session['duration']} hours"
            table.rows[1].cells[0].text = 'Element Focus:'
            table.rows[1].cells[1].text = session['element_focus']
            table.rows[2].cells[0].text = 'Assessment:'
            table.rows[2].cells[1].text = session['assessment']
            
            # Performance Criteria
            doc.add_heading('Performance Criteria Covered', 1)
            for pc in session.get('performance_criteria', []):
                doc.add_paragraph(pc, style='List Bullet')
            
            # Learning Activities
            doc.add_heading('Learning Activities', 1)
            for activity in session.get('learning_activities', []):
                doc.add_paragraph(activity, style='List Bullet')
            
            # Resources Needed
            doc.add_heading('Resources Needed', 1)
            for resource in session.get('resources_needed', []):
                doc.add_paragraph(resource, style='List Bullet')
            
            # Session Plan Template
            doc.add_heading('Session Delivery Plan', 1)
            timing_table = doc.add_table(rows=4, cols=3)
            timing_table.style = 'Light Grid Accent 1'
            
            # Header
            timing_table.rows[0].cells[0].text = 'Time'
            timing_table.rows[0].cells[1].text = 'Activity'
            timing_table.rows[0].cells[2].text = 'Notes'
            
            # Sample timing
            timings = [
                ('0:00-0:15', 'Introduction and review', 'Recap previous session'),
                ('0:15-1:00', 'Demonstration', 'Show key techniques'),
                ('1:00-2:30', 'Practical work', 'Students practice with supervision')
            ]
            
            for i, (time, activity, notes) in enumerate(timings, 1):
                timing_table.rows[i].cells[0].text = time
                timing_table.rows[i].cells[1].text = activity
                timing_table.rows[i].cells[2].text = notes
            
            self._add_nmt_footer(doc)
            
            # Save
            filepath = folder / f"Session_{session['session_number']:02d}_{session['title'][:30].replace(' ', '_')}.docx"
            doc.save(filepath)
            print(f"Created: {filepath.name}")
            filepaths.append(filepath)
        
        return filepaths
    
    def create_assessment_package(self, assessments_data: dict, folder: Path) -> list:
        """Create assessment documents"""
        filepaths = []
        
        # 1. Observation Checklists
        doc = Document()
        self._add_nmt_header(doc, 'Assessment - Observation')
        doc.add_heading('Observation Checklists', 0)
        
        for checklist in assessments_data.get('observation_checklists', []):
            doc.add_heading(f"Element {checklist['element']}: {checklist['element_description']}", 1)
            
            # Create checklist table
            num_criteria = len(checklist['criteria'])
            table = doc.add_table(rows=num_criteria + 1, cols=4)
            table.style = 'Light Grid Accent 1'
            
            # Header
            table.rows[0].cells[0].text = 'Performance Criteria'
            table.rows[0].cells[1].text = 'S'
            table.rows[0].cells[2].text = 'NS'
            table.rows[0].cells[3].text = 'Comments'
            
            # Criteria rows
            for i, criteria in enumerate(checklist['criteria'], 1):
                table.rows[i].cells[0].text = criteria['criteria']
                table.rows[i].cells[1].text = '☐'
                table.rows[i].cells[2].text = '☐'
                table.rows[i].cells[3].text = ''
        
        self._add_nmt_footer(doc)
        filepath = folder / 'Observation_Checklists.docx'
        doc.save(filepath)
        print(f"Created: {filepath.name}")
        filepaths.append(filepath)
        
        # 2. Knowledge Test
        doc = Document()
        self._add_nmt_header(doc, 'Assessment - Knowledge Test')
        doc.add_heading('Knowledge Test', 0)
        
        knowledge_test = assessments_data.get('knowledge_test', {})
        doc.add_paragraph(f"Total Marks: {knowledge_test.get('total_marks', 100)}")
        doc.add_paragraph(f"Pass Mark: {knowledge_test.get('pass_mark', '50%')}")
        doc.add_paragraph()
        
        for q in knowledge_test.get('questions', [])[:10]:  # First 10 questions
            doc.add_heading(f"Question {q['number']} ({q['marks']} marks)", 2)
            doc.add_paragraph(q['question'])
            doc.add_paragraph()
            doc.add_paragraph('_' * 80)
            doc.add_paragraph()
        
        self._add_nmt_footer(doc)
        filepath = folder / 'Knowledge_Test.docx'
        doc.save(filepath)
        print(f"Created: {filepath.name}")
        filepaths.append(filepath)
        
        # 3. Practical Tasks
        doc = Document()
        self._add_nmt_header(doc, 'Assessment - Practical Tasks')
        doc.add_heading('Practical Assessment Tasks', 0)
        
        for task in assessments_data.get('practical_tasks', []):
            doc.add_heading(task['task_name'], 1)
            doc.add_paragraph(f"Element: {task['element']}")
            doc.add_paragraph(f"Time Allowed: {task['time_allowed']}")
            doc.add_paragraph(f"Conditions: {task['conditions']}")
            doc.add_paragraph()
            doc.add_paragraph('Performance Criteria Assessed:')
            for pc in task['performance_criteria_assessed']:
                doc.add_paragraph(pc, style='List Bullet')
            doc.add_paragraph()
        
        self._add_nmt_footer(doc)
        filepath = folder / 'Practical_Assessment_Tasks.docx'
        doc.save(filepath)
        print(f"Created: {filepath.name}")
        filepaths.append(filepath)
        
        return filepaths
    
    def create_student_workbook(self, package_data: dict, folder: Path) -> Path:
        """Create student workbook"""
        doc = Document()
        self._add_nmt_header(doc, 'Student Workbook')
        
        outline = package_data['unit_outline']
        doc.add_heading(f"Student Workbook", 0)
        doc.add_heading(f"{outline['unit_code']} - {outline['unit_title']}", 1)
        
        # Contents
        doc.add_heading('Contents', 1)
        doc.add_paragraph('1. Unit Information', style='List Number')
        doc.add_paragraph('2. Learning Resources', style='List Number')
        doc.add_paragraph('3. Session Notes', style='List Number')
        doc.add_paragraph('4. Practice Activities', style='List Number')
        doc.add_paragraph('5. Assessment Information', style='List Number')
        
        # Unit info
        doc.add_page_break()
        doc.add_heading('1. Unit Information', 1)
        doc.add_paragraph(f"Unit Code: {outline['unit_code']}")
        doc.add_paragraph(f"Unit Title: {outline['unit_title']}")
        doc.add_paragraph(f"Context: {outline['context']}")
        
        # Learning outcomes
        doc.add_heading('Learning Outcomes', 2)
        for outcome in outline.get('learning_outcomes', []):
            doc.add_paragraph(outcome, style='List Bullet')
        
        # Session notes section
        doc.add_page_break()
        doc.add_heading('3. Session Notes', 1)
        for session in package_data['session_plans'][:5]:  # First 5 sessions
            doc.add_heading(f"Session {session['session_number']}: {session['title']}", 2)
            doc.add_paragraph('Notes:')
            doc.add_paragraph()
            doc.add_paragraph('_' * 100)
            doc.add_paragraph()
        
        self._add_nmt_footer(doc)
        filepath = folder / 'Student_Workbook.docx'
        doc.save(filepath)
        print(f"Created: {filepath.name}")
        return filepath
    
    def create_trainer_guide(self, package_data: dict, folder: Path) -> Path:
        """Create trainer delivery guide"""
        doc = Document()
        self._add_nmt_header(doc, 'Trainer Guide')
        
        outline = package_data['unit_outline']
        doc.add_heading('Trainer Delivery Guide', 0)
        doc.add_heading(f"{outline['unit_code']} - {outline['unit_title']}", 1)
        
        # Overview
        doc.add_heading('Unit Overview', 1)
        doc.add_paragraph(f"Delivery Context: {outline['context']}")
        doc.add_paragraph(f"Delivery Mode: {outline['delivery_mode']}")
        doc.add_paragraph(f"Total Hours: {outline['delivery_hours']}")
        doc.add_paragraph(f"Number of Sessions: {len(package_data['session_plans'])}")
        
        # Resources summary
        doc.add_heading('Resources Required', 1)
        resources = package_data.get('resources', {})
        
        doc.add_paragraph('Equipment:')
        for item in resources.get('equipment', [])[:15]:
            doc.add_paragraph(item, style='List Bullet')
        
        # Delivery tips
        doc.add_heading('Delivery Tips', 1)
        tips = [
            'Review all session plans before commencing delivery',
            'Ensure all equipment is available and in working order',
            'Prepare demonstration areas in advance',
            'Brief students on safety requirements at start of each practical session',
            'Maintain observation records throughout delivery',
            'Provide regular feedback to students'
        ]
        for tip in tips:
            doc.add_paragraph(tip, style='List Bullet')
        
        # Assessment guidance
        doc.add_heading('Assessment Guidance', 1)
        doc.add_paragraph('Assessment methods include:')
        assessment = outline.get('assessment_overview', {})
        for method in assessment.get('methods', []):
            doc.add_paragraph(method, style='List Bullet')
        
        self._add_nmt_footer(doc)
        filepath = folder / 'Trainer_Delivery_Guide.docx'
        doc.save(filepath)
        print(f"Created: {filepath.name}")
        return filepath
    
    # ============ HELPER METHODS ============
    
    def _add_nmt_header(self, doc: Document, doc_type: str):
        """Add North Metro TAFE header"""
        section = doc.sections[0]
        header = section.header
        header_para = header.paragraphs[0]
        header_para.text = f"North Metro TAFE | {doc_type}"
        header_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
        
        # Style the header
        run = header_para.runs[0]
        run.font.size = Pt(10)
        run.font.color.rgb = self.nmt_blue
        run.bold = True
    
    def _add_nmt_footer(self, doc: Document):
        """Add North Metro TAFE footer"""
        section = doc.sections[0]
        footer = section.footer
        footer_para = footer.paragraphs[0]
        footer_para.text = f"Generated: {datetime.now().strftime('%d/%m/%Y')} | North Metro TAFE Unit Generator"
        footer_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
        
        # Style the footer
        run = footer_para.runs[0]
        run.font.size = Pt(8)
        run.font.color.rgb = RGBColor(128, 128, 128)


# Test
if __name__ == "__main__":
    # Create test data
    test_outline = {
        'unit_code': 'SITHCCC036',
        'unit_title': 'Prepare meat dishes',
        'context': 'The Pavilion Restaurant',
        'delivery_mode': 'Face-to-face',
        'delivery_hours': 60,
        'application': 'This unit describes the performance outcomes...',
        'learning_outcomes': ['Students will be able to prepare meat for cooking'],
        'elements': [{'number': '1', 'description': 'Prepare for meat cookery', 'performance_criteria': ['Select meat']}],
        'assessment_overview': {'methods': ['Observation']},
        'resources_required': {'facilities': ['Kitchen'], 'equipment': ['Knives']}
    }
    
    test_package = {
        'unit_outline': test_outline,
        'session_plans': [],
        'assessments': {'observation_checklists': [], 'knowledge_test': {}, 'practical_tasks': []},
        'resources': {}
    }
    
    builder = DocumentBuilder('/home/claude/north_metro_unit_generator/generated_units')
    folder = builder.build_unit_package('SITHCCC036', test_package, {})
    print(f"Test package created in: {folder}")
