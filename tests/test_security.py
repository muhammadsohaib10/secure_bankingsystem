import unittest
from security.password_manager import PasswordManager
from security.session_manager import SessionManager
from utils.exceptions import ValidationError
from utils.validators import validate_amount, validate_email, validate_password

class SecurityTests(unittest.TestCase):
    def test_hash_and_verify(self):
        hashed=PasswordManager.hash_password("StrongPass1")
        self.assertNotEqual(hashed,"StrongPass1")
        self.assertTrue(PasswordManager.verify_password("StrongPass1",hashed))
        self.assertFalse(PasswordManager.verify_password("WrongPass1",hashed))
    def test_password_policy(self):
        validate_password("StrongPass1")
        with self.assertRaises(ValidationError): validate_password("weak")
    def test_registration_validation(self):
        self.assertEqual(validate_email("A@Example.com"),"a@example.com")
        with self.assertRaises(ValidationError): validate_email("not-an-email")
    def test_amount_validation(self):
        self.assertEqual(str(validate_amount("12.50")),"12.50")
        with self.assertRaises(ValidationError): validate_amount("0")
    def test_session_has_no_password(self):
        session=SessionManager(); session.login(1,"Ada","CUSTOMER")
        self.assertTrue(session.is_authenticated()); self.assertEqual(session.current_user().user_id,1)
        session.logout(); self.assertFalse(session.is_authenticated())

if __name__ == "__main__": unittest.main()
