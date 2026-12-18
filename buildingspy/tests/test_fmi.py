#!/usr/bin/env python
# -*- coding: utf-8 -*-
#
import os
import tempfile
import unittest
import zipfile

import defusedxml

import buildingspy.fmi as fmi


class Test_fmi(unittest.TestCase):
    """
       This class contains the unit tests for
       :mod:`buildingspy.fmi`.
    """

    def test_get_dependencies(self):
        """
        Tests :func:`buildingspy.fmi.get_dependencies` on a valid FMU.
        """
        fmu_name = os.path.join("buildingspy", "tests", "fmi", "IntegratorGain.fmu")
        deps = fmi.get_dependencies(fmu_name)
        expected = {
            "Derivatives": {
                "der(x)": ["u"]
            },
            "InitialUnknowns": {
                "der(x)": ["u"],
                "y1": ["x"],
                "y2": ["k", "u"]
            },
            "Outputs": {
                "y1": ["x"],
                "y2": ["u"]
            }
        }
        self.assertEqual(deps, expected)

    def test_reject_malicious_xml_entities(self):
        """
        Tests that :func:`buildingspy.fmi.get_dependencies` rejects XML with
        entity declarations using ``defusedxml``.
        """
        malicious_xml = (
            '<?xml version="1.0" encoding="UTF-8"?>\n'
            '<!DOCTYPE fmiModelDescription [\n'
            '  <!ENTITY lol "lol">\n'
            ']>\n'
            '<fmiModelDescription fmiVersion="2.0" modelName="Malicious">\n'
            '  <ModelVariables/>\n'
            '  <ModelStructure>&lol;</ModelStructure>\n'
            '</fmiModelDescription>\n'
        )
        fd, fmu_path = tempfile.mkstemp(suffix=".fmu")
        os.close(fd)
        try:
            with zipfile.ZipFile(fmu_path, "w") as zf:
                zf.writestr("modelDescription.xml", malicious_xml)
            with self.assertRaises(defusedxml.EntitiesForbidden):
                fmi.get_dependencies(fmu_path)
        finally:
            if os.path.exists(fmu_path):
                os.remove(fmu_path)


if __name__ == '__main__':
    unittest.main()
