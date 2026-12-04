import os, tempfile, unittest
from database import init_db
from chatbot import get_answer

class ChatbotTests(unittest.TestCase):
    def test_seed_faq(self):
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, "test.db")
            init_db(path)
            answer, matched = get_answer("How can I apply for admission?", path)
            self.assertTrue(matched)
            self.assertIn("admission", answer.lower())

if __name__ == "__main__":
    unittest.main()
