import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import shutil

import publish
from html_manual import render_inline, render


class InlineTests(unittest.TestCase):
    def test_punctuation(self):
        self.assertEqual(render_inline('*Instruction:* a typed operation.'),
                         '<strong>Instruction:</strong> a typed operation.')
        self.assertEqual(render_inline('*Instruction*: *Label (A):*'),
                         '<strong>Instruction</strong>: <strong>Label (A):</strong>')

    def test_escaping_and_code(self):
        self.assertEqual(render_inline('*<tag>&* `*x*` _word_'),
                         '<strong>&lt;tag&gt;&amp;</strong> <code>*x*</code> <em>word</em>')

    def test_literal_text(self):
        self.assertEqual(render_inline('a_b_c and unmatched *'), 'a_b_c and unmatched *')

    def test_full_generation(self):
        with tempfile.TemporaryDirectory() as directory:
            manual = Path(directory) / 'manual'
            shutil.copytree(publish.MANUAL, manual, ignore=shutil.ignore_patterns('build'))
            with patch.object(publish, 'MANUAL', manual):
                target = publish.generate()
                catalog = json.loads(target.read_text())
                build = target.parent
                html = render(manual, catalog)
                self.assertEqual(html.count('<li><strong>'), 25)
                self.assertIn('<strong>Instruction:</strong>', html)
                self.assertIn('<code>GSB A</code>', html)
                self.assertFalse(list(build.glob('*.svg')))
                for entry in catalog['instructions']:
                    for item in [entry, *entry.get('stack_diagrams', [])]:
                        if 'art' in item:
                            self.assertTrue(item['art'].startswith('images/'))
                            self.assertTrue((build / item['art']).is_file())
                legacy = build / 'keyboard.svg'
                shutil.copyfile(build / 'images/keyboard.svg', legacy)
                unrelated = build / 'unrelated.svg'
                unrelated.write_text('keep')
                publish.generate()
                self.assertFalse(legacy.exists())
                self.assertEqual(unrelated.read_text(), 'keep')

    def test_publication_layout(self):
        with tempfile.TemporaryDirectory() as directory:
            manual = Path(directory) / 'manual'
            shutil.copytree(publish.MANUAL, manual, ignore=shutil.ignore_patterns('build'))
            with patch.object(publish, 'MANUAL', manual):
                target = publish.generate()
            with patch.object(publish, 'MANUAL', manual), \
                 patch.object(publish, 'generate', return_value=target), \
                 patch.object(publish, 'ROOT', Path(directory)), \
                 patch.object(publish.sys, 'argv', ['publish.py']), \
                 patch.object(publish.subprocess, 'run') as compile_pdf:
                publish.main()
                publication = manual / 'build/publication'
                self.assertTrue((publication / 'index.html').is_file())
                self.assertEqual(list(publication.iterdir()), [publication / 'index.html'])
                self.assertEqual(compile_pdf.call_args.args[0][-1],
                                 str(publication / 'manual.pdf'))


if __name__ == '__main__':
    unittest.main()
