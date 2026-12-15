"""Check Starship palette markers and TOML table scope."""

import tomllib
import unittest

from generator.managed_blocks import BEGIN, END, replace_block


class ManagedBlocksTest(unittest.TestCase):
    def test_only_a_missing_config_gets_new_markers(self):
        block = 'palette = "iris-nocturne"\n'
        self.assertEqual(replace_block(None, block), f"{BEGIN}\n{block}{END}\n")
        with self.assertRaisesRegex(ValueError, "BEGIN/END"):
            replace_block("", block)

    def test_keys_can_follow_a_block_if_their_table_is_preserved(self):
        config = f'{BEGIN}\n[palettes."iris-nocturne"]\n{END}\nextra = 1\n'
        result = replace_block(config, '[palettes.iris-nocturne]\naccent = "blue"\n')
        palette = tomllib.loads(result)["palettes"]["iris-nocturne"]
        self.assertEqual(palette, {"accent": "blue", "extra": 1})


if __name__ == "__main__":
    unittest.main()
