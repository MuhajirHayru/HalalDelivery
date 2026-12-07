from unittest.mock import patch
from urllib.parse import parse_qs, urlparse

from django.test import SimpleTestCase

from . import maps


class DirectionsTestCase(SimpleTestCase):
    @patch('apps.locations.maps._http_get_json')
    @patch('apps.locations.maps._gebeta_enabled', return_value=True)
    def test_gebeta_valhalla_route_includes_turn_instructions(self, _enabled, get_json):
        get_json.return_value = {
            'trip': {
                'summary': {'length': 12456, 'time': 1234},
                'legs': [{
                    'shape': '_p~iF~ps|U_ulLnnqC_mqNvxq`@',
                    'maneuvers': [
                        {
                            'instruction': 'Head east on Main Street',
                            'length': 100,
                            'time': 30,
                            'begin_shape_index': 0,
                        },
                        {
                            'instruction': 'Turn right',
                            'length': 200,
                            'time': 60,
                            'begin_shape_index': 1,
                        },
                    ],
                }],
            },
        }

        route = maps.directions('9,38', '9.1,38.1')

        request_url = get_json.call_args.args[0]
        query = parse_qs(urlparse(request_url).query)
        self.assertEqual(query['instruction'], ['1'])
        self.assertEqual(query['format'], ['valhalla'])
        self.assertEqual(route['source'], 'gebeta')
        self.assertEqual(route['coordinates'][0], [38.5, -120.2])
        self.assertEqual(route['distance_meters'], 12456)
        self.assertEqual(route['instructions'][1]['instruction'], 'Turn right')
        self.assertEqual(route['instructions'][1]['shape_index'], 1)

    @patch('apps.locations.maps._http_get_json')
    @patch('apps.locations.maps._gebeta_enabled', return_value=False)
    def test_osrm_fallback_requests_steps_and_normalizes_maneuvers(self, _enabled, get_json):
        get_json.return_value = {
            'routes': [{
                'distance': 1500,
                'duration': 240,
                'geometry': {'coordinates': [[38.7, 9.0], [38.71, 9.01]]},
                'legs': [{
                    'steps': [{
                        'distance': 800,
                        'duration': 120,
                        'name': 'Bole Road',
                        'maneuver': {
                            'type': 'turn',
                            'modifier': 'left',
                            'location': [38.71, 9.01],
                        },
                    }],
                }],
            }],
        }

        route = maps.directions('9,38.7', '9.01,38.71')

        request_url = get_json.call_args.args[0]
        self.assertEqual(parse_qs(urlparse(request_url).query)['steps'], ['true'])
        self.assertEqual(route['source'], 'osrm')
        self.assertEqual(route['instructions'][0]['instruction'], 'Turn left onto Bole Road')
        self.assertEqual(route['coordinates'][0], [9.0, 38.7])

    @patch('apps.locations.maps._http_get_json')
    @patch('apps.locations.maps._gebeta_enabled', return_value=True)
    def test_legacy_gebeta_direction_geometry_remains_supported(self, _enabled, get_json):
        get_json.return_value = {
            'direction': [[9.0, 38.7], [9.01, 38.71]],
            'totalDistance': 1200,
            'timetaken': 300,
        }

        route = maps.directions('9,38.7', '9.01,38.71')

        self.assertEqual(route['source'], 'gebeta')
        self.assertEqual(route['coordinates'][0], [9.0, 38.7])
        self.assertEqual(route['distance_meters'], 1200)
        self.assertEqual(route['instructions'], [])

    @patch('apps.locations.maps._http_get_json')
    @patch('apps.locations.maps._gebeta_enabled', return_value=True)
    def test_unusable_gebeta_response_falls_back_to_osrm(self, _enabled, get_json):
        get_json.side_effect = [
            {'trip': {'legs': [{'shape': '!'}]}},
            {
                'routes': [{
                    'distance': 2000,
                    'duration': 300,
                    'geometry': {'coordinates': [[38.7, 9.0], [38.71, 9.01]]},
                    'legs': [],
                }],
            },
        ]

        route = maps.directions('9,38.7', '9.01,38.71')

        self.assertEqual(get_json.call_count, 2)
        self.assertEqual(route['source'], 'osrm')
        self.assertEqual(route['coordinates'][0], [9.0, 38.7])

    def test_directions_reject_out_of_range_coordinates(self):
        with self.assertRaisesRegex(ValueError, 'out of range'):
            maps.directions('91,38', '9,38')
