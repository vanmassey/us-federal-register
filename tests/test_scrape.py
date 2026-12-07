import unittest

from scrape import normalize


class NormalizeTests(unittest.TestCase):
    def test_normalizes_and_sorts_documents(self):
        result = normalize(
            {
                "results": [
                    {"document_number": "old", "publication_date": "2026-01-01", "agencies": []},
                    {
                        "document_number": "new",
                        "publication_date": "2026-02-01",
                        "title": "New rule",
                        "agencies": [{"name": "Agency", "slug": "agency", "extra": "ignored"}],
                    },
                ]
            }
        )
        self.assertEqual(
            [document["document_number"] for document in result["documents"]],
            ["new", "old"],
        )
        self.assertEqual(result["documents"][0]["agencies"], [{"name": "Agency", "slug": "agency"}])

    def test_rejects_unexpected_response(self):
        with self.assertRaisesRegex(ValueError, "results list"):
            normalize({})


if __name__ == "__main__":
    unittest.main()
