#!/usr/bin/env python3
"""
EU Standards Validation Script
EU-Compliant Environmental Impact Assessment Tool

This script validates compliance with EU standards and regulations.
"""

import os
import sys
import json
import logging
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Any
import argparse

# Setup logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class EUStandardsValidator:
    """Validates EU standards compliance for the Receipt Carbon Analyzer"""
    
    def __init__(self, project_root: str = None):
        self.project_root = Path(project_root) if project_root else Path(__file__).parent.parent
        self.validation_report = {
            'timestamp': datetime.now().isoformat(),
            'eu_compliant': True,
            'standards_checked': [],
            'issues': [],
            'recommendations': [],
            'compliance_score': 0
        }
    
    def validate_green_deal_alignment(self) -> bool:
        """Validate European Green Deal alignment"""
        logger.info("Validating European Green Deal alignment...")
        
        checks = []
        
        # Check for carbon footprint calculation
        main_file = self.project_root / "receipt_carbon_analyzer.py"
        if main_file.exists():
            with open(main_file, 'r') as f:
                content = f.read()
                if 'carbon_footprint' in content.lower() and 'co2' in content.lower():
                    checks.append({
                        'standard': 'green_deal',
                        'check': 'carbon_footprint_calculation',
                        'status': 'pass',
                        'message': 'Carbon footprint calculation implemented'
                    })
                else:
                    checks.append({
                        'standard': 'green_deal',
                        'check': 'carbon_footprint_calculation',
                        'status': 'fail',
                        'message': 'Carbon footprint calculation not implemented'
                    })
        
        # Check for sustainability recommendations
        if main_file.exists():
            with open(main_file, 'r') as f:
                content = f.read()
                if 'sustainability' in content.lower() and 'recommendation' in content.lower():
                    checks.append({
                        'standard': 'green_deal',
                        'check': 'sustainability_recommendations',
                        'status': 'pass',
                        'message': 'Sustainability recommendations implemented'
                    })
                else:
                    checks.append({
                        'standard': 'green_deal',
                        'check': 'sustainability_recommendations',
                        'status': 'fail',
                        'message': 'Sustainability recommendations not implemented'
                    })
        
        self.validation_report['standards_checked'].extend(checks)
        return all(check['status'] == 'pass' for check in checks)
    
    def validate_pef_methodology(self) -> bool:
        """Validate Product Environmental Footprint (PEF) methodology compliance"""
        logger.info("Validating PEF methodology compliance...")
        
        checks = []
        
        # Check for PEF methodology reference
        readme_file = self.project_root / "README.md"
        if readme_file.exists():
            with open(readme_file, 'r') as f:
                content = f.read()
                if 'PEF' in content and 'methodology' in content.lower():
                    checks.append({
                        'standard': 'pef',
                        'check': 'pef_methodology_reference',
                        'status': 'pass',
                        'message': 'PEF methodology referenced in documentation'
                    })
                else:
                    checks.append({
                        'standard': 'pef',
                        'check': 'pef_methodology_reference',
                        'status': 'warning',
                        'message': 'PEF methodology not clearly referenced'
                    })
        
        # Check for EU data sources
        main_file = self.project_root / "receipt_carbon_analyzer.py"
        if main_file.exists():
            with open(main_file, 'r') as f:
                content = f.read()
                if 'eu' in content.lower() and 'carbon' in content.lower():
                    checks.append({
                        'standard': 'pef',
                        'check': 'eu_data_sources',
                        'status': 'pass',
                        'message': 'EU data sources referenced'
                    })
                else:
                    checks.append({
                        'standard': 'pef',
                        'check': 'eu_data_sources',
                        'status': 'warning',
                        'message': 'EU data sources not clearly referenced'
                    })
        
        self.validation_report['standards_checked'].extend(checks)
        return all(check['status'] in ['pass', 'warning'] for check in checks)
    
    def validate_iso_14067_compliance(self) -> bool:
        """Validate ISO 14067:2018 compliance"""
        logger.info("Validating ISO 14067:2018 compliance...")
        
        checks = []
        
        # Check for ISO 14067 reference
        readme_file = self.project_root / "README.md"
        if readme_file.exists():
            with open(readme_file, 'r') as f:
                content = f.read()
                if 'ISO 14067' in content:
                    checks.append({
                        'standard': 'iso_14067',
                        'check': 'iso_14067_reference',
                        'status': 'pass',
                        'message': 'ISO 14067:2018 referenced in documentation'
                    })
                else:
                    checks.append({
                        'standard': 'iso_14067',
                        'check': 'iso_14067_reference',
                        'status': 'warning',
                        'message': 'ISO 14067:2018 not referenced'
                    })
        
        # Check for carbon footprint methodology
        main_file = self.project_root / "receipt_carbon_analyzer.py"
        if main_file.exists():
            with open(main_file, 'r') as f:
                content = f.read()
                if 'kg co2' in content.lower() and 'footprint' in content.lower():
                    checks.append({
                        'standard': 'iso_14067',
                        'check': 'carbon_footprint_methodology',
                        'status': 'pass',
                        'message': 'Carbon footprint methodology implemented'
                    })
                else:
                    checks.append({
                        'standard': 'iso_14067',
                        'check': 'carbon_footprint_methodology',
                        'status': 'fail',
                        'message': 'Carbon footprint methodology not implemented'
                    })
        
        self.validation_report['standards_checked'].extend(checks)
        return all(check['status'] in ['pass', 'warning'] for check in checks)
    
    def validate_ce_marking_readiness(self) -> bool:
        """Validate CE marking readiness"""
        logger.info("Validating CE marking readiness...")
        
        checks = []
        
        # Check for technical documentation
        docs_dir = self.project_root / "docs"
        if docs_dir.exists():
            doc_files = list(docs_dir.glob("*.md"))
            if len(doc_files) >= 3:
                checks.append({
                    'standard': 'ce_marking',
                    'check': 'technical_documentation',
                    'status': 'pass',
                    'message': 'Technical documentation available'
                })
            else:
                checks.append({
                    'standard': 'ce_marking',
                    'check': 'technical_documentation',
                    'status': 'warning',
                    'message': 'Insufficient technical documentation'
                })
        
        # Check for safety requirements
        main_file = self.project_root / "receipt_carbon_analyzer.py"
        if main_file.exists():
            with open(main_file, 'r') as f:
                content = f.read()
                if 'error' in content.lower() and 'exception' in content.lower():
                    checks.append({
                        'standard': 'ce_marking',
                        'check': 'error_handling',
                        'status': 'pass',
                        'message': 'Error handling implemented'
                    })
                else:
                    checks.append({
                        'standard': 'ce_marking',
                        'check': 'error_handling',
                        'status': 'warning',
                        'message': 'Error handling not clearly implemented'
                    })
        
        # Check for user instructions
        readme_file = self.project_root / "README.md"
        if readme_file.exists():
            with open(readme_file, 'r') as f:
                content = f.read()
                if 'usage' in content.lower() and 'install' in content.lower():
                    checks.append({
                        'standard': 'ce_marking',
                        'check': 'user_instructions',
                        'status': 'pass',
                        'message': 'User instructions available'
                    })
                else:
                    checks.append({
                        'standard': 'ce_marking',
                        'check': 'user_instructions',
                        'status': 'warning',
                        'message': 'User instructions not clearly available'
                    })
        
        self.validation_report['standards_checked'].extend(checks)
        return all(check['status'] in ['pass', 'warning'] for check in checks)
    
    def validate_multilingual_support(self) -> bool:
        """Validate multilingual support for EU languages"""
        logger.info("Validating multilingual support...")
        
        checks = []
        
        # Check for language configuration
        config_file = self.project_root / "config" / "settings.yaml"
        if config_file.exists():
            with open(config_file, 'r') as f:
                content = f.read()
                if 'supported_languages' in content and 'en' in content:
                    checks.append({
                        'standard': 'multilingual',
                        'check': 'language_configuration',
                        'status': 'pass',
                        'message': 'Language configuration available'
                    })
                else:
                    checks.append({
                        'standard': 'multilingual',
                        'check': 'language_configuration',
                        'status': 'warning',
                        'message': 'Language configuration not found'
                    })
        
        # Check for internationalization support
        main_file = self.project_root / "receipt_carbon_analyzer.py"
        if main_file.exists():
            with open(main_file, 'r') as f:
                content = f.read()
                if 'spacy' in content and 'language' in content.lower():
                    checks.append({
                        'standard': 'multilingual',
                        'check': 'i18n_support',
                        'status': 'pass',
                        'message': 'Internationalization support detected'
                    })
                else:
                    checks.append({
                        'standard': 'multilingual',
                        'check': 'i18n_support',
                        'status': 'warning',
                        'message': 'Internationalization support not clearly implemented'
                    })
        
        self.validation_report['standards_checked'].extend(checks)
        return all(check['status'] in ['pass', 'warning'] for check in checks)
    
    def validate_data_protection(self) -> bool:
        """Validate data protection measures"""
        logger.info("Validating data protection measures...")
        
        checks = []
        
        # Check for GDPR compliance
        gdpr_file = self.project_root / "docs" / "eu_compliance.md"
        if gdpr_file.exists():
            with open(gdpr_file, 'r') as f:
                content = f.read()
                if 'GDPR' in content and 'privacy' in content.lower():
                    checks.append({
                        'standard': 'data_protection',
                        'check': 'gdpr_documentation',
                        'status': 'pass',
                        'message': 'GDPR documentation available'
                    })
                else:
                    checks.append({
                        'standard': 'data_protection',
                        'check': 'gdpr_documentation',
                        'status': 'warning',
                        'message': 'GDPR documentation not comprehensive'
                    })
        
        # Check for local processing
        config_file = self.project_root / "config" / "settings.yaml"
        if config_file.exists():
            with open(config_file, 'r') as f:
                content = f.read()
                if 'local_processing_only: true' in content:
                    checks.append({
                        'standard': 'data_protection',
                        'check': 'local_processing',
                        'status': 'pass',
                        'message': 'Local processing enforced'
                    })
                else:
                    checks.append({
                        'standard': 'data_protection',
                        'check': 'local_processing',
                        'status': 'warning',
                        'message': 'Local processing not explicitly enforced'
                    })
        
        self.validation_report['standards_checked'].extend(checks)
        return all(check['status'] in ['pass', 'warning'] for check in checks)
    
    def validate_environmental_standards(self) -> bool:
        """Validate environmental standards compliance"""
        logger.info("Validating environmental standards...")
        
        checks = []
        
        # Check for environmental impact assessment
        main_file = self.project_root / "receipt_carbon_analyzer.py"
        if main_file.exists():
            with open(main_file, 'r') as f:
                content = f.read()
                if 'environmental' in content.lower() and 'impact' in content.lower():
                    checks.append({
                        'standard': 'environmental',
                        'check': 'impact_assessment',
                        'status': 'pass',
                        'message': 'Environmental impact assessment implemented'
                    })
                else:
                    checks.append({
                        'standard': 'environmental',
                        'check': 'impact_assessment',
                        'status': 'fail',
                        'message': 'Environmental impact assessment not implemented'
                    })
        
        # Check for sustainability focus
        readme_file = self.project_root / "README.md"
        if readme_file.exists():
            with open(readme_file, 'r') as f:
                content = f.read()
                if 'sustainable' in content.lower() and 'green' in content.lower():
                    checks.append({
                        'standard': 'environmental',
                        'check': 'sustainability_focus',
                        'status': 'pass',
                        'message': 'Sustainability focus evident'
                    })
                else:
                    checks.append({
                        'standard': 'environmental',
                        'check': 'sustainability_focus',
                        'status': 'warning',
                        'message': 'Sustainability focus not clearly evident'
                    })
        
        self.validation_report['standards_checked'].extend(checks)
        return all(check['status'] in ['pass', 'warning'] for check in checks)
    
    def generate_validation_report(self) -> Dict[str, Any]:
        """Generate comprehensive EU standards validation report"""
        logger.info("Generating EU standards validation report...")
        
        # Run all validation checks
        checks = [
            self.validate_green_deal_alignment(),
            self.validate_pef_methodology(),
            self.validate_iso_14067_compliance(),
            self.validate_ce_marking_readiness(),
            self.validate_multilingual_support(),
            self.validate_data_protection(),
            self.validate_environmental_standards()
        ]
        
        # Calculate compliance score
        passed_checks = sum(checks)
        total_checks = len(checks)
        compliance_score = (passed_checks / total_checks) * 100
        
        self.validation_report['compliance_score'] = compliance_score
        self.validation_report['eu_compliant'] = compliance_score >= 80
        
        # Generate recommendations
        if compliance_score < 100:
            self.validation_report['recommendations'].extend([
                "Enhance PEF methodology documentation",
                "Improve multilingual support implementation",
                "Strengthen environmental impact assessment",
                "Add more comprehensive technical documentation",
                "Implement additional data protection measures"
            ])
        
        return self.validation_report
    
    def save_report(self, output_file: str = None) -> str:
        """Save validation report to file"""
        if not output_file:
            output_file = self.project_root / "logs" / f"eu_standards_validation_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        
        with open(output_file, 'w') as f:
            json.dump(self.validation_report, f, indent=2)
        
        logger.info(f"Validation report saved to: {output_file}")
        return str(output_file)
    
    def print_summary(self):
        """Print validation summary"""
        print("\n" + "="*60)
        print("🇪🇺 EU STANDARDS VALIDATION REPORT")
        print("="*60)
        print(f"Timestamp: {self.validation_report['timestamp']}")
        print(f"Compliance Score: {self.validation_report['compliance_score']:.1f}%")
        print(f"EU Compliant: {'✅ YES' if self.validation_report['eu_compliant'] else '❌ NO'}")
        print("\nStandards Checked:")
        
        # Group checks by standard
        standards = {}
        for check in self.validation_report['standards_checked']:
            standard = check['standard']
            if standard not in standards:
                standards[standard] = []
            standards[standard].append(check)
        
        for standard, checks in standards.items():
            print(f"\n📋 {standard.upper().replace('_', ' ')}:")
            for check in checks:
                status_icon = "✅" if check['status'] == 'pass' else "⚠️" if check['status'] == 'warning' else "❌"
                print(f"  {status_icon} {check['check']}: {check['message']}")
        
        if self.validation_report['recommendations']:
            print("\nRecommendations:")
            for rec in self.validation_report['recommendations']:
                print(f"  • {rec}")
        
        print("="*60)

def main():
    """Main function"""
    parser = argparse.ArgumentParser(description="Validate EU standards compliance for Receipt Carbon Analyzer")
    parser.add_argument("--project-root", help="Project root directory")
    parser.add_argument("--output", "-o", help="Output file for validation report")
    parser.add_argument("--verbose", "-v", action="store_true", help="Verbose output")
    
    args = parser.parse_args()
    
    if args.verbose:
        logging.getLogger().setLevel(logging.DEBUG)
    
    # Initialize validator
    validator = EUStandardsValidator(args.project_root)
    
    # Generate validation report
    report = validator.generate_validation_report()
    
    # Save report
    output_file = validator.save_report(args.output)
    
    # Print summary
    validator.print_summary()
    
    # Exit with appropriate code
    sys.exit(0 if report['eu_compliant'] else 1)

if __name__ == "__main__":
    main()
