import unittest
from automation.seo_optimizer import build_pack, fetch_google_trends
class SeoPackTests(unittest.TestCase):
 def test_complete_pack(self):
  p=build_pack("How to edit viral short videos","Learn fast video editing and captions","en","youtube",["video editing"],["video editing trend"])
  for k in ("title","description","hashtags","captions","keywords","thumbnail","thumbnail_svg","review"): self.assertIn(k,p)
  self.assertTrue(p["keywords"]["trend_matches"])
  self.assertTrue(p["review"]["human_approval_required"])
  self.assertIn("<svg",p["thumbnail_svg"])
 def test_non_english(self):
  p=build_pack("বাংলা রান্নার সহজ রেসিপি","আজকে আমরা রান্না করব","bn","instagram")
  self.assertEqual(p["language"],"bn"); self.assertLessEqual(len(p["hashtags"]),12); self.assertIn("বাংলা",p["title"])
 def test_empty_topic(self):
  with self.assertRaises(ValueError): build_pack(" ")
 def test_trends_fallback(self): self.assertIsInstance(fetch_google_trends("US",timeout=0.001),list)
if __name__=="__main__": unittest.main()
