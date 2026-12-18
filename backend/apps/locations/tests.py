from unittest.mock import patch
from urllib.parse import parse_qs, urlparse

from django.test import SimpleTestCase, override_settings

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
    def test_gebeta_turn_by_turn_shape_is_decoded_at_1e6_precision(self, _enabled, get_json):
        # Real reply from https://mapapi.gebeta.app/api/route/direction/ (Meskel Square -> Bole):
        # the shape is encoded with 1e6 precision, not Valhalla's usual 1e5.
        get_json.return_value = {
            'trip': {
                'units': 'kilometers',
                'locations': [
                    {'lat': 9.0192, 'lon': 38.757801, 'original_index': 0},
                    {'lat': 9.030449, 'lon': 38.7653, 'original_index': 1},
                ],
                'summary': {'length': 3.181, 'time': 569.117},
                'legs': [{
                    'shape': 'a`nePcqq|hAb@vMh@~Gv@|CjAzAtCjEoQxIma@zSgLdC_@Ia@CcAD_AXs@l@e@z@Ox@?|@uBbCsDjEen@n\\wCjAaLhAsJ^uKh@{FZaGAaCe@yM_Fo}@ya@qu@i]iWcJ{KmDw`@iLyMiCsEg@aHe@wNW_Q~@kLb@gM~AiUrBqC`@oAf@w@ZcCpBcFfG_LdN_GnHqExFmH|IgCr@gGbBaR`IeDfDkAbFOfHAj\\s^eFfMugArB}OpAyJ`C{VnAiF\\eEFgDOmKm@aJ}AwQsBeJmAeKuB_QeEae@yAkTs@cHgAaKuByJgDeQ{GqLkDkIsDhAoKw@mNmEuWoLmLcCyK}BgH_@wRiAsGa@sUyC_b@{CaDUy_@kCoT{BaUeC|@kC~EsNlImVfJ{WhDd@jDMzC}@lCmBbBmCj@uBL{ACmCQ_B[mAs@wAkAwA}AqAnAcDlKwW~AyEfDeK~DoOdFzAvYh@b_@}@zX_B|DD~D?rD?RuB~BaH|AkJ`DyC',
                    'maneuvers': [
                        {'instruction': 'Drive west.', 'length': 0.072, 'time': 17.28,
                         'begin_shape_index': 0, 'end_shape_index': 5},
                        {'instruction': 'Turn right onto Wendimeneh Street.', 'length': 0.4, 'time': 50,
                         'begin_shape_index': 5, 'end_shape_index': 20},
                    ],
                }],
            },
        }

        route = maps.directions('9.0192,38.7578', '9.03045,38.7653')

        self.assertEqual(route['source'], 'gebeta')
        self.assertEqual(len(route['coordinates']), 127)
        self.assertAlmostEqual(route['coordinates'][0][0], 9.018897, places=6)
        self.assertAlmostEqual(route['coordinates'][0][1], 38.757666, places=6)
        self.assertAlmostEqual(route['coordinates'][-1][0], 9.030317, places=6)
        self.assertAlmostEqual(route['coordinates'][-1][1], 38.765158, places=6)
        self.assertEqual([step['instruction'] for step in route['instructions']], [
            'Drive west.', 'Turn right onto Wendimeneh Street.',
        ])
        self.assertEqual(route['instructions'][1]['shape_index'], 5)
        self.assertEqual(route['distance_meters'], 3181.0)

    @patch('apps.locations.maps._http_get_json')
    @patch('apps.locations.maps._gebeta_enabled', return_value=True)
    def test_unusable_gebeta_response_falls_back_to_osrm(self, _enabled, get_json):
        # One unusable reply per Gebeta attempt (turn-by-turn, then documented), then OSRM.
        get_json.side_effect = [
            {'trip': {'legs': [{'shape': '!'}]}},
            {'msg': 'Ok', 'direction': [[9.0, 38.7]], 'totalDistance': 10, 'timetaken': 5},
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

        self.assertEqual(get_json.call_count, 3)
        self.assertEqual(route['source'], 'osrm')
        self.assertEqual(route['coordinates'][0], [9.0, 38.7])

    @patch('apps.locations.maps._http_get_json')
    @patch('apps.locations.maps._gebeta_enabled', return_value=True)
    @override_settings(GEBETA_MAPS_API_KEY='test-key')  # the key is not set on every machine
    def test_gebeta_request_uses_documented_points_and_kilometer_units(self, _enabled, get_json):
        # Shape of the live https://mapapi.gebeta.app/api/route/direction/ response.
        get_json.return_value = {
            'trip': {
                'units': 'kilometers',
                'summary': {'length': 3.181, 'time': 569.117},
                'legs': [{
                    'shape': '_p~iF~ps|U_ulLnnqC_mqNvxq`@',
                    'maneuvers': [
                        {'instruction': 'Drive west.', 'length': 0.072, 'time': 17.28,
                         'begin_shape_index': 0},
                        {'instruction': 'Turn right.', 'length': 1.2, 'time': 120,
                         'begin_shape_index': 1},
                    ],
                }],
            },
        }

        route = maps.directions('9.0192,38.7578', '9.03045,38.7653')

        query = parse_qs(urlparse(get_json.call_args.args[0]).query)
        self.assertEqual(query['origin'], ['{9.0192,38.7578}'])
        self.assertEqual(query['destination'], ['{9.03045,38.7653}'])
        self.assertEqual(query['apiKey'], ['test-key'])
        self.assertEqual(route['source'], 'gebeta')
        self.assertEqual(route['distance_meters'], 3181.0)
        self.assertEqual(route['distance'], 3.181)
        self.assertEqual(route['duration_seconds'], 569.117)
        self.assertEqual(route['instructions'][0]['distance_meters'], 72.0)
        self.assertEqual(route['instructions'][1]['distance_meters'], 1200.0)

    @patch('apps.locations.maps._http_get_json')
    @patch('apps.locations.maps._gebeta_enabled', return_value=True)
    def test_gebeta_falls_back_to_documented_parameters(self, _enabled, get_json):
        from urllib.error import HTTPError
        get_json.side_effect = [
            HTTPError('https://mapapi.gebeta.app/api/route/direction/', 422, 'InvalidInput', {}, None),
            {'msg': 'Ok', 'direction': [[9.0, 38.7], [9.01, 38.71]], 'totalDistance': 1200, 'timetaken': 300},
        ]

        route = maps.directions('9,38.7', '9.01,38.71')

        self.assertEqual(get_json.call_count, 2)
        first, second = (parse_qs(urlparse(call.args[0]).query) for call in get_json.call_args_list)
        self.assertEqual(first['format'], ['valhalla'])
        self.assertNotIn('format', second)
        self.assertNotIn('instruction', second)
        self.assertEqual(route['source'], 'gebeta')
        self.assertEqual(route['distance_meters'], 1200)

    def test_directions_reject_out_of_range_coordinates(self):
        with self.assertRaisesRegex(ValueError, 'out of range'):
            maps.directions('91,38', '9,38')
