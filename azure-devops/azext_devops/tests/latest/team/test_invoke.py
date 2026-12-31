# --------------------------------------------------------------------------------------------
# Copyright (c) Microsoft Corporation. All rights reserved.
# Licensed under the MIT License. See License.txt in the project root for license information.
# --------------------------------------------------------------------------------------------

import unittest

from azext_devops.devops_sdk._models import ApiResourceLocation
from azext_devops.devops_sdk.client import Client, parse_api_version


class TestParseApiVersion(unittest.TestCase):

    def test_two_part_version(self):
        self.assertEqual(parse_api_version('7.1'), (7, 1))

    def test_three_part_version(self):
        # Regression test: float('7.1.1') raised ValueError in `az devops invoke`.
        self.assertEqual(parse_api_version('7.1.1'), (7, 1, 1))
        self.assertGreater(parse_api_version('7.1.1'), parse_api_version('7.1'))
        self.assertLess(parse_api_version('7.1.1'), parse_api_version('7.2'))

    def test_preview_and_numeric_versions(self):
        self.assertEqual(parse_api_version('7.1-preview.1'), (7, 1))
        self.assertEqual(parse_api_version(7.1), (7, 1))
        self.assertEqual(parse_api_version('7.1.0'), parse_api_version('7.1'))
        self.assertEqual(parse_api_version(None), ())


class TestNegotiateRequestVersion(unittest.TestCase):

    def _location(self, min_version='5.0', max_version='7.1.1', released_version='7.1'):
        return ApiResourceLocation(min_version=min_version, max_version=max_version,
                                   released_version=released_version, resource_version=1)

    def test_three_part_max_version_is_accepted(self):
        negotiated = Client._negotiate_request_version(self._location(), '7.1-preview.1')
        self.assertEqual(negotiated, '7.1-preview.1')

    def test_negotiates_down_to_three_part_max_version(self):
        negotiated = Client._negotiate_request_version(self._location(), '7.2')
        self.assertEqual(negotiated, '7.1.1-preview')

    def test_released_three_part_version_is_not_preview(self):
        location = self._location(released_version='7.1.1')
        self.assertEqual(Client._negotiate_request_version(location, '7.2'), '7.1.1')

    def test_below_min_version_returns_none(self):
        self.assertIsNone(Client._negotiate_request_version(self._location(), '4.1'))

    def test_versions_are_modelled_as_strings(self):
        self.assertEqual(ApiResourceLocation._attribute_map['min_version']['type'], 'str')
        self.assertEqual(ApiResourceLocation._attribute_map['max_version']['type'], 'str')


if __name__ == '__main__':
    unittest.main()
