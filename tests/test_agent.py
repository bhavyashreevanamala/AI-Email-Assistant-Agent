import unittest

from agent import process_request
from email_tools import InvalidModelResponse
from prompts import SYSTEM_PROMPT, USER_PROMPT


class FakeResponse:
    def __init__(self, content):
        self.content = content


class FakeRunnable:
    def __init__(self, response):
        self.response = response
        self.inputs = None

    def invoke(self, inputs):
        self.inputs = inputs
        return FakeResponse(self.response)


class AgentTests(unittest.TestCase):
    def test_prompt_template_treats_json_example_as_literal_text(self):
        from langchain_core.prompts import ChatPromptTemplate

        prompt = ChatPromptTemplate.from_messages(
            [("system", SYSTEM_PROMPT), ("human", USER_PROMPT)]
        )
        messages = prompt.invoke(
            {"instruction": "Write a sample email", "requested_action": "auto"}
        ).to_messages()
        self.assertIn('"action"', messages[0].content)

    def test_uses_fake_model_and_returns_validated_result(self):
        fake = FakeRunnable(
            '{"action":"new_email","subject":"Leave request",'
            '"body":"Hello [Recipient], may I take leave tomorrow?"}'
        )
        result = process_request("I am sick", runnable=fake)
        self.assertEqual(result.action, "new_email")
        self.assertEqual(fake.inputs["instruction"], "I am sick")
        self.assertEqual(fake.inputs["requested_action"], "auto")

    def test_empty_instruction_fails_before_model_call(self):
        with self.assertRaises(ValueError):
            process_request("  ", runnable=FakeRunnable("{}"))

    def test_invalid_model_output_is_not_returned(self):
        fake = FakeRunnable('{"action":"new_email","subject":"","body":""}')
        with self.assertRaises(InvalidModelResponse):
            process_request("Write an email", runnable=fake)


if __name__ == "__main__":
    unittest.main()
