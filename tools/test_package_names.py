from pathlib import Path, PurePosixPath
from tempfile import TemporaryDirectory
import unittest

import package


class MemberNameTests(unittest.TestCase):
    def test_finds_members_by_the_name_windows_extraction_gives_them(self):
        with TemporaryDirectory() as folder:
            root = Path(folder)
            for name in ("PM/readme", "pm/pm", "Libs/Ace?", "Libs/R.A.W."):
                path = root / name
                path.parent.mkdir(exist_ok=True)
                path.write_bytes(b"fixture")
            for source, name in (("PM/pm", "pm/pm"), ("Libs/Ace_", "Libs/Ace?"), ("Libs/R.A.W_", "Libs/R.A.W.")):
                with self.subTest(source=source):
                    self.assertEqual(package.windows_named_path(root, PurePosixPath(source)), root / name)
            with self.assertRaisesRegex(FileNotFoundError, "Libs/Missing"):
                package.windows_named_path(root, PurePosixPath("Libs/Missing"))


if __name__ == "__main__":
    unittest.main()
