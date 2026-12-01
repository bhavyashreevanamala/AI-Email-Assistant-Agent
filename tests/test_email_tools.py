import unittest

from email_tools import InvalidModelResponse, parse_json_response, validate_result


class EmailToolsTests(unittest.TestCase):
    def test_parses_json_inside_markdown_fence(self):
        result = parse_json_response('```json\n{"action":"categorize"}\n```')
        self.assertEqual(result["action"], "categorize")

    def test_rejects_invalid_json(self):
        with self.assertRaises(InvalidModelResponse):
            parse_json_response("not JSON")

    def test_validates_email_draft(self):
        result = validate_result(
            {"action": "new_email", "subject": "Request", "body": "Hello"}
        )
        self.assertEqual(result.subject, "Request")
        self.assertEqual(result.body, "Hello")

    def test_requires_subject_and_body(self):
        with self.assertRaises(InvalidModelResponse):
            validate_result({"action": "reply", "subject": "", "body": "Hello"})

    def test_rejects_model_that_ignores_manual_action(self):
        with self.assertRaises(InvalidModelResponse):
            validate_result(
                {"action": "reply", "subject": "Re", "body": "Hello"},
                requested_action="new_email",
            )

    def test_category_must_be_supported_and_have_reason(self):
        with self.assertRaises(InvalidModelResponse):
            validate_result(
                {"action": "categorize", "category": "School", "reason": "A message"}
            )

    def test_category_is_normalized(self):
        result = validate_result(
            {"action": "categorize", "category": "urgent", "reason": "Time-sensitive"}
        )
        self.assertEqual(result.category, "Urgent")

    def test_clarification_question_can_be_returned_instead_of_a_draft(self):
        result = validate_result(
            {
                "action": "new_email",
                "subject": "",
                "body": "",
                "clarifying_question": "Who should receive the email?",
            }
        )
        self.assertEqual(result.clarifying_question, "Who should receive the email?")


if __name__ == "__main__":
    unittest.main()
