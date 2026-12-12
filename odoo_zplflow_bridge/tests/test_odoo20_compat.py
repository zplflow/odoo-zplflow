import ast
import csv
import os
import unittest
import xml.etree.ElementTree as ET


class TestOdoo20Compatibility(unittest.TestCase):
    def setUp(self):
        self.module_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
        self.repo_dir = os.path.abspath(os.path.join(self.module_dir, '..'))

    def test_manifest_version_and_security_data(self):
        manifest_path = os.path.join(self.module_dir, '__manifest__.py')
        with open(manifest_path, 'r', encoding='utf-8') as f:
            manifest = ast.literal_eval(f.read())
        self.assertTrue(
            manifest['version'].startswith('20.0.'),
            "Manifest version must start with 20.0.",
        )
        self.assertEqual(manifest.get('license'), 'LGPL-3')
        data = manifest.get('data', [])
        self.assertIn('security/ir.access.csv', data)
        self.assertNotIn('security/ir.model.access.csv', data)

    def test_unified_ir_access_csv(self):
        access_path = os.path.join(self.module_dir, 'security', 'ir.access.csv')
        legacy_path = os.path.join(self.module_dir, 'security', 'ir.model.access.csv')
        self.assertTrue(os.path.isfile(access_path), "security/ir.access.csv must exist in Odoo 20")
        self.assertFalse(os.path.exists(legacy_path), "Legacy security/ir.model.access.csv must be removed in Odoo 20")

        with open(access_path, 'r', encoding='utf-8', newline='') as f:
            rows = list(csv.reader(f))
        self.assertGreaterEqual(len(rows), 2)
        self.assertEqual(
            rows[0],
            ['id', 'name', 'model_id', 'group_id/id', 'operation', 'domain'],
        )
        self.assertEqual(rows[1][0], 'access_zplflow_printer_user')
        self.assertEqual(rows[1][2], 'zplflow.printer')
        self.assertEqual(rows[1][3], 'base.group_user')
        self.assertEqual(rows[1][4], 'crud')

    def test_views_modern_odoo20_syntax(self):
        views_dir = os.path.join(self.module_dir, 'views')
        for filename in sorted(os.listdir(views_dir)):
            if not filename.endswith('.xml'):
                continue
            path = os.path.join(views_dir, filename)
            ET.parse(path)
            with open(path, 'r', encoding='utf-8') as f:
                content = f.read()
            self.assertNotIn('<tree', content, f"{filename} must not use legacy <tree> tag in Odoo 20")
            self.assertNotIn('attrs=', content, f"{filename} must not use legacy attrs= in Odoo 20")
            self.assertNotIn('states=', content, f"{filename} must not use legacy states= in Odoo 20")
            self.assertNotIn('fa fa-', content, f"{filename} must not use legacy Font Awesome classes in Odoo 20")

        printer_view = os.path.join(views_dir, 'zplflow_printer_views.xml')
        with open(printer_view, 'r', encoding='utf-8') as f:
            printer_xml = f.read()
        self.assertIn('<list string=', printer_xml)
        self.assertIn('list,form', printer_xml)

    def test_docs_reference_odoo20(self):
        readme_path = os.path.join(self.repo_dir, 'README.md')
        with open(readme_path, 'r', encoding='utf-8') as f:
            readme = f.read()
        self.assertIn('Odoo 20.0', readme)
        self.assertNotIn('Odoo 18.0', readme)

        index_path = os.path.join(self.module_dir, 'static', 'description', 'index.html')
        with open(index_path, 'r', encoding='utf-8') as f:
            index_html = f.read()
        self.assertIn('Odoo 20.0', index_html)
        self.assertNotIn('Odoo 18.0', index_html)


if __name__ == '__main__':
    unittest.main()
