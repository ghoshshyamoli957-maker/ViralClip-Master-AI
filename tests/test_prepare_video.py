import tempfile, unittest
from pathlib import Path
from automation.prepare_video import read_srt

class PrepareVideoTests(unittest.TestCase):
 def test_srt_text_extraction(self):
  with tempfile.TemporaryDirectory() as d:
   p=Path(d)/"captions.srt"
   p.write_text("\ufeff1\n00:00:00,000 --> 00:00:01,000\nHello world\n\n2\n00:00:01,000 --> 00:00:02,000\nবাংলা কথা\n",encoding="utf-8")
   self.assertEqual(read_srt(p),"Hello world বাংলা কথা")
 def test_missing_srt(self):
  with tempfile.TemporaryDirectory() as d:
   self.assertEqual(read_srt(Path(d)/"missing.srt"),"")
if __name__=="__main__": unittest.main()
