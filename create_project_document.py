#!/usr/bin/env python3
"""
Script to create a professional Microsoft Word document for the Newspaper Portal project.
This generates a .docx file that can be given to the client.
"""

from docx import Document
from docx.shared import Inches, Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.style import WD_STYLE_TYPE
from docx.oxml.shared import OxmlElement, qn

def create_project_document():
    """Create a professional Word document for the Newspaper Portal project."""
    
    # Create a new document
    doc = Document()
    
    # Set document margins
    sections = doc.sections
    for section in sections:
        section.top_margin = Inches(1)
        section.bottom_margin = Inches(1)
        section.left_margin = Inches(1)
        section.right_margin = Inches(1)
    
    # Add title
    title = doc.add_heading('NEWSPAPER PORTAL DEVELOPMENT PROJECT', 0)
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    
    # Add subtitle
    subtitle = doc.add_heading('14-Day Implementation Plan', level=1)
    subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
    
    # Add project overview
    doc.add_heading('PROJECT OVERVIEW', level=1)
    
    overview_table = doc.add_table(rows=6, cols=2)
    overview_table.style = 'Table Grid'
    
    overview_data = [
        ['Project Name:', 'Digital Newspaper Portal with Multi-City Support'],
        ['Technology Stack:', 'Django 5.2.6, Python 3.13, SQLite, HTML/CSS/JavaScript'],
        ['Duration:', '14 Working Days'],
        ['Total Hours:', '112 Hours (8 hours per day)'],
        ['Team Size:', '1-2 Developers'],
        ['Target Audience:', 'Newspaper Publishers, Media Organizations']
    ]
    
    for i, (key, value) in enumerate(overview_data):
        overview_table.cell(i, 0).text = key
        overview_table.cell(i, 1).text = value
        # Make first column bold
        for paragraph in overview_table.cell(i, 0).paragraphs:
            for run in paragraph.runs:
                run.bold = True
    
    # Add project phases
    doc.add_heading('PROJECT PHASES', level=1)
    
    phases = [
        ('Phase 1: Foundation (Days 1-3)', 'Project setup, database design, and admin interface'),
        ('Phase 2: Core Development (Days 4-7)', 'Views, templates, city pages, and article system'),
        ('Phase 3: Advanced Features (Days 8-11)', 'File uploads, PDF processing, archive system, and admin customization'),
        ('Phase 4: Optimization & Deployment (Days 12-14)', 'Responsive design, testing, and production deployment')
    ]
    
    for phase, description in phases:
        doc.add_heading(phase, level=2)
        doc.add_paragraph(description)
    
    # Add detailed daily plan
    doc.add_heading('DETAILED DAILY IMPLEMENTATION PLAN', level=1)
    
    daily_plans = [
        {
            'day': 'DAY 1: PROJECT SETUP AND ENVIRONMENT',
            'objectives': [
                'Set up development environment',
                'Initialize Django project',
                'Configure basic settings'
            ],
            'tasks': [
                'Create virtual environment and install dependencies',
                'Initialize Django project and create editions app',
                'Configure settings.py with installed apps and database',
                'Set up static files and media handling'
            ],
            'deliverables': [
                'Working Django environment',
                'Basic project structure',
                'Virtual environment activated'
            ]
        },
        {
            'day': 'DAY 2: DATABASE MODELS DESIGN',
            'objectives': [
                'Design core database models',
                'Create relationships between entities',
                'Implement model validation'
            ],
            'tasks': [
                'Create City, Issue, Page, and Article models',
                'Define model relationships and constraints',
                'Add model validation and slug generation',
                'Create custom upload paths for images'
            ],
            'deliverables': [
                'Complete model definitions',
                'Database relationships established',
                'Model validation rules'
            ]
        },
        {
            'day': 'DAY 3: DATABASE MIGRATIONS AND ADMIN',
            'objectives': [
                'Create and apply database migrations',
                'Set up Django admin interface',
                'Configure admin customization'
            ],
            'tasks': [
                'Generate and apply database migrations',
                'Register models in Django admin',
                'Customize admin interface with list displays and filters',
                'Add search functionality and bulk actions'
            ],
            'deliverables': [
                'Database tables created',
                'Admin interface functional',
                'Data entry capabilities'
            ]
        },
        {
            'day': 'DAY 4: BASIC VIEWS AND URLS',
            'objectives': [
                'Create basic views for the application',
                'Set up URL routing',
                'Implement homepage functionality'
            ],
            'tasks': [
                'Create homepage, city detail, and archive views',
                'Set up URL patterns and routing',
                'Implement slug-based navigation',
                'Create basic template structure'
            ],
            'deliverables': [
                'Working homepage',
                'URL routing system',
                'Basic template structure'
            ]
        },
        {
            'day': 'DAY 5: TEMPLATE SYSTEM AND STATIC FILES',
            'objectives': [
                'Create responsive HTML templates',
                'Implement CSS styling',
                'Set up static file handling'
            ],
            'tasks': [
                'Create base template and page templates',
                'Implement responsive CSS with grid layouts',
                'Configure static file handling',
                'Add mobile-first responsive design'
            ],
            'deliverables': [
                'Responsive templates',
                'Professional styling',
                'Static file configuration'
            ]
        },
        {
            'day': 'DAY 6: CITY DETAIL PAGES',
            'objectives': [
                'Implement city-specific pages',
                'Display newspaper issues',
                'Handle image galleries'
            ],
            'tasks': [
                'Create city detail view with issue display',
                'Implement image gallery with grid layout',
                'Add click-to-enlarge functionality',
                'Create navigation system'
            ],
            'deliverables': [
                'Functional city pages',
                'Image gallery system',
                'Navigation structure'
            ]
        },
        {
            'day': 'DAY 7: ARTICLE SYSTEM',
            'objectives': [
                'Create article management system',
                'Implement article display',
                'Add article categorization'
            ],
            'tasks': [
                'Enhance Article model with global/city-specific options',
                'Create article views and templates',
                'Implement content filtering and categorization',
                'Add article creation and editing forms'
            ],
            'deliverables': [
                'Article management system',
                'Article display functionality',
                'Content categorization'
            ]
        },
        {
            'day': 'DAY 8: FILE UPLOAD SYSTEM',
            'objectives': [
                'Implement file upload functionality',
                'Handle PDF processing',
                'Create upload forms'
            ],
            'tasks': [
                'Create multi-file upload forms',
                'Implement file validation and processing',
                'Add progress indication and error handling',
                'Create upload views and templates'
            ],
            'deliverables': [
                'File upload system',
                'PDF processing capability',
                'Upload validation'
            ]
        },
        {
            'day': 'DAY 9: PDF PROCESSING AND IMAGE HANDLING',
            'objectives': [
                'Implement PDF to image conversion',
                'Handle multiple file uploads',
                'Optimize image processing'
            ],
            'tasks': [
                'Integrate PyMuPDF for PDF processing',
                'Implement PDF to image conversion',
                'Add image optimization and resizing',
                'Create batch processing for multiple files'
            ],
            'deliverables': [
                'PDF processing system',
                'Image optimization',
                'Multi-file upload interface'
            ]
        },
        {
            'day': 'DAY 10: ARCHIVE SYSTEM',
            'objectives': [
                'Create newspaper archive functionality',
                'Implement search and filtering',
                'Add date-based navigation'
            ],
            'tasks': [
                'Create archive view with filtering options',
                'Implement city and date-based filtering',
                'Add pagination and search functionality',
                'Create archive navigation system'
            ],
            'deliverables': [
                'Archive functionality',
                'Search and filtering',
                'Navigation system'
            ]
        },
        {
            'day': 'DAY 11: ADMIN CUSTOMIZATION',
            'objectives': [
                'Enhance Django admin interface',
                'Add custom admin views',
                'Implement bulk operations'
            ],
            'tasks': [
                'Customize admin interface with enhanced displays',
                'Add custom admin views for bulk operations',
                'Implement bulk upload interface',
                'Create admin templates and forms'
            ],
            'deliverables': [
                'Enhanced admin interface',
                'Custom upload functionality',
                'Bulk operations'
            ]
        },
        {
            'day': 'DAY 12: RESPONSIVE DESIGN AND MOBILE OPTIMIZATION',
            'objectives': [
                'Optimize for mobile devices',
                'Implement responsive design',
                'Test cross-browser compatibility'
            ],
            'tasks': [
                'Implement mobile-first CSS',
                'Add touch-friendly interface elements',
                'Optimize images and performance',
                'Test across different devices and browsers'
            ],
            'deliverables': [
                'Mobile-responsive design',
                'Touch-friendly interface',
                'Performance optimization'
            ]
        },
        {
            'day': 'DAY 13: TESTING AND DEBUGGING',
            'objectives': [
                'Implement comprehensive testing',
                'Debug and fix issues',
                'Optimize performance'
            ],
            'tasks': [
                'Create unit tests for models and views',
                'Implement integration testing',
                'Perform performance testing and optimization',
                'Debug and fix any issues found'
            ],
            'deliverables': [
                'Comprehensive test suite',
                'Performance optimization',
                'Bug fixes and improvements'
            ]
        },
        {
            'day': 'DAY 14: DEPLOYMENT AND DOCUMENTATION',
            'objectives': [
                'Prepare for production deployment',
                'Create user documentation',
                'Implement backup systems'
            ],
            'tasks': [
                'Configure production settings',
                'Set up deployment environment',
                'Create user and admin documentation',
                'Implement backup and monitoring systems'
            ],
            'deliverables': [
                'Production-ready application',
                'Complete documentation',
                'Deployment guide'
            ]
        }
    ]
    
    # Add each day's plan
    for plan in daily_plans:
        doc.add_heading(plan['day'], level=2)
        
        # Add objectives
        doc.add_heading('Objectives:', level=3)
        for objective in plan['objectives']:
            p = doc.add_paragraph(objective, style='List Bullet')
        
        # Add tasks
        doc.add_heading('Tasks:', level=3)
        for task in plan['tasks']:
            p = doc.add_paragraph(task, style='List Bullet')
        
        # Add deliverables
        doc.add_heading('Deliverables:', level=3)
        for deliverable in plan['deliverables']:
            p = doc.add_paragraph(deliverable, style='List Bullet')
        
        doc.add_paragraph()  # Add space between days
    
    # Add technical specifications
    doc.add_heading('TECHNICAL SPECIFICATIONS', level=1)
    
    # Database schema
    doc.add_heading('Database Schema:', level=2)
    schema_table = doc.add_table(rows=5, cols=2)
    schema_table.style = 'Table Grid'
    
    schema_data = [
        ['Table', 'Fields'],
        ['City', 'id, name, slug, image'],
        ['Issue', 'id, city_id, date, created_at'],
        ['Page', 'id, issue_id, order, image'],
        ['Article', 'id, city_id, title, summary, body, image, is_global, created_at']
    ]
    
    for i, (table, fields) in enumerate(schema_data):
        schema_table.cell(i, 0).text = table
        schema_table.cell(i, 1).text = fields
        if i == 0:  # Header row
            for paragraph in schema_table.cell(i, 0).paragraphs:
                for run in paragraph.runs:
                    run.bold = True
            for paragraph in schema_table.cell(i, 1).paragraphs:
                for run in paragraph.runs:
                    run.bold = True
    
    # Key features
    doc.add_heading('Key Features:', level=2)
    features = [
        'Multi-city newspaper management',
        'PDF to image conversion',
        'Responsive design for all devices',
        'Admin interface for content management',
        'Archive system with search and filtering',
        'Article management system',
        'File upload system with validation',
        'Mobile-optimized interface'
    ]
    
    for feature in features:
        doc.add_paragraph(feature, style='List Bullet')
    
    # Dependencies
    doc.add_heading('Dependencies:', level=2)
    dependencies = [
        'Django 5.2.6 (Web framework)',
        'Pillow (Image processing)',
        'PyMuPDF (PDF processing)',
        'SQLite (Database)',
        'Python 3.13 (Programming language)'
    ]
    
    for dependency in dependencies:
        doc.add_paragraph(dependency, style='List Bullet')
    
    # Add project timeline
    doc.add_heading('PROJECT TIMELINE', level=1)
    
    timeline_table = doc.add_table(rows=5, cols=3)
    timeline_table.style = 'Table Grid'
    
    timeline_data = [
        ['Phase', 'Duration', 'Key Deliverables'],
        ['Phase 1: Foundation', 'Days 1-3', 'Database setup, Admin interface'],
        ['Phase 2: Core Development', 'Days 4-7', 'Basic functionality, Templates'],
        ['Phase 3: Advanced Features', 'Days 8-11', 'File uploads, Archive system'],
        ['Phase 4: Optimization', 'Days 12-14', 'Testing, Deployment, Documentation']
    ]
    
    for i, (phase, duration, deliverables) in enumerate(timeline_data):
        timeline_table.cell(i, 0).text = phase
        timeline_table.cell(i, 1).text = duration
        timeline_table.cell(i, 2).text = deliverables
        if i == 0:  # Header row
            for j in range(3):
                for paragraph in timeline_table.cell(i, j).paragraphs:
                    for run in paragraph.runs:
                        run.bold = True
    
    # Add maintenance section
    doc.add_heading('MAINTENANCE AND SUPPORT', level=1)
    
    doc.add_heading('Regular Maintenance Tasks:', level=2)
    maintenance_tasks = [
        'Database backups and optimization',
        'Image optimization and compression',
        'Security updates and patches',
        'Performance monitoring and optimization',
        'Content management and updates'
    ]
    
    for task in maintenance_tasks:
        doc.add_paragraph(task, style='List Bullet')
    
    doc.add_heading('Future Enhancements:', level=2)
    enhancements = [
        'User authentication and authorization',
        'Comment system for articles',
        'Social media integration',
        'Advanced search functionality',
        'API development for mobile apps',
        'Multi-language support'
    ]
    
    for enhancement in enhancements:
        doc.add_paragraph(enhancement, style='List Bullet')
    
    # Add project summary
    doc.add_heading('PROJECT SUMMARY', level=1)
    
    summary_table = doc.add_table(rows=6, cols=2)
    summary_table.style = 'Table Grid'
    
    summary_data = [
        ['Project Completion:', '14 Working Days'],
        ['Total Development Time:', '112 Hours (8 hours/day)'],
        ['Team Size:', '1-2 Developers'],
        ['Technology Stack:', 'Django, Python, HTML/CSS/JavaScript'],
        ['Target Completion:', 'End of Week 3'],
        ['Client Handover:', 'Complete documentation and training']
    ]
    
    for i, (key, value) in enumerate(summary_data):
        summary_table.cell(i, 0).text = key
        summary_table.cell(i, 1).text = value
        for paragraph in summary_table.cell(i, 0).paragraphs:
            for run in paragraph.runs:
                run.bold = True
    
    # Add footer
    doc.add_paragraph()
    doc.add_paragraph('This document outlines the complete 14-day implementation plan for the Newspaper Portal project.')
    doc.add_paragraph('All deliverables, timelines, and technical specifications are included for client review and approval.')
    
    return doc

def main():
    """Main function to create and save the document."""
    print("Creating professional Word document for Newspaper Portal project...")
    
    # Create the document
    doc = create_project_document()
    
    # Save the document
    filename = "Newspaper_Portal_Project_Plan.docx"
    doc.save(filename)
    
    print(f"Document created successfully: {filename}")
    print("This document is ready to be shared with the client.")
    print("\nDocument includes:")
    print("- 14-day detailed implementation plan")
    print("- Daily objectives, tasks, and deliverables")
    print("- Technical specifications")
    print("- Project timeline and phases")
    print("- Maintenance and support information")

if __name__ == "__main__":
    main()
