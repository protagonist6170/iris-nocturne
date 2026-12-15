"""Check TOML table scope and disabled Herdr overrides."""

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
        for header, table in (
            ('[theme."custom"]', "custom"),
            ("# [theme.custom]", None),
        ):
            with self.subTest(header=header):
                config = f"[theme]\n{BEGIN}\n{header}\n{END}\nextra = 1\n"
                result = replace_block(
                    config, '[theme.custom]\naccent = "blue"\n',
                    preserve_disabled=True,
                )
                theme = tomllib.loads(result)["theme"]
                self.assertEqual((theme[table] if table else theme)["extra"], 1)

    def test_herdr_disabled_block_preserves_comments_and_rejects_mixed_state(
        self,
    ):
        block = '[theme.custom]\ntext = "#123456"\n'
        prefix = f'title = "keep"\n{BEGIN}\n'
        suffix = f'{END}\n[other]\nvalue = "keep"\n'
        for header in (
            "# [theme.custom]",
            "# [theme.custom] # disabled temporarily",
            "  #\t[theme.custom]\t# 停用说明",
        ):
            with self.subTest(header=header):
                source = prefix + header + '\n# text = "#ffffff"\n' + suffix
                result = replace_block(source, block, preserve_disabled=True)
                self.assertEqual(
                    result,
                    prefix + '# [theme.custom]\n# text = "#123456"\n' + suffix,
                )
                self.assertNotIn("theme", tomllib.loads(result))
                with self.assertRaisesRegex(ValueError, "fully commented"):
                    replace_block(
                        prefix + header + '\ntext = "#ffffff"\n' + suffix,
                        block,
                        preserve_disabled=True,
                    )
        active = replace_block(
            prefix + '[theme.custom] # enabled\ntext = "#ffffff"\n' + suffix,
            block,
            preserve_disabled=True,
        )
        self.assertEqual(
            tomllib.loads(active)["theme"]["custom"]["text"], "#123456"
        )


if __name__ == "__main__":
    unittest.main()
