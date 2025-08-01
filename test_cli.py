# test_cli.py

import unittest
from unittest.mock import patch, Mock
from cli import fetch_info, save_as_pdf
import requests  # Import requests here for exception class


class TestCLI(unittest.TestCase):

    @patch("cli.requests.get")
    def test_fetch_info_full_success(self, mock_get):
        html_content = """
            <html>
                <head><title>Test Title</title></head>
                <body>
                    <a href="page.html">Link</a>
                    <a href="#section">Skip This</a>
                    <a href="javascript:void(0)">JS Link</a>
                    <img src="image.jpg" />
                </body>
            </html>
        """
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.headers = {"Content-Type": "text/html", "Server": "TestServer"}
        mock_response.text = html_content
        mock_get.return_value = mock_response

        result = fetch_info("http://example.com")

        self.assertIsInstance(result, list)
        self.assertTrue(any("Test Title" in line for line in result))
        self.assertTrue(any("page.html" in line for line in result))
        self.assertTrue(any("image.jpg" in line for line in result))
        self.assertFalse(any("javascript:" in line for line in result))

    @patch("cli.requests.get")
    def test_fetch_info_handles_error(self, mock_get):
        mock_get.side_effect = requests.RequestException("Network failure")
        result = fetch_info("http://fail.com")
        self.assertIsNone(result)

    @patch("cli.FPDF.output")
    @patch("cli.FPDF.multi_cell")
    @patch("cli.FPDF.set_font")
    @patch("cli.FPDF.add_page")
    def test_save_as_pdf_success(self, mock_add_page, mock_set_font, mock_multi_cell, mock_output):
        content = ["Line 1", "Line 2"]
        save_as_pdf(content, "test_output.pdf")

        mock_add_page.assert_called_once()
        mock_set_font.assert_called_once_with("Arial", size=12)
        self.assertEqual(mock_multi_cell.call_count, len(content))
        mock_output.assert_called_once_with("test_output.pdf")

    def test_save_as_pdf_empty(self):
        with patch("builtins.print") as mock_print:
            save_as_pdf([], "empty.pdf")
            mock_print.assert_any_call("[!] No content to save.")

    @patch("cli.requests.get")
    def test_content_lines_starts_empty(self, mock_get):
        html = "<html><head><title>Start Test</title></head><body></body></html>"
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.headers = {"Server": "MockServer"}
        mock_response.text = html
        mock_get.return_value = mock_response

        result = fetch_info("http://check.com")
        self.assertIsInstance(result, list)
        self.assertTrue(result[0].startswith("[+] Title:"))


if __name__ == "__main__":
    unittest.main()
