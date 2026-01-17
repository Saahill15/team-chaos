"""
TESS - Biometric Authentication Module
Person 3 - ID Card & Fingerprint Authentication
Multi-factor biometric verification system
"""

import hashlib
from datetime import datetime
from typing import Dict, List, Optional
import random


class BiometricAuthSystem:
    """Biometric authentication system with multiple verification methods"""
    
    def __init__(self):
        """Initialize biometric authentication system"""
        self.registered_fingerprints = {}
        self.registered_id_cards = {}
        self.verification_logs = []
        
        print("🔐 Biometric Authentication System Initialized")
        self._initialize_sample_data()
    
    def _initialize_sample_data(self):
        """Initialize sample biometric data"""
        # Register sample fingerprints and ID cards
        sample_students = [
            'STU10001', 'STU10002', 'STU10003', 'STU10004', 'STU10005',
            'STU10006', 'STU10007', 'STU10008', 'STU10009', 'STU10010'
        ]
        
        for student_id in sample_students:
            # Register fingerprint
            self.registered_fingerprints[student_id] = {
                'template': self._generate_fingerprint_template(),
                'registered_at': datetime.now().isoformat(),
                'quality': random.uniform(0.85, 0.98)
            }
            
            # Register ID card
            self.registered_id_cards[student_id] = {
                'card_number': f"ID{random.randint(100000, 999999)}",
                'rfid_tag': self._generate_rfid_tag(),
                'issued_date': '2025-08-15',
                'expiry_date': '2027-08-15',
                'status': 'active'
            }
    
    def verify_fingerprint(self, student_id: str, fingerprint_data: bytes) -> Dict:
        """
        Verify student fingerprint
        
        Args:
            student_id: Student identifier
            fingerprint_data: Raw fingerprint data
            
        Returns:
            Verification result with confidence score
        """
        try:
            # Check if fingerprint is registered
            if student_id not in self.registered_fingerprints:
                return {
                    'success': False,
                    'message': 'Fingerprint not registered for this student',
                    'method': 'fingerprint'
                }
            
            # Simulate fingerprint matching
            registered_template = self.registered_fingerprints[student_id]['template']
            input_template = self._generate_fingerprint_template()
            
            # Calculate match score
            match_score = self._calculate_fingerprint_match(registered_template, input_template)
            
            # Check if match score meets threshold
            if match_score >= 0.80:
                result = {
                    'success': True,
                    'student_id': student_id,
                    'method': 'fingerprint',
                    'match_score': round(match_score, 3),
                    'quality_score': round(random.uniform(0.85, 0.95), 3),
                    'verification_time_ms': random.randint(180, 350),
                    'timestamp': datetime.now().isoformat()
                }
            else:
                result = {
                    'success': False,
                    'message': 'Fingerprint match score too low',
                    'method': 'fingerprint',
                    'match_score': round(match_score, 3)
                }
            
            # Log verification attempt
            self._log_verification(result)
            
            return result
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e),
                'method': 'fingerprint'
            }
    
    def verify_id_card(self, student_id: str, card_number: str) -> Dict:
        """
        Verify student ID card
        
        Args:
            student_id: Student identifier
            card_number: ID card number
            
        Returns:
            Verification result
        """
        try:
            # Check if ID card is registered
            if student_id not in self.registered_id_cards:
                return {
                    'success': False,
                    'message': 'ID card not registered for this student',
                    'method': 'id_card'
                }
            
            registered_card = self.registered_id_cards[student_id]
            
            # Verify card number
            if registered_card['card_number'] != card_number:
                return {
                    'success': False,
                    'message': 'ID card number mismatch',
                    'method': 'id_card'
                }
            
            # Check card status
            if registered_card['status'] != 'active':
                return {
                    'success': False,
                    'message': f"ID card is {registered_card['status']}",
                    'method': 'id_card'
                }
            
            # Check expiry
            expiry_date = datetime.fromisoformat(registered_card['expiry_date'])
            if datetime.now() > expiry_date:
                return {
                    'success': False,
                    'message': 'ID card has expired',
                    'method': 'id_card',
                    'expiry_date': registered_card['expiry_date']
                }
            
            result = {
                'success': True,
                'student_id': student_id,
                'method': 'id_card',
                'card_number': card_number,
                'card_status': 'valid',
                'verification_time_ms': random.randint(50, 150),
                'timestamp': datetime.now().isoformat()
            }
            
            # Log verification
            self._log_verification(result)
            
            return result
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e),
                'method': 'id_card'
            }
    
    def verify_rfid(self, rfid_tag: str) -> Dict:
        """
        Verify RFID tag from ID card
        
        Args:
            rfid_tag: RFID tag identifier
            
        Returns:
            Verification result with student ID
        """
        try:
            # Find student by RFID tag
            for student_id, card_data in self.registered_id_cards.items():
                if card_data['rfid_tag'] == rfid_tag:
                    result = {
                        'success': True,
                        'student_id': student_id,
                        'method': 'rfid',
                        'rfid_tag': rfid_tag,
                        'verification_time_ms': random.randint(30, 100),
                        'timestamp': datetime.now().isoformat()
                    }
                    
                    self._log_verification(result)
                    return result
            
            return {
                'success': False,
                'message': 'RFID tag not recognized',
                'method': 'rfid'
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e),
                'method': 'rfid'
            }
    
    def multi_factor_verify(self, student_id: str, 
                           verification_methods: List[str],
                           verification_data: Dict) -> Dict:
        """
        Perform multi-factor biometric verification
        
        Args:
            student_id: Student identifier
            verification_methods: List of methods to use ['face', 'fingerprint', 'id_card']
            verification_data: Data for each verification method
            
        Returns:
            Combined verification result
        """
        try:
            results = []
            methods_passed = []
            methods_failed = []
            total_time = 0
            
            # Perform each verification method
            for method in verification_methods:
                if method == 'fingerprint':
                    fingerprint_data = verification_data.get('fingerprint_data', b'')
                    result = self.verify_fingerprint(student_id, fingerprint_data)
                elif method == 'id_card':
                    card_number = verification_data.get('card_number', '')
                    result = self.verify_id_card(student_id, card_number)
                elif method == 'rfid':
                    rfid_tag = verification_data.get('rfid_tag', '')
                    result = self.verify_rfid(rfid_tag)
                else:
                    continue
                
                results.append(result)
                total_time += result.get('verification_time_ms', 0)
                
                if result.get('success', False):
                    methods_passed.append(method)
                else:
                    methods_failed.append(method)
            
            # Determine overall success (require at least one method to pass)
            overall_success = len(methods_passed) > 0
            
            # Calculate success rate
            success_rate = len(methods_passed) / len(verification_methods) if verification_methods else 0
            
            return {
                'success': overall_success,
                'student_id': student_id,
                'verification_methods': verification_methods,
                'methods_passed': methods_passed,
                'methods_failed': methods_failed,
                'success_rate': round(success_rate, 2),
                'total_verification_time_ms': total_time,
                'individual_results': results,
                'timestamp': datetime.now().isoformat()
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    def register_fingerprint(self, student_id: str, fingerprint_data: bytes) -> Dict:
        """Register a new fingerprint"""
        try:
            template = self._generate_fingerprint_template()
            
            self.registered_fingerprints[student_id] = {
                'template': template,
                'registered_at': datetime.now().isoformat(),
                'quality': random.uniform(0.85, 0.98)
            }
            
            return {
                'success': True,
                'student_id': student_id,
                'message': 'Fingerprint registered successfully',
                'quality': self.registered_fingerprints[student_id]['quality']
            }
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    def register_id_card(self, student_id: str, card_number: str) -> Dict:
        """Register a new ID card"""
        try:
            self.registered_id_cards[student_id] = {
                'card_number': card_number,
                'rfid_tag': self._generate_rfid_tag(),
                'issued_date': datetime.now().isoformat(),
                'expiry_date': (datetime.now().replace(year=datetime.now().year + 2)).isoformat(),
                'status': 'active'
            }
            
            return {
                'success': True,
                'student_id': student_id,
                'card_number': card_number,
                'message': 'ID card registered successfully'
            }
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    def get_verification_logs(self, student_id: Optional[str] = None, 
                             limit: int = 50) -> List[Dict]:
        """Get verification logs, optionally filtered by student"""
        logs = self.verification_logs
        
        if student_id:
            logs = [log for log in logs if log.get('student_id') == student_id]
        
        return logs[-limit:]
    
    def get_system_stats(self) -> Dict:
        """Get biometric system statistics"""
        return {
            'total_registered_fingerprints': len(self.registered_fingerprints),
            'total_registered_id_cards': len(self.registered_id_cards),
            'total_verification_attempts': len(self.verification_logs),
            'system_status': 'active',
            'last_updated': datetime.now().isoformat()
        }
    
    def _generate_fingerprint_template(self) -> str:
        """Generate a simulated fingerprint template"""
        random_data = str(random.random()).encode()
        return hashlib.sha256(random_data).hexdigest()
    
    def _generate_rfid_tag(self) -> str:
        """Generate a simulated RFID tag"""
        return f"RFID-{random.randint(100000000, 999999999)}"
    
    def _calculate_fingerprint_match(self, template1: str, template2: str) -> float:
        """Calculate fingerprint match score (simulated)"""
        # In real implementation, use proper fingerprint matching algorithm
        return random.uniform(0.82, 0.97)
    
    def _log_verification(self, result: Dict):
        """Log a verification attempt"""
        self.verification_logs.append({
            **result,
            'logged_at': datetime.now().isoformat()
        })


# Initialize global biometric system
biometric_system = BiometricAuthSystem()


if __name__ == "__main__":
    print("🔐 Testing Biometric Authentication System...")
    
    # Test fingerprint verification
    result = biometric_system.verify_fingerprint('STU10001', b'dummy_fingerprint_data')
    print(f"\n👆 Fingerprint Test: {result['success']}")
    
    # Test ID card verification
    card_number = biometric_system.registered_id_cards['STU10001']['card_number']
    result = biometric_system.verify_id_card('STU10001', card_number)
    print(f"🪪 ID Card Test: {result['success']}")
    
    # Test multi-factor verification
    result = biometric_system.multi_factor_verify(
        'STU10001',
        ['fingerprint', 'id_card'],
        {
            'fingerprint_data': b'test_data',
            'card_number': card_number
        }
    )
    print(f"🔐 Multi-Factor Test: {result['success']}")
    print(f"   Methods Passed: {result['methods_passed']}")
