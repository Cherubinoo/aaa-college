#!/usr/bin/env python3
"""
Test Email Configuration
Run this to verify email settings are working correctly
"""

import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime

# Email configuration
SENDER_EMAIL = "delightcherubino@gmail.com"
SENDER_PASSWORD = "lorgpavncabzprby"
ADMIN_EMAIL = "953623243023@ritrjpm.ac.in"
CANDIDATE_EMAIL = "953623243097@ritrjpm.ac.in"
SMTP_SERVER = "smtp.gmail.com"
SMTP_PORT = 587

def test_admin_email():
    """Test sending email to admin"""
    try:
        print("=" * 60)
        print("Testing Admin Email Configuration...")
        print("=" * 60)
        
        # Create message
        msg = MIMEMultipart()
        msg['From'] = f"Exam System <{SENDER_EMAIL}>"
        msg['To'] = ADMIN_EMAIL
        msg['Subject'] = "🧪 TEST: Email Configuration Check"
        
        body = f"""
╔══════════════════════════════════════════════════╗
║           EMAIL CONFIGURATION TEST               ║
╚══════════════════════════════════════════════════╝

This is a test email to verify the email configuration.

✅ If you received this email, the configuration is working correctly!

Configuration Details:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Sender Email: {SENDER_EMAIL}
SMTP Server: {SMTP_SERVER}
SMTP Port: {SMTP_PORT}
Admin Email: {ADMIN_EMAIL}
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Test Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

This test confirms that:
1. Gmail App Password is correct
2. SMTP connection is working
3. TLS encryption is enabled
4. Email delivery is successful

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
System: Exam Management & Monitoring
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
"""
        
        msg.attach(MIMEText(body, 'plain', 'utf-8'))
        
        # Send email
        print(f"\n📧 Connecting to {SMTP_SERVER}:{SMTP_PORT}...")
        with smtplib.SMTP(SMTP_SERVER, SMTP_PORT) as server:
            print("🔒 Starting TLS encryption...")
            server.starttls()
            
            print(f"🔑 Logging in as {SENDER_EMAIL}...")
            server.login(SENDER_EMAIL, SENDER_PASSWORD)
            
            print(f"📨 Sending test email to {ADMIN_EMAIL}...")
            server.send_message(msg)
        
        print("\n" + "=" * 60)
        print("✅ SUCCESS! Admin email sent successfully!")
        print("=" * 60)
        print(f"\n✉️  Check inbox: {ADMIN_EMAIL}")
        print("📬 Email should arrive within 1-2 minutes")
        return True
        
    except smtplib.SMTPAuthenticationError:
        print("\n❌ AUTHENTICATION FAILED!")
        print("   - Check email address is correct")
        print("   - Verify app password (no spaces)")
        print("   - Password: lorgpavncabzprby")
        return False
        
    except smtplib.SMTPException as e:
        print(f"\n❌ SMTP ERROR: {e}")
        return False
        
    except Exception as e:
        print(f"\n❌ ERROR: {e}")
        return False

def test_candidate_email():
    """Test sending email to candidate"""
    try:
        print("\n" + "=" * 60)
        print("Testing Candidate Email Configuration...")
        print("=" * 60)
        
        # Create message
        msg = MIMEMultipart()
        msg['From'] = f"Exam System <{SENDER_EMAIL}>"
        msg['To'] = CANDIDATE_EMAIL
        msg['Subject'] = "🧪 TEST: Exam Result Notification"
        
        body = f"""
╔══════════════════════════════════════════════════╗
║        TEST RESULT NOTIFICATION                  ║
╚══════════════════════════════════════════════════╝

Dear Student,

This is a test email to verify candidate result notifications.

✅ If you received this email, result notifications will work!

📝 SAMPLE EXAM RESULTS:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Exam: Test Configuration Check
Score: 100/100
Percentage: 100%
Grade: A+ (Excellent)
Status: PASSED ✅
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

🎉 Congratulations on passing the test!

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Test Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
System: Exam Management & Monitoring
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

This is an automated test notification.

Best regards,
Exam System
"""
        
        msg.attach(MIMEText(body, 'plain', 'utf-8'))
        
        # Send email
        print(f"\n📧 Connecting to {SMTP_SERVER}:{SMTP_PORT}...")
        with smtplib.SMTP(SMTP_SERVER, SMTP_PORT) as server:
            print("🔒 Starting TLS encryption...")
            server.starttls()
            
            print(f"🔑 Logging in as {SENDER_EMAIL}...")
            server.login(SENDER_EMAIL, SENDER_PASSWORD)
            
            print(f"📨 Sending test email to {CANDIDATE_EMAIL}...")
            server.send_message(msg)
        
        print("\n" + "=" * 60)
        print("✅ SUCCESS! Candidate email sent successfully!")
        print("=" * 60)
        print(f"\n✉️  Check inbox: {CANDIDATE_EMAIL}")
        print("📬 Email should arrive within 1-2 minutes")
        return True
        
    except Exception as e:
        print(f"\n❌ ERROR: {e}")
        return False

def main():
    """Run all email tests"""
    print("\n")
    print("╔══════════════════════════════════════════════════╗")
    print("║     EMAIL CONFIGURATION TEST SUITE               ║")
    print("╚══════════════════════════════════════════════════╝")
    print("\nThis script will test:")
    print("  1. Admin notification emails")
    print("  2. Candidate result emails")
    print("\nUsing:")
    print(f"  • Sender: {SENDER_EMAIL}")
    print(f"  • Admin: {ADMIN_EMAIL}")
    print(f"  • Candidate: {CANDIDATE_EMAIL}")
    print("\n" + "=" * 60)
    
    # Test admin email
    admin_success = test_admin_email()
    
    # Test candidate email
    if admin_success:
        candidate_success = test_candidate_email()
    else:
        candidate_success = False
        print("\n⏭️  Skipping candidate email test due to admin test failure")
    
    # Summary
    print("\n\n" + "=" * 60)
    print("TEST SUMMARY")
    print("=" * 60)
    print(f"Admin Email: {'✅ PASSED' if admin_success else '❌ FAILED'}")
    print(f"Candidate Email: {'✅ PASSED' if candidate_success else '❌ FAILED'}")
    print("=" * 60)
    
    if admin_success and candidate_success:
        print("\n🎉 ALL TESTS PASSED!")
        print("✅ Email system is configured correctly")
        print("✅ Ready to send notifications")
    else:
        print("\n⚠️  SOME TESTS FAILED")
        print("\nTroubleshooting:")
        print("1. Check .env file has correct credentials")
        print("2. Password should be: lorgpavncabzprby (no spaces)")
        print("3. Verify Gmail allows app passwords")
        print("4. Check internet connection")
    
    print("\n")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⚠️  Test interrupted by user")
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")
