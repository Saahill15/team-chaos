"""
Interactive ID Card Validator - Manual Testing
Console stays open for testing multiple IDs
"""

from id_card_validator import IDCardValidator


def print_header():
    print("\n" + "="*70)
    print("🎮 INTERACTIVE ID CARD VALIDATOR - MANUAL TESTING")
    print("="*70)


def print_menu():
    print("\n📚 Quick Test Cases:")
    print("   Valid: A101, A102, A103, A105, A110, A115, A120")
    print("   Suspended: A108")
    print("   Not Found: A999, A200, A500")
    print("   Invalid: B101, A1, A1234")
    print("\n💡 Commands:")
    print("   'list' - Show all students")
    print("   'help' - Show this menu")
    print("   'quit' or 'exit' - Close tester")


def show_all_students(validator):
    print("\n" + "="*70)
    print("📋 STUDENT DATABASE (20 Students)")
    print("="*70)
    
    for student_id in sorted(validator.database.keys()):
        info = validator.database[student_id]
        status_symbol = "✅" if info['status'] == 'active' else "❌"
        print(f"   {status_symbol} {student_id}: {info['name']:<20} {info['department']:>5} Year {info['year']} ({info['status']})")


def test_card_interactive(validator, qr_code):
    print("\n" + "-"*70)
    print(f"📱 Testing ID: {qr_code}")
    print("-"*70)
    
    result = validator.verify_id_card(qr_code, device_id="MANUAL_TEST")
    
    # Show steps
    print("\nValidation Steps:")
    for i, step in enumerate(result['steps'], 1):
        step_name = step['step'].replace('_', ' ').title()
        step_result = step['result']
        
        # Determine if step passed
        if 'valid' in step_result:
            passed = step_result['valid']
        elif 'readable' in step_result:
            passed = step_result['readable']
        else:
            passed = True
        
        symbol = "✓" if passed else "✗"
        color = "pass" if passed else "fail"
        print(f"   [{i}/4] {step_name:<25} {symbol}")
        
        if not passed and 'reason' in step_result:
            print(f"        Reason: {step_result['reason']}")
    
    # Show final result
    print("\n" + "="*70)
    if result['status'] == 'SUCCESS':
        print("✅ RESULT: ACCESS GRANTED")
        print(f"   Student: {result['student_info']['name']}")
        print(f"   Department: {result['student_info']['department']}")
        print(f"   Year: {result['student_info']['year']}")
        print(f"   Status: {result['student_info']['status']}")
    else:
        print("❌ RESULT: ACCESS DENIED")
        print(f"   Reason: {result['reason']}")
    print("="*70)


def main():
    print_header()
    
    validator = IDCardValidator()
    test_count = 0
    
    print_menu()
    
    print("\n" + "="*70)
    print("Ready to test! Enter a student ID to validate...")
    print("="*70)
    
    while True:
        try:
            user_input = input("\n👉 Enter ID (or command): ").strip()
            
            if not user_input:
                continue
            
            # Handle commands
            if user_input.lower() in ['quit', 'exit', 'q']:
                print("\n" + "="*70)
                summary = validator.get_validation_summary()
                print("📊 SESSION SUMMARY:")
                print(f"   Tests Run: {summary['total_validations']}")
                print(f"   Successful: {summary['successful']}")
                print(f"   Failed: {summary['failed']}")
                print(f"   Success Rate: {summary['success_rate']}")
                print("="*70)
                print("\n👋 Thank you for testing! Goodbye.\n")
                break
            
            elif user_input.lower() == 'list':
                show_all_students(validator)
                continue
            
            elif user_input.lower() in ['help', '?']:
                print_menu()
                continue
            
            # Test the ID
            test_card_interactive(validator, user_input)
            test_count += 1
            
        except KeyboardInterrupt:
            print("\n\n👋 Testing interrupted. Exiting...")
            break
        except Exception as e:
            print(f"\n❌ Error: {e}")
            print("Try again or type 'help' for instructions.")
    
    # Keep window open
    input("\nPress ENTER to close...")


if __name__ == "__main__":
    main()
