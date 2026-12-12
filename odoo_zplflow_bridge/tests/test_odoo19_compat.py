import ast
import os
import unittest
import xml.etree.ElementTree as ET


class TestOdoo19Compatibility(unittest.TestCase):
    def setUp(self):
        self.module_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
        self.repo_dir = os.path.abspath(os.path.join(self.module_dir, '..'))

    def test_manifest_version_and_metadata(self):
        manifest_path = os.path.join(self.module_dir, '__manifest__.py')
        with open(manifest_path, 'r', encoding='utf-8') as f:
            manifest = ast.literal_eval(f.read())
        self.assertTrue(
            manifest['version'].startswith('19.0.'),
            "Manifest version must start with 19.0.",
        )
        self.assertEqual(manifest.get('license'), 'LGPL-3')
        self.assertIn('security/ir.model.access.csv', manifest.get('data', []))

    def test_views_modern_odoo19_syntax(self):
        views_dir = os.path.join(self.module_dir, 'views')
        for filename in sorted(os.listdir(views_dir)):
            if not filename.endswith('.xml'):
                continue
            path = os.path.join(views_dir, filename)
            ET.parse(path)
            with open(path, 'r', encoding='utf-8') as f:
                content = f.read()
            self.assertNotIn('<tree', content, f"{filename} must not use legacy <tree> tag in Odoo 19")
            self.assertNotIn('attrs=', content, f"{filename} must not use legacy attrs= in Odoo 19")
            self.assertNotIn('states=', content, f"{filename} must not use legacy states= in Odoo 19")

        printer_view = os.path.join(views_dir, 'zplflow_printer_views.xml')
        with open(printer_view, 'r', encoding='utf-8') as f:
            printer_xml = f.read()
        self.assertIn('<list string=', printer_xml)
        self.assertIn('list,form', printer_xml)

    def test_res_config_settings_uses_modern_tags(self):
        settings_view = os.path.join(self.module_dir, 'views', 'res_config_settings_views.xml')
        with open(settings_view, 'r', encoding='utf-8') as f:
            content = f.read()
        self.assertIn('<app ', content)
        self.assertIn('<block ', content)
        self.assertIn('<setting ', content)

    def test_docs_reference_odoo19(self):
        readme_path = os.path.join(self.repo_dir, 'README.md')
        with open(readme_path, 'r', encoding='utf-8') as f:
            readme = f.read()
        self.assertIn('Odoo 19.0', readme)
        self.assertNotIn('Odoo 18.0', readme)

        index_path = os.path.join(self.module_dir, 'static', 'description', 'index.html')
        with open(index_path, 'r', encoding='utf-8') as f:
            index_html = f.read()
        self.assertIn('Odoo 19.0', index_html)
        self.assertNotIn('Odoo 18.0', index_html)


if __name__ == '__main__':
    unittest.main()
