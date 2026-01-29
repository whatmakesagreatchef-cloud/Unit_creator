"""
Content Generator - AI-powered generation of teaching materials
Uses Claude API to generate learning activities, assessments, and session plans
"""

import anthropic
import json
import os
from typing import Dict, List, Any

class ContentGenerator:
    def __init__(self, api_key=None):
        """Initialize with Anthropic API key"""
        self.api_key = api_key or os.getenv('ANTHROPIC_API_KEY')
        if self.api_key:
            self.client = anthropic.Anthropic(api_key=self.api_key)
        else:
            self.client = None
            print("Warning: No API key provided. AI generation will use templates only.")
    
    def generate_unit_package(self, uoc_data: Dict, customization: Dict) -> Dict:
        """
        Generate complete unit package from UOC data
        Returns structured content for all components
        """
        print(f"Generating unit package for {uoc_data['unit_code']}...")
        
        package = {
            'unit_outline': self.generate_unit_outline(uoc_data, customization),
            'session_plans': self.generate_session_plans(uoc_data, customization),
            'learning_activities': self.generate_learning_activities(uoc_data, customization),
            'assessments': self.generate_assessments(uoc_data, customization),
            'resources': self.generate_resource_lists(uoc_data, customization)
        }
        
        return package
    
    def generate_unit_outline(self, uoc_data: Dict, customization: Dict) -> Dict:
        """Generate unit outline document structure"""
        outline = {
            'unit_code': uoc_data['unit_code'],
            'unit_title': uoc_data['unit_title'],
            'context': customization.get('context', 'Generic'),
            'delivery_mode': customization.get('delivery_mode', 'Face-to-face'),
            'delivery_hours': customization.get('delivery_hours', self._estimate_hours(uoc_data)),
            'application': uoc_data.get('application', ''),
            'elements': uoc_data.get('elements', []),
            'learning_outcomes': self._generate_learning_outcomes(uoc_data),
            'assessment_overview': self._generate_assessment_overview(uoc_data),
            'resources_required': self._generate_resource_requirements(uoc_data, customization)
        }
        
        return outline
    
    def generate_session_plans(self, uoc_data: Dict, customization: Dict) -> List[Dict]:
        """Generate sequential session plans"""
        num_sessions = self._calculate_sessions(uoc_data, customization)
        elements = uoc_data.get('elements', [])
        
        sessions = []
        
        # Distribute elements across sessions
        sessions_per_element = max(1, num_sessions // len(elements)) if elements else num_sessions
        
        session_num = 1
        for element in elements:
            # Create sessions for this element
            for i in range(sessions_per_element):
                if session_num > num_sessions:
                    break
                
                session = {
                    'session_number': session_num,
                    'title': self._generate_session_title(element, i, sessions_per_element),
                    'duration': customization.get('delivery_hours', 60) // num_sessions,
                    'element_focus': element['description'],
                    'performance_criteria': element.get('performance_criteria', [])[:2] if i == 0 else element.get('performance_criteria', [])[2:],
                    'learning_activities': self._generate_session_activities(element, i, customization),
                    'resources_needed': self._generate_session_resources(element, customization),
                    'assessment': 'Formative' if i < sessions_per_element - 1 else 'Formative + Observation'
                }
                
                sessions.append(session)
                session_num += 1
        
        return sessions
    
    def generate_learning_activities(self, uoc_data: Dict, customization: Dict) -> List[Dict]:
        """Generate learning activities for each performance criteria"""
        activities = []
        
        for element in uoc_data.get('elements', []):
            for pc in element.get('performance_criteria', []):
                activity = {
                    'element': element['number'],
                    'performance_criteria': pc,
                    'activity_type': self._determine_activity_type(pc, customization),
                    'description': self._generate_activity_description(pc, customization),
                    'duration': '60-90 minutes',
                    'resources': self._get_activity_resources(pc)
                }
                activities.append(activity)
        
        return activities
    
    def generate_assessments(self, uoc_data: Dict, customization: Dict) -> Dict:
        """Generate assessment package"""
        assessments = {
            'observation_checklists': self._generate_observation_checklists(uoc_data),
            'knowledge_test': self._generate_knowledge_test(uoc_data),
            'practical_tasks': self._generate_practical_tasks(uoc_data, customization),
            'marking_guides': self._generate_marking_guides(uoc_data)
        }
        
        return assessments
    
    def generate_resource_lists(self, uoc_data: Dict, customization: Dict) -> Dict:
        """Generate equipment and resource lists"""
        resources = {
            'equipment': self._extract_equipment_requirements(uoc_data),
            'ingredients': self._extract_ingredient_requirements(uoc_data, customization),
            'consumables': ['Notebooks', 'Pens', 'Recipe cards', 'Aprons', 'Disposable gloves'],
            'reference_materials': self._generate_reference_list(uoc_data)
        }
        
        return resources
    
    # ============ HELPER METHODS ============
    
    def _estimate_hours(self, uoc_data: Dict) -> int:
        """Estimate delivery hours based on complexity"""
        num_elements = len(uoc_data.get('elements', []))
        num_pc = len(uoc_data.get('performance_criteria', []))
        
        # Base calculation: ~5 hours per element + 2 hours per PC
        estimated = (num_elements * 5) + (num_pc * 2)
        
        # Round to nearest 10
        return round(estimated / 10) * 10
    
    def _calculate_sessions(self, uoc_data: Dict, customization: Dict) -> int:
        """Calculate number of sessions needed"""
        hours = customization.get('delivery_hours', self._estimate_hours(uoc_data))
        hours_per_session = 5  # Typical TAFE session
        return max(8, hours // hours_per_session)
    
    def _generate_learning_outcomes(self, uoc_data: Dict) -> List[str]:
        """Generate learning outcomes from elements"""
        outcomes = []
        for element in uoc_data.get('elements', []):
            outcome = f"Students will be able to {element['description'].lower()}"
            outcomes.append(outcome)
        return outcomes
    
    def _generate_assessment_overview(self, uoc_data: Dict) -> Dict:
        """Create assessment overview"""
        return {
            'methods': [
                'Direct observation of practical skills',
                'Written knowledge test',
                'Practical assessment task',
                'Third-party workplace reports (if applicable)'
            ],
            'performance_criteria_coverage': f"All {len(uoc_data.get('performance_criteria', []))} performance criteria must be demonstrated",
            'knowledge_evidence_coverage': 'All knowledge evidence requirements must be demonstrated'
        }
    
    def _generate_resource_requirements(self, uoc_data: Dict, customization: Dict) -> Dict:
        """Generate resource requirements"""
        unit_code = uoc_data['unit_code']
        
        # Determine if it's a cookery unit
        is_cookery = 'SITHCCC' in unit_code
        
        resources = {
            'facilities': [],
            'equipment': [],
            'materials': []
        }
        
        if is_cookery:
            resources['facilities'] = ['Commercial training kitchen', 'Demonstration area', 'Cool room access']
            resources['equipment'] = self._extract_equipment_requirements(uoc_data)
            resources['materials'] = ['Ingredients as per recipe requirements', 'Disposable items', 'Cleaning supplies']
        else:
            resources['facilities'] = ['Classroom', 'Computer access (if required)']
            resources['equipment'] = ['Whiteboard', 'Projector', 'Handouts']
        
        return resources
    
    def _generate_session_title(self, element: Dict, session_index: int, total_sessions: int) -> str:
        """Generate descriptive session title"""
        element_desc = element['description']
        
        if total_sessions == 1:
            return element_desc
        elif session_index == 0:
            return f"Introduction to {element_desc}"
        elif session_index == total_sessions - 1:
            return f"Advanced {element_desc}"
        else:
            return f"{element_desc} - Part {session_index + 1}"
    
    def _generate_session_activities(self, element: Dict, session_index: int, customization: Dict) -> List[str]:
        """Generate activities for a session"""
        activities = [
            f"Demonstration of key techniques for {element['description'].lower()}",
            f"Hands-on practice with supervision",
            f"Group discussion on best practices",
            f"Q&A and troubleshooting"
        ]
        
        if customization.get('context') == 'The Pavilion Restaurant':
            activities.insert(1, "Reference to Pavilion menu standards")
        
        return activities
    
    def _generate_session_resources(self, element: Dict, customization: Dict) -> List[str]:
        """Generate resources needed for session"""
        return [
            'Recipe cards',
            'Demonstration equipment',
            'Student workbooks',
            'Safety equipment'
        ]
    
    def _determine_activity_type(self, pc: str, customization: Dict) -> str:
        """Determine type of learning activity"""
        pc_lower = pc.lower()
        
        if any(word in pc_lower for word in ['identify', 'select', 'choose']):
            return 'Knowledge & Selection'
        elif any(word in pc_lower for word in ['prepare', 'cook', 'cut', 'make']):
            return 'Practical Demonstration & Practice'
        elif any(word in pc_lower for word in ['store', 'clean', 'maintain']):
            return 'Procedure Practice'
        else:
            return 'Mixed Activity'
    
    def _generate_activity_description(self, pc: str, customization: Dict) -> str:
        """Generate activity description"""
        return f"Activity focused on: {pc}"
    
    def _get_activity_resources(self, pc: str) -> List[str]:
        """Get resources needed for activity"""
        return ['Standard kitchen equipment', 'Ingredients', 'Recipe cards', 'Safety equipment']
    
    def _generate_observation_checklists(self, uoc_data: Dict) -> List[Dict]:
        """Generate observation checklists mapped to PC"""
        checklists = []
        
        for element in uoc_data.get('elements', []):
            checklist = {
                'element': element['number'],
                'element_description': element['description'],
                'criteria': []
            }
            
            for pc in element.get('performance_criteria', []):
                checklist['criteria'].append({
                    'criteria': pc,
                    'satisfactory': False,
                    'not_satisfactory': False,
                    'comments': ''
                })
            
            checklists.append(checklist)
        
        return checklists
    
    def _generate_knowledge_test(self, uoc_data: Dict) -> Dict:
        """Generate knowledge test questions"""
        questions = []
        
        for i, ke in enumerate(uoc_data.get('knowledge_evidence', [])[:25], 1):
            questions.append({
                'number': i,
                'question': f"Explain: {ke}",
                'type': 'Short answer',
                'marks': 4
            })
        
        return {
            'questions': questions,
            'total_marks': len(questions) * 4,
            'pass_mark': '50%'
        }
    
    def _generate_practical_tasks(self, uoc_data: Dict, customization: Dict) -> List[Dict]:
        """Generate practical assessment tasks"""
        tasks = []
        
        # Create one practical task per element
        for element in uoc_data.get('elements', []):
            task = {
                'element': element['number'],
                'task_name': f"Practical Assessment - {element['description']}",
                'performance_criteria_assessed': element.get('performance_criteria', []),
                'conditions': 'Commercial kitchen environment, supervised',
                'time_allowed': '2-3 hours',
                'resources_provided': 'Standard equipment and ingredients list'
            }
            tasks.append(task)
        
        return tasks
    
    def _generate_marking_guides(self, uoc_data: Dict) -> Dict:
        """Generate marking guides"""
        return {
            'observation': 'All criteria must be marked Satisfactory',
            'knowledge_test': '50% minimum to pass',
            'practical_tasks': 'Satisfactory performance on all criteria',
            'overall': 'Competent/Not Yet Competent determination'
        }
    
    def _extract_equipment_requirements(self, uoc_data: Dict) -> List[str]:
        """Extract equipment from performance criteria"""
        equipment = set()
        
        unit_code = uoc_data['unit_code']
        
        # Standard equipment based on unit type
        if 'SITHCCC' in unit_code:
            equipment.update([
                'Knives (chef, boning, paring)',
                'Cutting boards',
                'Pots and pans (various sizes)',
                'Mixing bowls',
                'Measuring equipment',
                'Stove/cooktop',
                'Oven',
                'Bench space',
                'Refrigeration'
            ])
            
            # Add specific equipment based on unit
            if '036' in unit_code:  # Meat
                equipment.update(['Meat thermometer', 'Butchery tools', 'Tenderizer'])
            elif '037' in unit_code:  # Seafood
                equipment.update(['Fish scaler', 'Fish tweezers', 'Filleting knife'])
            elif '041' in unit_code:  # Baking
                equipment.update(['Mixer', 'Baking tins', 'Piping bags', 'Oven thermometer'])
        
        return sorted(list(equipment))
    
    def _extract_ingredient_requirements(self, uoc_data: Dict, customization: Dict) -> str:
        """Generate ingredient requirements note"""
        if customization.get('recipes_included'):
            return "See individual recipe cards for specific ingredient requirements"
        else:
            return "Ingredients as specified in chosen recipes and menu plans"
    
    def _generate_reference_list(self, uoc_data: Dict) -> List[str]:
        """Generate reference materials list"""
        return [
            'Training.gov.au - ' + uoc_data['unit_code'],
            'Food Safety Standards',
            'Workplace Health and Safety guidelines',
            'Industry best practice guides',
            'Recipe books and online resources'
        ]


# Test function
if __name__ == "__main__":
    # Test data
    test_uoc = {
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
    
    test_custom = {
        'context': 'The Pavilion Restaurant',
        'delivery_mode': 'Face-to-face',
        'delivery_hours': 60
    }
    
    generator = ContentGenerator()
    outline = generator.generate_unit_outline(test_uoc, test_custom)
    print(f"Generated outline for: {outline['unit_title']}")
    print(f"Estimated hours: {outline['delivery_hours']}")
