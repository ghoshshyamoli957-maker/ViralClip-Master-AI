import json
import sys
import tempfile
import types
import unittest
from pathlib import Path
from unittest.mock import patch

from automation import transcribe


class Segment:
    def __init__(self, start, end, text):
        self.start = start
        self.end = end
        self.text = text


class FakeWhisperModel:
    last_language = "unset"

    def __init__(self, *args, **kwargs):
        self.args = args
        self.kwargs = kwargs

    def transcribe(self, video, language=None, **kwargs):
        FakeWhisperModel.last_language = language
        info = types.SimpleNamespace(language="bn", language_probability=0.98)
        return iter([Segment(0.0, 1.25, "  বাংলা   সাবটাইটেল  ")]), info


class TranscribeTests(unittest.TestCase):
    def run_with_args(self, args):
        fake_module = types.SimpleNamespace(WhisperModel=FakeWhisperModel)
        with tempfile.TemporaryDirectory() as directory:
            video = Path(directory) / "sample.mp4"
            video.write_bytes(b"mock video placeholder")
            output = Path(directory) / "captions.srt"
            metadata = Path(directory) / "language.json"
            argv = ["transcribe.py", str(video), "--output", str(output),
                    "--json", str(metadata), *args]
            with patch.dict(sys.modules, {"faster_whisper": fake_module}), patch.object(sys, "argv", argv):
                result = transcribe.main()
            self.assertEqual(result, 0)
            return output.read_text(encoding="utf-8-sig"), json.loads(metadata.read_text(encoding="utf-8"))

    def test_auto_detect_keeps_bengali_speech_in_bengali(self):
        srt, metadata = self.run_with_args([])
        self.assertIn("00:00:00,000 --> 00:00:01,250", srt)
        self.assertIn("বাংলা সাবটাইটেল", srt)
        self.assertEqual(metadata["detected_spoken_language"], "bn")
        self.assertFalse(metadata["translation"])
        self.assertIsNone(FakeWhisperModel.last_language)

    def test_explicit_language_is_passed_to_model(self):
        self.run_with_args(["--language", "hi"])
        self.assertEqual(FakeWhisperModel.last_language, "hi")


if __name__ == "__main__":
    unittest.main()
