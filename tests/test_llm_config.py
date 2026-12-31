"""Regression checks for private project-local AI configuration."""

import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from optimization_solver.llm_config import LLMConfig
from optimization_solver.question_assistant import InterpretationError, QuestionAssistant

PROJECT_ENV_FILE = LLMConfig.ENV_FILE


class LLMConfigTests(unittest.TestCase):
    """Exercise configuration without a real key, provider or network request."""

    # // Function Name : setUp
    # // Description   : Isolate the environment and private configuration file.
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 01/01/2027
    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.env_file = Path(directory.name) / ".env"
        environment = patch.dict(os.environ, {}, clear=True)
        environment.start()
        self.addCleanup(environment.stop)
        local_file = patch.object(LLMConfig, "ENV_FILE", self.env_file)
        local_file.start()
        self.addCleanup(local_file.stop)

    # // Function Name : write_config
    # // Description   : Write test-only settings to a temporary file.
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 01/01/2027
    def write_config(self):
        self.env_file.write_text(
            '# Local credentials\n'
            'OM_LLM_API_KEY="test-secret"\n'
            "export OM_LLM_MODEL='file-model'\n"
            'OM_LLM_BASE_URL="https://provider.example/v1"\n'
            'UNRELATED_SETTING="must-not-be-exported"\n',
            encoding="utf-8",
        )

    # // Function Name : test_project_file_location
    # // Description   : Do not search the current directory or a parent folder.
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 01/01/2027
    def test_project_file_location(self):
        self.assertEqual(PROJECT_ENV_FILE, Path(__file__).resolve().parents[1] / ".env")
        self.write_config()
        previous = Path.cwd()
        with TemporaryDirectory() as elsewhere:
            try:
                os.chdir(elsewhere)
                Path(".env").write_text("OM_LLM_MODEL=wrong-file\n", encoding="utf-8")
                self.assertEqual(LLMConfig.read().model, "file-model")
            finally:
                os.chdir(previous)

    # // Function Name : test_file_only
    # // Description   : Enable AI from quotes and comments without changing os.environ.
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 01/01/2027
    def test_file_only(self):
        self.write_config()
        config = LLMConfig.read()
        self.assertTrue(QuestionAssistant.configured())
        self.assertEqual(config.api_key, "test-secret")
        self.assertEqual(config.model, "file-model")
        self.assertEqual(config.base_url, "https://provider.example/v1")
        self.assertNotIn("test-secret", repr(config))
        self.assertEqual(dict(os.environ), {})

    # // Function Name : test_process_priority
    # // Description   : Respect explicit values and explicit blank disable controls.
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 01/01/2027
    def test_process_priority(self):
        self.write_config()
        with patch.dict(os.environ, {"OM_LLM_MODEL": " process-model "}):
            self.assertEqual(LLMConfig.read().model, "process-model")
            self.assertEqual(LLMConfig.read().api_key, "test-secret")
        with patch.dict(os.environ, {"OM_LLM_API_KEY": ""}):
            self.assertFalse(QuestionAssistant.configured())

    # // Function Name : test_missing_configuration
    # // Description   : Missing or incomplete files retain the manual workspace.
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 01/01/2027
    def test_missing_configuration(self):
        self.assertFalse(QuestionAssistant.configured())
        self.env_file.write_text("OM_LLM_MODEL=file-model\n", encoding="utf-8")
        self.assertFalse(QuestionAssistant.configured())
        self.assertEqual(LLMConfig.read().base_url, LLMConfig.DEFAULT_BASE_URL)
        with patch("optimization_solver.question_assistant.urlopen") as transport:
            with self.assertRaisesRegex(InterpretationError, "OM_LLM_API_KEY"):
                QuestionAssistant._request([])
            transport.assert_not_called()

    # // Function Name : test_invalid_file
    # // Description   : A malformed file cannot stop manual solving.
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 01/01/2027
    def test_invalid_file(self):
        self.env_file.write_bytes(b"\xff\xfe\x00")
        self.assertFalse(QuestionAssistant.configured())
        with patch.dict(os.environ, {"OM_LLM_API_KEY": "env-key", "OM_LLM_MODEL": "env-model"}):
            self.assertTrue(QuestionAssistant.configured())

    # // Function Name : test_quoted_values_not_executed
    # // Description   : Never execute shell syntax or expand unrelated variables.
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 01/01/2027
    def test_quoted_values_not_executed(self):
        self.env_file.write_text(
            'OM_LLM_API_KEY="literal-${OTHER}-$(echo test)"\n'
            'OM_LLM_MODEL="file-model"\n',
            encoding="utf-8",
        )
        with patch.dict(os.environ, {"OTHER": "private"}):
            self.assertEqual(LLMConfig.read().api_key, "literal-${OTHER}-$(echo test)")

    # // Function Name : test_file_changes
    # // Description   : Do not retain stale credentials after file replacement or removal.
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 01/01/2027
    def test_file_changes(self):
        self.write_config()
        self.assertTrue(QuestionAssistant.configured())
        self.env_file.write_text(
            "OM_LLM_API_KEY=new-key\nOM_LLM_MODEL=new-model\n", encoding="utf-8"
        )
        self.assertEqual(LLMConfig.read().model, "new-model")
        self.env_file.unlink()
        self.assertFalse(QuestionAssistant.configured())

    # // Function Name : test_file_configures_transport
    # // Description   : The same file powers the availability check and HTTP request.
    # // Author        : Aditya Bhaskar Sanap
    # // Date          : 01/01/2027
    def test_file_configures_transport(self):
        self.write_config()
        with patch("optimization_solver.question_assistant.urlopen") as transport:
            transport.return_value.__enter__.return_value.read.return_value = (
                b'{"choices":[{"message":{"content":"{}"}}]}'
            )
            self.assertTrue(QuestionAssistant.configured())
            self.assertEqual(QuestionAssistant._request([]), "{}")
            request = transport.call_args.args[0]
            self.assertEqual(request.full_url, "https://provider.example/v1/chat/completions")
            self.assertEqual(request.get_header("Authorization"), "Bearer test-secret")
            self.assertEqual(json.loads(request.data)["model"], "file-model")


if __name__ == "__main__":
    unittest.main()
