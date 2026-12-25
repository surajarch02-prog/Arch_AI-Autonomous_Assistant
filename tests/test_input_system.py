import os
import tempfile
import unittest

from arch_ai.queue import InputQueue
from arch_ai.validation import (
    MAX_BYTES, InputError, read_input_file, validate_json, validate_text,
)


class ValidationTests(unittest.TestCase):
    def test_accepts_text_and_json(self):
        self.assertEqual(validate_text("नमस्ते"), "नमस्ते")
        self.assertEqual(validate_json('{"a": 1}'), '{"a":1}')

    def test_rejects_bad_input(self):
        for text in ("", "   ", "a\x00b", "x" * (MAX_BYTES + 1), "\ud800"):
            with self.subTest(text=text[:10]), self.assertRaises(InputError):
                validate_text(text)

    def test_rejects_bad_json(self):
        deep = "[" * 40 + "]" * 40
        wide = "[" + ",".join(["1"] * 6000) + "]"
        for text in ("{", '{"a":1,"a":2}', "NaN", "1e999", deep, wide, '"\\ud800"'):
            with self.subTest(text=text[:10]), self.assertRaises(InputError):
                validate_json(text)

    def test_files(self):
        with tempfile.TemporaryDirectory() as folder:
            def make(name, data):
                path = os.path.join(folder, name)
                with open(path, "wb") as handle:
                    handle.write(data)
                return path

            self.assertEqual(read_input_file(make("a.txt", b"hi")), ("text", "hi"))
            self.assertEqual(read_input_file(make("a.json", b"[1]")), ("json", "[1]"))
            bad = [
                make("a.py", b"x"),
                make("b.txt", b"\xff"),
                make("c.txt", b"x" * (MAX_BYTES + 1)),
                os.path.join(folder, "missing.txt"),
            ]
            if hasattr(os, "symlink"):
                link = os.path.join(folder, "link.txt")
                os.symlink(os.path.join(folder, "a.txt"), link)
                bad.append(link)
            for path in bad:
                with self.subTest(path=path), self.assertRaises(InputError):
                    read_input_file(path)


class QueueTests(unittest.TestCase):
    def test_order_restart_and_recovery(self):
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, "q.db")
            queue = InputQueue(path)
            queue.add("text", "first")
            queue.add("text", "second")
            first = queue.claim()
            self.assertEqual(first[2], "first")
            queue.close()

            queue = InputQueue(path)
            self.assertEqual(queue.recover(), 1)
            self.assertEqual(queue.claim()[2], "first")
            self.assertTrue(queue.done(first[0]))
            self.assertFalse(queue.done(first[0]))
            self.assertEqual(queue.claim()[2], "second")
            self.assertIsNone(queue.claim())
            queue.close()


if __name__ == "__main__":
    unittest.main()
