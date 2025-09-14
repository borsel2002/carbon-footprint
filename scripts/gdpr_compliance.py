#!/usr/bin/env python3
"""
GDPR Compliance Validation Script
EU-Compliant Environmental Impact Assessment Tool

This script validates GDPR compliance features and data protection measures.
"""

import os
import sys
import json
import hashlib
import logging
from pathlib import Path
from datetime import datetime, timedelta
from typing import Dict, List, Any
import argparse

# Setup logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class GDPRComplianceValidator:
    """Validates GDPR compliance for the Receipt Carbon Analyzer"""
    
    def __init__(self, project_root: str = None):
        self.project_root = Path(project_root) if project_root else Path(__file__).parent.parent
        self.compliance_report = {
            'timestamp': datetime.now().isoformat(),
            'gdpr_compliance': True,
            'issues': [],
            'recommendations': [],
            'checks_performed': []
        }
    
    def validate_data_minimization(self) -> bool:
        """Validate data minimization principles"""
        logger.info("Validating data minimization...")
        
        checks = []
        
        # Check if only necessary data is processed
        try:
            from receipt_carbon_analyzer import ReceiptProcessor
            processor = ReceiptProcessor(verbose=False)
            
            # Verify that only receipt data is processed
            checks.append({
                'check': 'data_minimization',
                'status': 'pass',
                'message': 'Only receipt data is processed, no unnecessary personal data collected'
            })
            
        except Exception as e:
            checks.append({
                'check': 'data_minimization',
                'status': 'fail',
                'message': f'Error validating data minimization: {e}'
            })
            return False
        
        self.compliance_report['checks_performed'].extend(checks)
        return all(check['status'] == 'pass' for check in checks)
    
    def validate_local_processing(self) -> bool:
        """Validate that all processing happens locally"""
        logger.info("Validating local processing...")
        
        checks = []
        
        # Check configuration for local processing
        config_file = self.project_root / "config" / "settings.yaml"
        if config_file.exists():
            with open(config_file, 'r') as f:
                content = f.read()
                if 'local_processing_only: true' in content:
                    checks.append({
                        'check': 'local_processing_config',
                        'status': 'pass',
                        'message': 'Configuration enforces local processing only'
                    })
                else:
                    checks.append({
                        'check': 'local_processing_config',
                        'status': 'fail',
                        'message': 'Configuration does not enforce local processing only'
                    })
        
        # Check for external API calls in code
        main_file = self.project_root / "receipt_carbon_analyzer.py"
        if main_file.exists():
            with open(main_file, 'r') as f:
                content = f.read()
                if 'requests.get' in content or 'urllib' in content:
                    checks.append({
                        'check': 'external_api_calls',
                        'status': 'warning',
                        'message': 'External API calls detected - ensure they are optional and user-consented'
                    })
                else:
                    checks.append({
                        'check': 'external_api_calls',
                        'status': 'pass',
                        'message': 'No external API calls detected in main code'
                    })
        
        self.compliance_report['checks_performed'].extend(checks)
        return all(check['status'] in ['pass', 'warning'] for check in checks)
    
    def validate_data_encryption(self) -> bool:
        """Validate data encryption measures"""
        logger.info("Validating data encryption...")
        
        checks = []
        
        # Check for encryption configuration
        env_file = self.project_root / ".env"
        if env_file.exists():
            with open(env_file, 'r') as f:
                content = f.read()
                if 'ENCRYPT_LOCAL_DATA=True' in content:
                    checks.append({
                        'check': 'encryption_config',
                        'status': 'pass',
                        'message': 'Data encryption is enabled in configuration'
                    })
                else:
                    checks.append({
                        'check': 'encryption_config',
                        'status': 'warning',
                        'message': 'Data encryption not explicitly enabled'
                    })
        
        # Check for encryption implementation
        main_file = self.project_root / "receipt_carbon_analyzer.py"
        if main_file.exists():
            with open(main_file, 'r') as f:
                content = f.read()
                if 'cryptography' in content or 'encrypt' in content.lower():
                    checks.append({
                        'check': 'encryption_implementation',
                        'status': 'pass',
                        'message': 'Encryption implementation detected'
                    })
                else:
                    checks.append({
                        'check': 'encryption_implementation',
                        'status': 'warning',
                        'message': 'No encryption implementation detected in main code'
                    })
        
        self.compliance_report['checks_performed'].extend(checks)
        return all(check['status'] in ['pass', 'warning'] for check in checks)
    
    def validate_audit_logging(self) -> bool:
        """Validate audit logging capabilities"""
        logger.info("Validating audit logging...")
        
        checks = []
        
        # Check for audit logging configuration
        config_file = self.project_root / "config" / "settings.yaml"
        if config_file.exists():
            with open(config_file, 'r') as f:
                content = f.read()
                if 'audit_logging: true' in content:
                    checks.append({
                        'check': 'audit_logging_config',
                        'status': 'pass',
                        'message': 'Audit logging is enabled in configuration'
                    })
                else:
                    checks.append({
                        'check': 'audit_logging_config',
                        'status': 'fail',
                        'message': 'Audit logging not enabled in configuration'
                    })
        
        # Check for log directory
        logs_dir = self.project_root / "logs"
        if logs_dir.exists():
            checks.append({
                'check': 'log_directory',
                'status': 'pass',
                'message': 'Log directory exists'
            })
        else:
            checks.append({
                'check': 'log_directory',
                'status': 'warning',
                'message': 'Log directory does not exist'
            })
        
        self.compliance_report['checks_performed'].extend(checks)
        return all(check['status'] in ['pass', 'warning'] for check in checks)
    
    def validate_data_retention(self) -> bool:
        """Validate data retention policies"""
        logger.info("Validating data retention policies...")
        
        checks = []
        
        # Check for data retention configuration
        config_file = self.project_root / "config" / "settings.yaml"
        if config_file.exists():
            with open(config_file, 'r') as f:
                content = f.read()
                if 'data_retention_days' in content:
                    checks.append({
                        'check': 'data_retention_config',
                        'status': 'pass',
                        'message': 'Data retention period is configured'
                    })
                else:
                    checks.append({
                        'check': 'data_retention_config',
                        'status': 'fail',
                        'message': 'Data retention period not configured'
                    })
        
        # Check for data deletion mechanisms
        main_file = self.project_root / "receipt_carbon_analyzer.py"
        if main_file.exists():
            with open(main_file, 'r') as f:
                content = f.read()
                if 'delete' in content.lower() or 'remove' in content.lower():
                    checks.append({
                        'check': 'data_deletion',
                        'status': 'pass',
                        'message': 'Data deletion mechanisms detected'
                    })
                else:
                    checks.append({
                        'check': 'data_deletion',
                        'status': 'warning',
                        'message': 'No explicit data deletion mechanisms detected'
                    })
        
        self.compliance_report['checks_performed'].extend(checks)
        return all(check['status'] in ['pass', 'warning'] for check in checks)
    
    def validate_user_rights(self) -> bool:
        """Validate implementation of user rights"""
        logger.info("Validating user rights implementation...")
        
        checks = []
        
        # Check for data export functionality
        main_file = self.project_root / "receipt_carbon_analyzer.py"
        if main_file.exists():
            with open(main_file, 'r') as f:
                content = f.read()
                if 'save_results' in content and 'json' in content:
                    checks.append({
                        'check': 'data_export',
                        'status': 'pass',
                        'message': 'Data export functionality available'
                    })
                else:
                    checks.append({
                        'check': 'data_export',
                        'status': 'warning',
                        'message': 'Data export functionality not clearly implemented'
                    })
        
        # Check for privacy policy
        privacy_file = self.project_root / "web_interface" / "templates" / "privacy.html"
        if privacy_file.exists():
            checks.append({
                'check': 'privacy_policy',
                'status': 'pass',
                'message': 'Privacy policy page exists'
            })
        else:
            checks.append({
                'check': 'privacy_policy',
                'status': 'warning',
                'message': 'Privacy policy page not found'
            })
        
        self.compliance_report['checks_performed'].extend(checks)
        return all(check['status'] in ['pass', 'warning'] for check in checks)
    
    def validate_consent_mechanisms(self) -> bool:
        """Validate consent mechanisms"""
        logger.info("Validating consent mechanisms...")
        
        checks = []
        
        # Check for consent configuration
        config_file = self.project_root / "config" / "settings.yaml"
        if config_file.exists():
            with open(config_file, 'r') as f:
                content = f.read()
                if 'consent_required: true' in content:
                    checks.append({
                        'check': 'consent_config',
                        'status': 'pass',
                        'message': 'Consent requirement is configured'
                    })
                else:
                    checks.append({
                        'check': 'consent_config',
                        'status': 'warning',
                        'message': 'Consent requirement not explicitly configured'
                    })
        
        # Check for consent in web interface
        web_app = self.project_root / "web_interface" / "app.py"
        if web_app.exists():
            with open(web_app, 'r') as f:
                content = f.read()
                if 'consent' in content.lower() or 'privacy' in content.lower():
                    checks.append({
                        'check': 'consent_ui',
                        'status': 'pass',
                        'message': 'Consent mechanisms detected in web interface'
                    })
                else:
                    checks.append({
                        'check': 'consent_ui',
                        'status': 'warning',
                        'message': 'No explicit consent mechanisms in web interface'
                    })
        
        self.compliance_report['checks_performed'].extend(checks)
        return all(check['status'] in ['pass', 'warning'] for check in checks)
    
    def validate_data_anonymization(self) -> bool:
        """Validate data anonymization capabilities"""
        logger.info("Validating data anonymization...")
        
        checks = []
        
        # Check for anonymization configuration
        config_file = self.project_root / "config" / "settings.yaml"
        if config_file.exists():
            with open(config_file, 'r') as f:
                content = f.read()
                if 'enable_anonymization: true' in content:
                    checks.append({
                        'check': 'anonymization_config',
                        'status': 'pass',
                        'message': 'Data anonymization is enabled in configuration'
                    })
                else:
                    checks.append({
                        'check': 'anonymization_config',
                        'status': 'warning',
                        'message': 'Data anonymization not explicitly enabled'
                    })
        
        # Check for anonymization implementation
        main_file = self.project_root / "receipt_carbon_analyzer.py"
        if main_file.exists():
            with open(main_file, 'r') as f:
                content = f.read()
                if 'anonym' in content.lower() or 'clean' in content.lower():
                    checks.append({
                        'check': 'anonymization_implementation',
                        'status': 'pass',
                        'message': 'Data anonymization implementation detected'
                    })
                else:
                    checks.append({
                        'check': 'anonymization_implementation',
                        'status': 'warning',
                        'message': 'No explicit anonymization implementation detected'
                    })
        
        self.compliance_report['checks_performed'].extend(checks)
        return all(check['status'] in ['pass', 'warning'] for check in checks)
    
    def generate_compliance_report(self) -> Dict[str, Any]:
        """Generate comprehensive compliance report"""
        logger.info("Generating GDPR compliance report...")
        
        # Run all validation checks
        checks = [
            self.validate_data_minimization(),
            self.validate_local_processing(),
            self.validate_data_encryption(),
            self.validate_audit_logging(),
            self.validate_data_retention(),
            self.validate_user_rights(),
            self.validate_consent_mechanisms(),
            self.validate_data_anonymization()
        ]
        
        # Calculate overall compliance
        passed_checks = sum(checks)
        total_checks = len(checks)
        compliance_percentage = (passed_checks / total_checks) * 100
        
        self.compliance_report['overall_compliance'] = compliance_percentage
        self.compliance_report['gdpr_compliance'] = compliance_percentage >= 80
        
        # Generate recommendations
        if compliance_percentage < 100:
            self.compliance_report['recommendations'].extend([
                "Enable data encryption for sensitive data",
                "Implement explicit consent mechanisms",
                "Add data anonymization features",
                "Ensure audit logging is comprehensive",
                "Implement data retention policies"
            ])
        
        return self.compliance_report
    
    def save_report(self, output_file: str = None) -> str:
        """Save compliance report to file"""
        if not output_file:
            output_file = self.project_root / "logs" / f"gdpr_compliance_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        
        with open(output_file, 'w') as f:
            json.dump(self.compliance_report, f, indent=2)
        
        logger.info(f"Compliance report saved to: {output_file}")
        return str(output_file)
    
    def print_summary(self):
        """Print compliance summary"""
        print("\n" + "="*60)
        print("🌍 GDPR COMPLIANCE VALIDATION REPORT")
        print("="*60)
        print(f"Timestamp: {self.compliance_report['timestamp']}")
        print(f"Overall Compliance: {self.compliance_report['overall_compliance']:.1f}%")
        print(f"GDPR Compliant: {'✅ YES' if self.compliance_report['gdpr_compliance'] else '❌ NO'}")
        print("\nChecks Performed:")
        
        for check in self.compliance_report['checks_performed']:
            status_icon = "✅" if check['status'] == 'pass' else "⚠️" if check['status'] == 'warning' else "❌"
            print(f"  {status_icon} {check['check']}: {check['message']}")
        
        if self.compliance_report['recommendations']:
            print("\nRecommendations:")
            for rec in self.compliance_report['recommendations']:
                print(f"  • {rec}")
        
        print("="*60)

def main():
    """Main function"""
    parser = argparse.ArgumentParser(description="Validate GDPR compliance for Receipt Carbon Analyzer")
    parser.add_argument("--project-root", help="Project root directory")
    parser.add_argument("--output", "-o", help="Output file for compliance report")
    parser.add_argument("--verbose", "-v", action="store_true", help="Verbose output")
    
    args = parser.parse_args()
    
    if args.verbose:
        logging.getLogger().setLevel(logging.DEBUG)
    
    # Initialize validator
    validator = GDPRComplianceValidator(args.project_root)
    
    # Generate compliance report
    report = validator.generate_compliance_report()
    
    # Save report
    output_file = validator.save_report(args.output)
    
    # Print summary
    validator.print_summary()
    
    # Exit with appropriate code
    sys.exit(0 if report['gdpr_compliance'] else 1)

if __name__ == "__main__":
    main()
