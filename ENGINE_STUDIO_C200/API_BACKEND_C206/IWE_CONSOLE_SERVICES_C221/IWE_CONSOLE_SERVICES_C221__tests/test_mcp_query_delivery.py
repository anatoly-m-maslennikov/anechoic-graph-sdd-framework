import csv
import tempfile
from pathlib import Path
from unittest import TestCase
from unittest.mock import patch

from ENGINE_STUDIO_C200.API_BACKEND_C206.mcp_query_delivery import (
    QueryDeliveryError,
    _compact,
    deliver_mcp_result,
    iwe_result,
)


class McpQueryDeliveryTests(TestCase):
    @staticmethod
    def matrix_at_size(size):
        for count in range(size):
            for suffix in ("", "x"):
                result = {
                    "query_id": "exchange",
                    "columns": [{"name": "n", "type": "unknown", "has_values": True}],
                    "column_count": 1,
                    "rows": [["é" * count + suffix]],
                    "row_count": 1,
                    "source_row_count": 1,
                    "offset": 0,
                    "page_size": 1,
                    "has_more": False,
                }
                if len(_compact(result)) == size:
                    return result
        raise AssertionError("matrix size unavailable")

    @staticmethod
    def receipt(root):
        return {"root": str(root), "instance": "instance"}

    def test_4095_utf8_matrix_is_inline_without_file_write(self):
        result = self.matrix_at_size(4095)
        with tempfile.TemporaryDirectory() as temporary, patch(
            "ENGINE_STUDIO_C200.API_BACKEND_C206.mcp_query_delivery.write_utf8_artifact"
        ) as writer:
            reply = deliver_mcp_result(result["query_id"], result, self.receipt(Path(temporary)))
        self.assertEqual(reply, result)
        writer.assert_not_called()

    def test_4096_utf8_matrix_is_only_a_csv_reference(self):
        result = self.matrix_at_size(4096)
        with tempfile.TemporaryDirectory() as temporary:
            reply = deliver_mcp_result(result["query_id"], result, self.receipt(Path(temporary)))
            path = Path(temporary, reply["result_file"]["path"])
            self.assertTrue(path.is_file())
        self.assertEqual(set(reply), {"result_file"})
        self.assertEqual(reply["result_file"]["format"], "csv")

    def test_oversized_iwe_matrix_is_unchanged_without_file_write(self):
        result = self.matrix_at_size(4096)
        with patch(
            "ENGINE_STUDIO_C200.API_BACKEND_C206.mcp_query_delivery.write_utf8_artifact"
        ) as writer:
            reply = iwe_result("exchange", result)
        self.assertIs(reply, result)
        writer.assert_not_called()

    def test_large_csv_is_complete_and_bad_receipt_fails_closed(self):
        result = self.matrix_at_size(4096)
        result["columns"] = [{"name": "text", "type": "unknown", "has_values": True}]
        result["rows"] = [["é" * 128] for _ in range(1200)]
        with tempfile.TemporaryDirectory() as temporary:
            reply = deliver_mcp_result("exchange", result, self.receipt(Path(temporary)))
            path = Path(temporary, reply["result_file"]["path"])
            self.assertGreater(path.stat().st_size, 256 * 1024)
            with path.open(encoding="utf-8", newline="") as stream:
                self.assertEqual(len(list(csv.reader(stream))), 1201)
        with self.assertRaises(QueryDeliveryError):
            deliver_mcp_result("exchange", result, {})
