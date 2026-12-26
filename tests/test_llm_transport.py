"""Exercise provider transport and user-safe error reporting without API access."""

import io
import json
import os
import socket
import ssl
import unittest
from http.client import RemoteDisconnected
from unittest.mock import MagicMock, patch
from urllib.error import HTTPError, URLError

from optimization_solver.question_assistant import (
    AssistantPanel,
    InterpretationError,
    QuestionAssistant,
)


class LLMTransportTests(unittest.TestCase):
    """Check the OpenAI-compatible request path and deterministic fallback."""

    ENV = {
        "OM_LLM_API_KEY": "test-secret",
        "OM_LLM_MODEL": "test-model",
        "OM_LLM_BASE_URL": "https://provider.example/v1",
    }

    MESSAGES = [{"role": "user", "content": "Minimize x^2"}]
    TRANSPORT = "optimization_solver.question_assistant.urlopen"

    # // Function Name : test_success
    # // Description   : Check the JSON completion contract and request headers.
    # // Author        : Aditya Bhaskar Sanap
    # // Input         : self
    # // Output        : None
    # // Date          : 26/12/2026
    def test_success(self):
        content = json.dumps(
            {"question": "Minimize x^2", "methods": ["bisection"], "missing": []}
        )
        response = MagicMock()
        response.read.return_value = json.dumps(
            {"choices": [{"message": {"content": content}, "finish_reason": "stop"}]}
        ).encode()
        with patch.dict(os.environ, self.ENV, clear=True):
            with patch(self.TRANSPORT) as transport:
                transport.return_value.__enter__.return_value = response
                result = QuestionAssistant().interpret("Minimize x^2", 2)
                request = transport.call_args.args[0]
                self.assertEqual(result.methods, ("bisection",))
                self.assertEqual(request.full_url, "https://provider.example/v1/chat/completions")
                self.assertEqual(request.get_header("Authorization"), "Bearer test-secret")
                self.assertEqual(request.get_header("Accept"), "application/json")
                self.assertIn("IntelligentOptimizationSolver", request.get_header("User-agent"))
                self.assertEqual(transport.call_args.kwargs["timeout"], 45)
                body = json.loads(request.data)
                self.assertEqual(body["model"], "test-model")
                self.assertEqual(body["response_format"], {"type": "json_object"})
                self.assertEqual(body["messages"][-1]["content"], "Minimize x^2")

    # // Function Name : test_http_status
    # // Description   : Preserve useful status codes without exposing provider text.
    # // Author        : Aditya Bhaskar Sanap
    # // Input         : self
    # // Output        : None
    # // Date          : 26/12/2026
    def test_http_status(self):
        for status in (400, 401, 403, 404, 413, 429, 500, 503):
            with self.subTest(status=status):
                body = io.BytesIO(b"test-secret private provider response")
                error = HTTPError("https://provider.example", status, "test-secret", {}, body)
                with patch.dict(os.environ, self.ENV, clear=True):
                    with patch(self.TRANSPORT, side_effect=error):
                        with self.assertRaisesRegex(InterpretationError, f"HTTP {status}") as raised:
                            QuestionAssistant._request(self.MESSAGES)
                self.assertNotIn("test-secret", str(raised.exception))
                self.assertTrue(body.closed)

    # // Function Name : test_network_diagnostics
    # // Description   : Distinguish TLS, DNS, timeouts and dropped connections.
    # // Author        : Aditya Bhaskar Sanap
    # // Input         : self
    # // Output        : None
    # // Date          : 26/12/2026
    def test_network_diagnostics(self):
        cases = [
            (URLError(ssl.SSLCertVerificationError("test-secret")), "TLS"),
            (URLError(socket.gaierror("test-secret")), "DNS"),
            (URLError(TimeoutError("test-secret")), "timed out"),
            (TimeoutError("test-secret"), "timed out"),
            (RemoteDisconnected("test-secret"), "connect"),
            (URLError("test-secret"), "connect"),
        ]
        for error, expected in cases:
            with self.subTest(error=type(error).__name__):
                with patch.dict(os.environ, self.ENV, clear=True):
                    with patch(self.TRANSPORT, side_effect=error):
                        with self.assertRaisesRegex(InterpretationError, expected) as raised:
                            QuestionAssistant._request(self.MESSAGES)
                self.assertNotIn("test-secret", str(raised.exception))

    # // Function Name : test_invalid_completions
    # // Description   : Prevent truncated or malformed provider replies from reaching solvers.
    # // Author        : Aditya Bhaskar Sanap
    # // Input         : self
    # // Output        : None
    # // Date          : 26/12/2026
    def test_invalid_completions(self):
        cases = [
            (b"test-secret invalid JSON", "invalid completion"),
            (b'{"choices":[]}', "invalid completion"),
            (b'{"choices":[null]}', "invalid completion"),
            (b'{"choices":[{"message":{"content":null}}]}', "empty interpretation"),
            (b'{"choices":[{"finish_reason":"length"}]}', "token limit"),
            (b"x" * 262145, "large response"),
        ]
        for raw, expected in cases:
            with self.subTest(expected=expected):
                with patch.dict(os.environ, self.ENV, clear=True):
                    with patch(self.TRANSPORT) as transport:
                        transport.return_value.__enter__.return_value.read.return_value = raw
                        with self.assertRaisesRegex(InterpretationError, expected) as raised:
                            QuestionAssistant._request(self.MESSAGES)
                self.assertNotIn("test-secret", str(raised.exception))

    # // Function Name : test_invalid_configuration
    # // Description   : Reject incomplete or unsafe endpoint settings before network I/O.
    # // Author        : Aditya Bhaskar Sanap
    # // Input         : self
    # // Output        : None
    # // Date          : 26/12/2026
    def test_invalid_configuration(self):
        cases = [
            ({**self.ENV, "OM_LLM_API_KEY": " "}, "OM_LLM_API_KEY"),
            ({**self.ENV, "OM_LLM_BASE_URL": "http://provider.example"}, "HTTPS"),
            ({**self.ENV, "OM_LLM_BASE_URL": "https://test-secret@provider.example"}, "HTTPS"),
        ]
        for settings, expected in cases:
            with self.subTest(expected=expected):
                with patch.dict(os.environ, settings, clear=True):
                    with patch(self.TRANSPORT) as transport:
                        with self.assertRaisesRegex(InterpretationError, expected):
                            QuestionAssistant._request(self.MESSAGES)
                        transport.assert_not_called()

    # // Function Name : test_full_completion_url
    # // Description   : Avoid appending chat/completions twice.
    # // Author        : Aditya Bhaskar Sanap
    # // Input         : self
    # // Output        : None
    # // Date          : 26/12/2026
    def test_full_completion_url(self):
        url = "https://provider.example/v1/chat/completions"
        settings = {**self.ENV, "OM_LLM_BASE_URL": url}
        with patch.dict(os.environ, settings, clear=True):
            with patch(self.TRANSPORT) as transport:
                transport.return_value.__enter__.return_value.read.return_value = (
                    b'{"choices":[{"message":{"content":"{}"}}]}'
                )
                self.assertEqual(QuestionAssistant._request(self.MESSAGES), "{}")
                self.assertEqual(transport.call_args.args[0].full_url, url)

    # // Function Name : test_panel_and_router_fallback
    # // Description   : Display safe diagnostics in both UI entry points.
    # // Author        : Aditya Bhaskar Sanap
    # // Input         : self
    # // Output        : None
    # // Date          : 26/12/2026
    def test_panel_and_router_fallback(self):
        with patch.dict(os.environ, self.ENV, clear=True):
            with patch.object(QuestionAssistant, "interpret") as interpret:
                interpret.side_effect = InterpretationError("AI provider HTTP 429: Rate limit.")
                with patch("optimization_solver.question_assistant.monotonic", return_value=100):
                    for router in (False, True):
                        st = MagicMock()
                        st.session_state = {}
                        st.text_area.return_value = "Minimize x^2"
                        st.button.return_value = True
                        if router:
                            AssistantPanel.route(st, ("One", "Two", "Three", "Four", "Five"))
                        else:
                            result = AssistantPanel.render(st, "Minimize x^2", 2, "test")
                            self.assertEqual(result, ("Minimize x^2", ()))
                        self.assertIn("HTTP 429", st.warning.call_args.args[0])
                        self.assertIn("manual input", st.warning.call_args.args[0])


if __name__ == "__main__":
    unittest.main()
