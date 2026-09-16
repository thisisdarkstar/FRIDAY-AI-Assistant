"""
Tests for Phase 2: Email Engine and Document Alteration Tools
"""

import os
import tempfile
import unittest
from unittest.mock import MagicMock, patch
import docx
import openpyxl
import pandas as pd
import pypdf

from backend.tools.email_engine import send_email, read_emails
from backend.tools.documents import (
    merge_pdf_documents,
    split_pdf_document,
    append_to_word_document,
    append_spreadsheet_rows,
)


class TestEmailEngine(unittest.TestCase):
    def test_send_email_fallback_when_unconfigured(self):
        with patch.dict(os.environ, {}, clear=True):
            res = send_email(
                to="test@example.com",
                subject="Project Update",
                body="Hello, here is the report."
            )
            self.assertTrue(res.get("success"))
            self.assertEqual(res.get("action"), "draft_in_browser")
            self.assertIn("mail.google.com", res.get("url", ""))

    @patch("smtplib.SMTP")
    def test_send_email_smtp_mock(self, mock_smtp_cls):
        mock_server = MagicMock()
        mock_smtp_cls.return_value.__enter__.return_value = mock_server

        with patch.dict(os.environ, {
            "SMTP_HOST": "smtp.example.com",
            "SMTP_PORT": "587",
            "SMTP_USER": "agent@example.com",
            "SMTP_PASS": "secret123"
        }):
            res = send_email(
                to="recipient@example.com",
                subject="Direct SMTP Test",
                body="Direct transmission",
                attachments=[]
            )
            self.assertTrue(res.get("success"))
            self.assertEqual(res.get("delivery_mode"), "direct_smtp")
            mock_server.starttls.assert_called_once()
            mock_server.login.assert_called_once_with("agent@example.com", "secret123")
            mock_server.sendmail.assert_called_once()


class TestDocumentAlterations(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.mkdtemp()

    def tearDown(self):
        import shutil
        shutil.rmtree(self.temp_dir, ignore_errors=True)

    def _create_dummy_pdf(self, path: str, num_pages: int = 1):
        writer = pypdf.PdfWriter()
        for _ in range(num_pages):
            writer.add_blank_page(width=72, height=72)
        with open(path, "wb") as f:
            writer.write(f)

    def test_merge_and_split_pdf(self):
        pdf1 = os.path.join(self.temp_dir, "p1.pdf")
        pdf2 = os.path.join(self.temp_dir, "p2.pdf")
        merged_pdf = os.path.join(self.temp_dir, "merged.pdf")

        self._create_dummy_pdf(pdf1, num_pages=2)
        self._create_dummy_pdf(pdf2, num_pages=1)

        # 1. Merge
        merge_res = merge_pdf_documents([pdf1, pdf2], merged_pdf)
        self.assertTrue(merge_res.get("success"), merge_res.get("error"))
        self.assertTrue(os.path.exists(merged_pdf))

        reader = pypdf.PdfReader(merged_pdf)
        self.assertEqual(len(reader.pages), 3)

        # 2. Split
        split_res = split_pdf_document(merged_pdf, page_ranges=["1-2", "3"], output_dir=self.temp_dir)
        self.assertTrue(split_res.get("success"), split_res.get("error"))
        created = split_res.get("created_files", [])
        self.assertEqual(len(created), 2)

        reader_part1 = pypdf.PdfReader(created[0])
        self.assertEqual(len(reader_part1.pages), 2)
        reader_part2 = pypdf.PdfReader(created[1])
        self.assertEqual(len(reader_part2.pages), 1)

    def test_append_to_word_document(self):
        doc_path = os.path.join(self.temp_dir, "sample.docx")
        initial_doc = docx.Document()
        initial_doc.add_heading("Initial Heading", level=1)
        initial_doc.add_paragraph("First paragraph.")
        initial_doc.save(doc_path)

        res = append_to_word_document(
            file_path=doc_path,
            content="- Bullet Item 1\n- Bullet Item 2\nRegular additional text",
            heading="Appended Section"
        )
        self.assertTrue(res.get("success"), res.get("error"))

        # Verify modified content
        loaded_doc = docx.Document(doc_path)
        texts = [p.text for p in loaded_doc.paragraphs]
        self.assertIn("Bullet Item 1", texts)
        self.assertIn("Regular additional text", texts)

    def test_append_spreadsheet_rows_csv(self):
        csv_path = os.path.join(self.temp_dir, "data.csv")
        df = pd.DataFrame([{"name": "Alice", "score": 90}])
        df.to_csv(csv_path, index=False)

        res = append_spreadsheet_rows(
            file_path=csv_path,
            rows_data=[{"name": "Bob", "score": 85}, {"name": "Charlie", "score": 95}]
        )
        self.assertTrue(res.get("success"), res.get("error"))

        updated_df = pd.read_csv(csv_path)
        self.assertEqual(len(updated_df), 3)
        self.assertEqual(updated_df.iloc[1]["name"], "Bob")
        self.assertEqual(updated_df.iloc[2]["score"], 95)

    def test_append_spreadsheet_rows_xlsx(self):
        xlsx_path = os.path.join(self.temp_dir, "data.xlsx")
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.append(["item", "price"])
        ws.append(["Widget", 10])
        wb.save(xlsx_path)

        res = append_spreadsheet_rows(
            file_path=xlsx_path,
            rows_data=[{"item": "Gadget", "price": 25}]
        )
        self.assertTrue(res.get("success"), res.get("error"))

        updated_wb = openpyxl.load_workbook(xlsx_path)
        ws_updated = updated_wb.active
        rows = list(ws_updated.iter_rows(values_only=True))
        self.assertEqual(len(rows), 3)
        self.assertEqual(rows[2], ("Gadget", 25))


if __name__ == "__main__":
    unittest.main()
