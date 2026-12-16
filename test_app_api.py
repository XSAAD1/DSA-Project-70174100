"""HTTP/API tests for app.py (the WSGI application).

The app is called directly as a WSGI callable, so no server or network is needed.
Each test gets a brand-new EventoraEngine, so tests never affect each other
or the shared engine used by the live server.
"""
import io
import json
import os
import sys
import unittest
from unittest import mock
from urllib.parse import urlencode

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

import app as app_module  # noqa: E402
from ds_engine import EventoraEngine  # noqa: E402

VALID_EVENT = {'title': 'API Test Event', 'category': 'Other', 'city': 'Lahore',
               'venue': 'Test Hall', 'date': '2027-04-01'}


class ApiTestCase(unittest.TestCase):
    def setUp(self):
        self.engine = EventoraEngine()
        patcher = mock.patch.object(app_module, 'engine', self.engine)
        patcher.start()
        self.addCleanup(patcher.stop)

    def call(self, path, method='GET', data=None, query=None, raw=None):
        """Call the WSGI app. Returns (status_int, headers_dict, body_bytes)."""
        body = raw if raw is not None else (json.dumps(data).encode() if data is not None else b'')
        captured = {}

        def start_response(status, headers):
            captured['status'] = status
            captured['headers'] = dict(headers)

        environ = {'REQUEST_METHOD': method, 'PATH_INFO': path,
                   'QUERY_STRING': urlencode(query or {}), 'CONTENT_LENGTH': str(len(body)),
                   'wsgi.input': io.BytesIO(body)}
        payload = b''.join(app_module.app(environ, start_response))
        return int(captured['status'].split()[0]), captured['headers'], payload

    def api(self, path, method='GET', data=None, query=None, raw=None):
        """Like call() but returns (status, parsed_json)."""
        status, _, body = self.call(path, method, data, query, raw)
        return status, json.loads(body)


class TestBasicRoutes(ApiTestCase):
    def test_health(self):
        self.assertEqual(self.api('/health'), (200, {'status': 'ok', 'app': 'Eventora DS'}))

    def test_json_responses_have_correct_headers(self):
        status, headers, body = self.call('/health')
        self.assertEqual(headers['Content-Type'], 'application/json; charset=utf-8')
        self.assertEqual(headers['Content-Length'], str(len(body)))
        self.assertEqual(headers['Cache-Control'], 'no-store')

    def test_home_page_serves_html(self):
        status, headers, body = self.call('/')
        self.assertEqual(status, 200)
        self.assertIn('text/html', headers['Content-Type'])
        self.assertIn(b'<html', body.lower())

    def test_static_assets_are_served(self):
        for name in ('app.js', 'style.css', 'index.html'):
            status, _, body = self.call(f'/static/{name}')
            self.assertEqual(status, 200, name)
            self.assertGreater(len(body), 0)

    def test_missing_static_file_is_404(self):
        self.assertEqual(self.api('/static/nope.js')[0], 404)

    def test_static_path_traversal_is_blocked(self):
        for path in ('/static/../app.py', '/static/../ds_engine.py', '/static/sub/file.js', '/static/.env'):
            self.assertEqual(self.api(path)[0], 404, path)

    def test_unknown_route_is_404(self):
        self.assertEqual(self.api('/api/does-not-exist'), (404, {'error': 'Not found'}))

    def test_unsupported_method_is_404(self):
        self.assertEqual(self.api('/api/events', 'DELETE')[0], 404)
        self.assertEqual(self.api('/api/vote', 'GET')[0], 404)


class TestEventsEndpoint(ApiTestCase):
    def test_list_events(self):
        status, events = self.api('/api/events')
        self.assertEqual(status, 200)
        self.assertEqual(len(events), 6)
        self.assertEqual(events[0]['title'], 'Lahore Live Music Night')

    def test_create_event_success(self):
        status, body = self.api('/api/events', 'POST', VALID_EVENT)
        self.assertEqual(status, 201)
        ev = body['event']
        self.assertEqual((ev['id'], ev['votes'], ev['title']), (7, 0, 'API Test Event'))
        self.assertEqual(len(self.api('/api/events')[1]), 7)

    def test_create_event_trims_whitespace(self):
        status, body = self.api('/api/events', 'POST', {**VALID_EVENT, 'title': '  Spaced  '})
        self.assertEqual((status, body['event']['title']), (201, 'Spaced'))

    def test_create_event_missing_fields_is_400(self):
        for key in VALID_EVENT:
            data = {k: v for k, v in VALID_EVENT.items() if k != key}
            self.assertEqual(self.api('/api/events', 'POST', data)[0], 400, key)

    def test_create_event_blank_fields_is_400(self):
        for key in VALID_EVENT:
            self.assertEqual(self.api('/api/events', 'POST', {**VALID_EVENT, key: '   '})[0], 400, key)

    def test_create_event_non_string_fields_is_400(self):
        self.assertEqual(self.api('/api/events', 'POST', {**VALID_EVENT, 'title': 123})[0], 400)
        self.assertEqual(self.api('/api/events', 'POST', {**VALID_EVENT, 'city': None})[0], 400)
        self.assertEqual(self.api('/api/events', 'POST', {**VALID_EVENT, 'venue': ['x']})[0], 400)

    def test_title_length_limit(self):
        self.assertEqual(self.api('/api/events', 'POST', {**VALID_EVENT, 'title': 'x' * 80})[0], 201)
        self.assertEqual(self.api('/api/events', 'POST', {**VALID_EVENT, 'title': 'x' * 81})[0], 400)

    def test_description_length_limit(self):
        self.assertEqual(self.api('/api/events', 'POST', {**VALID_EVENT, 'description': 'd' * 300})[0], 201)
        self.assertEqual(self.api('/api/events', 'POST', {**VALID_EVENT, 'description': 'd' * 301})[0], 400)

    def test_invalid_dates_are_400(self):
        for bad in ('not-a-date', '2027-02-30', '2027-13-01', '2027/04/01'):
            status, body = self.api('/api/events', 'POST', {**VALID_EVENT, 'date': bad})
            self.assertEqual(status, 400, bad)
            self.assertIn('YYYY-MM-DD', body['error'])

    def test_rejected_event_is_not_stored(self):
        self.api('/api/events', 'POST', {'title': 'only a title'})
        self.assertEqual(len(self.api('/api/events')[1]), 6)
        self.assertEqual(self.engine.next_id, 7)

    def test_malformed_json_is_400(self):
        self.assertEqual(self.api('/api/events', 'POST', raw=b'{not json')[0], 400)

    def test_non_object_json_is_400(self):
        self.assertEqual(self.api('/api/events', 'POST', raw=b'[1, 2, 3]')[0], 400)
        self.assertEqual(self.api('/api/events', 'POST', raw=b'"text"')[0], 400)


class TestSearchEndpoint(ApiTestCase):
    def test_empty_query_returns_first_eight_titles_and_all_events(self):
        status, body = self.api('/api/search')
        self.assertEqual(status, 200)
        self.assertEqual(len(body['suggestions']), 6)
        self.assertEqual(len(body['matches']), 6)

    def test_trie_suggestions_for_prefix(self):
        _, body = self.api('/api/search', query={'q': 'Lahore'})
        self.assertEqual(body['suggestions'], ['lahore live music night'])

    def test_matches_by_title_city_and_category(self):
        self.assertEqual([e['id'] for e in self.api('/api/search', query={'q': 'qawwali'})[1]['matches']], [3])
        self.assertEqual(len(self.api('/api/search', query={'q': 'lahore'})[1]['matches']), 4)
        self.assertEqual([e['id'] for e in self.api('/api/search', query={'q': 'FILM'})[1]['matches']], [5])

    def test_no_results(self):
        _, body = self.api('/api/search', query={'q': 'zzzz'})
        self.assertEqual(body, {'suggestions': [], 'matches': []})

    def test_newly_created_event_is_searchable(self):
        self.api('/api/events', 'POST', VALID_EVENT)
        _, body = self.api('/api/search', query={'q': 'api test'})
        self.assertEqual(body['suggestions'], ['api test event'])
        self.assertEqual(len(body['matches']), 1)


class TestVoteViewUndo(ApiTestCase):
    def test_vote_success_changes_ranking(self):
        status, body = self.api('/api/vote', 'POST', {'event_id': 1})
        self.assertEqual((status, body['event']['votes']), (200, 49))

    def test_vote_unknown_or_missing_event_is_404(self):
        self.assertEqual(self.api('/api/vote', 'POST', {'event_id': 999}), (404, {'error': 'Event not found.'}))
        self.assertEqual(self.api('/api/vote', 'POST', {})[0], 404)

    def test_view_event(self):
        status, body = self.api('/api/view', 'POST', {'event_id': 2})
        self.assertEqual((status, body['event']['id']), (200, 2))
        _, recent = self.api('/api/recent')
        self.assertEqual(recent['singly_linked_list'], ['Campus Tech & AI Workshop'])
        self.assertEqual(recent['doubly_linked_list'], ['Campus Tech & AI Workshop'])

    def test_view_unknown_event_is_404(self):
        self.assertEqual(self.api('/api/view', 'POST', {'event_id': 999})[0], 404)

    def test_recent_is_empty_at_start(self):
        self.assertEqual(self.api('/api/recent')[1], {'singly_linked_list': [], 'doubly_linked_list': []})

    def test_recent_returns_at_most_ten_items(self):
        for _ in range(12):
            self.api('/api/view', 'POST', {'event_id': 1})
        _, recent = self.api('/api/recent')
        self.assertEqual(len(recent['singly_linked_list']), 10)
        self.assertEqual(len(recent['doubly_linked_list']), 10)

    def test_undo_vote_via_api(self):
        self.api('/api/vote', 'POST', {'event_id': 1})
        status, body = self.api('/api/undo', 'POST', {})
        self.assertEqual((status, body['message']), (200, 'Last vote has been undone.'))
        self.assertEqual(self.engine.by_id.get(1)['votes'], 48)

    def test_undo_add_event_via_api(self):
        self.api('/api/events', 'POST', VALID_EVENT)
        self.assertEqual(self.api('/api/undo', 'POST', {})[1]['message'], 'Last event creation has been undone.')
        self.assertEqual(len(self.api('/api/events')[1]), 6)

    def test_undo_with_nothing_to_undo(self):
        self.assertEqual(self.api('/api/undo', 'POST')[1]['message'], 'Nothing to undo.')

    def test_post_with_empty_body_is_treated_as_empty_object(self):
        self.assertEqual(self.api('/api/vote', 'POST', raw=b'')[0], 404)


class TestBookingEndpoints(ApiTestCase):
    def test_book_success(self):
        status, body = self.api('/api/book', 'POST', {'event_id': 1, 'name': 'Ayesha'})
        self.assertEqual(status, 201)
        self.assertEqual(body['booking']['ticket_ref'], 'EVT-1-00001')
        self.assertEqual(body['queue_position'], 1)

    def test_book_without_name_defaults_to_guest(self):
        status, body = self.api('/api/book', 'POST', {'event_id': 1})
        self.assertEqual((status, body['booking']['name']), (201, 'Guest'))

    def test_book_invalid_names_are_400(self):
        for name in ('   ', '', 'x' * 61, 123, None):
            self.assertEqual(self.api('/api/book', 'POST', {'event_id': 1, 'name': name})[0], 400, repr(name))

    def test_name_of_exactly_sixty_characters_is_allowed(self):
        self.assertEqual(self.api('/api/book', 'POST', {'event_id': 1, 'name': 'x' * 60})[0], 201)

    def test_book_unknown_event_is_404(self):
        self.assertEqual(self.api('/api/book', 'POST', {'event_id': 999, 'name': 'A'}),
                         (404, {'error': 'Event not found.'}))
        self.assertEqual(self.api('/api/book', 'POST', {'name': 'A'})[0], 404)

    def test_sixth_booking_returns_409_conflict(self):
        for i in range(5):
            self.assertEqual(self.api('/api/book', 'POST', {'event_id': 1, 'name': f'G{i}'})[0], 201)
        status, body = self.api('/api/book', 'POST', {'event_id': 1, 'name': 'Overflow'})
        self.assertEqual(status, 409)
        self.assertIn('capacity reached', body['error'])

    def test_queue_next_processes_in_fifo_order(self):
        for name in ('first', 'second'):
            self.api('/api/book', 'POST', {'event_id': 1, 'name': name})
        status, body = self.api('/api/queue/next', 'POST', {})
        self.assertEqual((status, body['processed']['name'], body['remaining']), (200, 'first', 1))
        body = self.api('/api/queue/next', 'POST', {})[1]
        self.assertEqual((body['processed']['name'], body['remaining']), ('second', 0))

    def test_queue_next_when_empty(self):
        self.assertEqual(self.api('/api/queue/next', 'POST', {}), (200, {'processed': None, 'remaining': 0}))

    def test_booking_works_again_after_processing(self):
        for i in range(5):
            self.api('/api/book', 'POST', {'event_id': 1, 'name': f'G{i}'})
        self.api('/api/queue/next', 'POST', {})
        self.assertEqual(self.api('/api/book', 'POST', {'event_id': 1, 'name': 'New'})[0], 201)


class TestDataStructureEndpoints(ApiTestCase):
    def test_rank_endpoint_is_sorted_by_votes(self):
        status, ranking = self.api('/api/rank')
        self.assertEqual(status, 200)
        self.assertEqual([r['votes'] for r in ranking], [67, 54, 48, 35, 29, 21])
        self.assertEqual(ranking[0]['event']['title'], 'Open Air Qawwali Evening')

    def test_stats_endpoint(self):
        status, stats = self.api('/api/stats')
        self.assertEqual(status, 200)
        self.assertEqual((stats['total_events'], stats['total_votes'], stats['cities']), (6, 254, 3))

    def test_structures_endpoint_exposes_every_structure(self):
        self.api('/api/book', 'POST', {'event_id': 1, 'name': 'Ayesha'})
        status, s = self.api('/api/structures')
        self.assertEqual(status, 200)
        self.assertEqual(len(s['hash_table']), 6)
        dates = [x['date'] for x in s['avl_inorder']]
        self.assertEqual(dates, sorted(dates))
        self.assertEqual(s['avl_height'], 3)
        self.assertEqual(s['circular_queue'], ['EVT-1-00001'])
        self.assertEqual(s['booking_queue'][0]['name'], 'Ayesha')
        self.assertIn('Alhamra Arts Council', s['graph_nodes'])
        self.assertEqual([h['votes'] for h in s['heap']], [67, 54, 48, 35, 29, 21])

    def test_graph_endpoint_defaults(self):
        status, g = self.api('/api/graph')
        self.assertEqual(status, 200)
        self.assertEqual(g['bfs'][0], 'Alhamra Arts Council')
        self.assertEqual(g['dfs'][0], 'Alhamra Arts Council')
        self.assertEqual(g['shortest'], {'distance': 10,
                                         'path': ['Alhamra Arts Council', 'Jilani Park', 'UOL Campus']})
        self.assertIn('Illustrative', g['note'])

    def test_graph_endpoint_custom_start_and_target(self):
        _, g = self.api('/api/graph', query={'start': 'PNCA', 'target': 'Arfa Software Technology Park'})
        self.assertEqual(g['bfs'][0], 'PNCA')
        self.assertEqual(g['shortest']['distance'], 388)

    def test_graph_endpoint_unknown_nodes(self):
        _, g = self.api('/api/graph', query={'start': 'Nowhere', 'target': 'Atlantis'})
        self.assertEqual(g['bfs'], [])
        self.assertEqual(g['dfs'], [])
        self.assertEqual(g['shortest'], {'distance': None, 'path': []})


if __name__ == '__main__':
    unittest.main()
