"""Integration tests for EventoraEngine: the class that wires every data structure together.

These tests check that the dynamic array, hash table, trie, AVL tree, max heap,
graph, linked lists, stack, queue and circular queue stay synchronised when
events are added, voted on, undone, viewed and booked.
"""
import os
import sys
import unittest

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from ds_engine import EventoraEngine  # noqa: E402

NEW_EVENT = {
    'title': 'Poetry Night', 'category': 'Culture', 'city': 'Multan',
    'venue': 'Fort Kohna Qasim Bagh', 'date': '2027-05-01',
}
ALHAMRA = 'Alhamra Arts Council'
UOL = 'UOL Campus'
ARFA = 'Arfa Software Technology Park'


class EngineTestCase(unittest.TestCase):
    def setUp(self):
        self.e = EventoraEngine()

    def first_id(self):
        return self.e.events.values()[0]['id']

    def assert_indexes_in_sync(self):
        """Every structure must describe exactly the events in the dynamic array."""
        events = self.e.events.values()
        ids = sorted(ev['id'] for ev in events)
        self.assertEqual(sorted(k for k, _ in self.e.by_id.items()), ids)
        self.assertEqual(self.e.by_id.count, len(events))
        self.assertEqual(sorted(ev['id'] for ev in self.e.date_tree.inorder()), ids)
        self.assertEqual(sorted(r['event']['id'] for r in self.e.rank()), ids)
        for ev in events:
            self.assertIn(ev['title'].casefold(), self.e.trie.suggest(ev['title'], 50))
            self.assertIn(ev['venue'], self.e.graph.adj)


class TestInitialState(EngineTestCase):
    def test_six_sample_events_with_sequential_ids(self):
        self.assertEqual([ev['id'] for ev in self.e.events.values()], [1, 2, 3, 4, 5, 6])
        self.assertEqual(self.e.next_id, 7)

    def test_every_event_has_the_expected_fields(self):
        keys = {'id', 'title', 'category', 'city', 'venue', 'date', 'votes', 'description'}
        for ev in self.e.events.values():
            self.assertEqual(set(ev), keys)

    def test_all_indexes_start_in_sync(self):
        self.assert_indexes_in_sync()

    def test_stats(self):
        s = self.e.stats()
        self.assertEqual(s['total_events'], 6)
        self.assertEqual(s['total_votes'], 254)
        self.assertEqual(s['cities'], 3)
        self.assertEqual(s['pending_bookings'], 0)
        self.assertEqual(s['capacity'], 5)
        self.assertEqual(s['avl_height'], 3)

    def test_hash_table_lookup_by_id(self):
        self.assertEqual(self.e.by_id.get(1)['title'], 'Lahore Live Music Night')
        self.assertEqual(self.e.by_id.get(6)['venue'], 'Port Grand')
        self.assertIsNone(self.e.by_id.get(999))

    def test_avl_orders_events_by_date(self):
        dates = [ev['date'] for ev in self.e.date_tree.inorder()]
        self.assertEqual(dates, sorted(dates))
        self.assertEqual(dates[0], '2027-01-18')
        self.assertEqual(dates[-1], '2027-03-22')

    def test_trie_autocomplete_on_sample_titles(self):
        self.assertEqual(self.e.trie.suggest('lahore'), ['lahore live music night'])
        self.assertEqual(self.e.trie.suggest('zzz'), [])
        self.assertEqual(len(self.e.trie.suggest('')), 6)

    def test_graph_contains_every_event_venue(self):
        for ev in self.e.events.values():
            self.assertIn(ev['venue'], self.e.graph.adj)


class TestVenueGraph(EngineTestCase):
    def test_shortest_route_prefers_cheaper_two_hop_path(self):
        self.assertEqual(self.e.graph.dijkstra(ALHAMRA, UOL),
                         {'distance': 10, 'path': [ALHAMRA, 'Jilani Park', UOL]})

    def test_direct_edge_wins_when_cheapest(self):
        self.assertEqual(self.e.graph.dijkstra(ALHAMRA, ARFA),
                         {'distance': 5, 'path': [ALHAMRA, ARFA]})

    def test_long_multi_hop_routes(self):
        self.assertEqual(self.e.graph.dijkstra('PNCA', ARFA),
                         {'distance': 388, 'path': ['PNCA', 'Jilani Park', ALHAMRA, ARFA]})
        self.assertEqual(self.e.graph.dijkstra('Port Grand', UOL)['distance'], 1210)

    def test_bfs_and_dfs_reach_every_venue(self):
        venues = {ev['venue'] for ev in self.e.events.values()}
        self.assertEqual(set(self.e.graph.bfs(ALHAMRA)), venues | {'Jilani Park', UOL, ARFA})
        self.assertEqual(set(self.e.graph.dfs(ALHAMRA)), set(self.e.graph.bfs(ALHAMRA)))

    def test_new_event_venue_is_an_isolated_node_until_connected(self):
        self.e.add_event(NEW_EVENT)
        self.assertIn(NEW_EVENT['venue'], self.e.graph.adj)
        self.assertEqual(self.e.graph.bfs(NEW_EVENT['venue']), [NEW_EVENT['venue']])
        self.assertEqual(self.e.graph.dijkstra(ALHAMRA, NEW_EVENT['venue']),
                         {'distance': None, 'path': []})

    def test_event_at_existing_venue_does_not_duplicate_the_node(self):
        before = len(self.e.graph.adj)
        self.e.add_event({**NEW_EVENT, 'venue': ALHAMRA})
        self.assertEqual(len(self.e.graph.adj), before)


class TestAddEvent(EngineTestCase):
    def test_add_event_creates_record_with_defaults(self):
        ev = self.e.add_event(NEW_EVENT)
        self.assertEqual(ev['id'], 7)
        self.assertEqual(ev['votes'], 0)
        self.assertEqual(ev['description'], 'Community-requested event')
        self.assertEqual(self.e.next_id, 8)

    def test_add_event_strips_whitespace_and_keeps_description(self):
        ev = self.e.add_event({'title': '  Padded Title  ', 'category': ' Music ', 'city': ' Lahore ',
                               'venue': ' Hall ', 'date': '2027-06-01', 'description': '  Nice night  '})
        self.assertEqual((ev['title'], ev['category'], ev['city'], ev['venue']),
                         ('Padded Title', 'Music', 'Lahore', 'Hall'))
        self.assertEqual(ev['description'], 'Nice night')

    def test_blank_description_falls_back_to_default(self):
        ev = self.e.add_event({**NEW_EVENT, 'description': '   '})
        self.assertEqual(ev['description'], 'Community-requested event')

    def test_new_event_appears_in_every_structure(self):
        ev = self.e.add_event(NEW_EVENT)
        self.assertIs(self.e.by_id.get(ev['id']), ev)
        self.assertEqual(self.e.trie.suggest('poetry'), ['poetry night'])
        self.assertIn(ev, self.e.date_tree.inorder())
        self.assertIn(ev, [r['event'] for r in self.e.rank()])
        self.assertEqual(len(self.e.events), 7)
        self.assert_indexes_in_sync()

    def test_missing_required_key_raises_keyerror(self):
        for key in ('title', 'category', 'city', 'venue', 'date'):
            data = {k: v for k, v in NEW_EVENT.items() if k != key}
            with self.assertRaises(KeyError):
                self.e.add_event(data)

    def test_failed_add_does_not_change_state(self):
        with self.assertRaises(KeyError):
            self.e.add_event({'title': 'incomplete'})
        self.assertEqual(len(self.e.events), 6)
        self.assertEqual(self.e.next_id, 7)
        self.assertEqual(len(self.e.undo), 0)

    def test_two_events_on_same_date_both_stay_in_avl_tree(self):
        a = self.e.add_event({**NEW_EVENT, 'title': 'One', 'date': '2027-09-09'})
        b = self.e.add_event({**NEW_EVENT, 'title': 'Two', 'date': '2027-09-09'})
        inorder = self.e.date_tree.inorder()
        self.assertIn(a, inorder)
        self.assertIn(b, inorder)
        self.assertEqual(len(inorder), 8)

    def test_same_title_twice_keeps_one_trie_suggestion_but_two_events(self):
        self.e.add_event(NEW_EVENT)
        self.e.add_event(NEW_EVENT)
        self.assertEqual(self.e.trie.suggest('poetry'), ['poetry night'])
        self.assertEqual(len(self.e.events), 8)


class TestVoting(EngineTestCase):
    def test_vote_increments_and_returns_event(self):
        ev = self.e.vote(1)
        self.assertEqual(ev['votes'], 49)
        self.assertEqual(self.e.by_id.get(1)['votes'], 49)

    def test_vote_accepts_numeric_string_id(self):
        self.assertEqual(self.e.vote('2')['votes'], 36)

    def test_vote_for_unknown_event_returns_none_and_changes_nothing(self):
        self.assertIsNone(self.e.vote(999))
        self.assertEqual(self.e.stats()['total_votes'], 254)
        self.assertEqual(len(self.e.undo), 0)

    def test_vote_with_garbage_id_raises(self):
        with self.assertRaises(ValueError):
            self.e.vote('abc')
        with self.assertRaises(TypeError):
            self.e.vote(None)

    def test_vote_reorders_the_max_heap_ranking(self):
        self.assertEqual(self.e.rank()[0]['event']['id'], 3)      # 67 votes
        self.assertEqual(self.e.rank()[1]['event']['id'], 6)      # 54 votes
        for _ in range(14):                                       # 54 + 14 = 68 > 67
            self.e.vote(6)
        ranking = self.e.rank()
        self.assertEqual(ranking[0]['event']['id'], 6)
        self.assertEqual(ranking[0]['votes'], 68)
        self.assertEqual(ranking[1]['event']['id'], 3)

    def test_rank_is_sorted_descending_and_complete(self):
        votes = [r['votes'] for r in self.e.rank()]
        self.assertEqual(votes, sorted(votes, reverse=True))
        self.assertEqual(votes, [67, 54, 48, 35, 29, 21])

    def test_rank_votes_match_event_votes(self):
        self.e.vote(5)
        for r in self.e.rank():
            self.assertEqual(r['votes'], r['event']['votes'])

    def test_indexes_stay_in_sync_after_many_votes(self):
        for i in range(30):
            self.e.vote(1 + i % 6)
        self.assert_indexes_in_sync()
        self.assertEqual(self.e.stats()['total_votes'], 254 + 30)


class TestUndo(EngineTestCase):
    def test_undo_with_nothing_to_undo(self):
        self.assertEqual(self.e.undo_last(), 'Nothing to undo.')

    def test_undo_vote_restores_previous_count_and_ranking(self):
        self.e.vote(6)
        self.e.vote(6)
        self.assertEqual(self.e.undo_last(), 'Last vote has been undone.')
        self.assertEqual(self.e.by_id.get(6)['votes'], 55)
        self.e.undo_last()
        self.assertEqual(self.e.by_id.get(6)['votes'], 54)
        self.assertEqual([r['votes'] for r in self.e.rank()], [67, 54, 48, 35, 29, 21])

    def test_undo_add_event_removes_it_from_every_structure(self):
        ev = self.e.add_event(NEW_EVENT)
        self.assertEqual(self.e.undo_last(), 'Last event creation has been undone.')
        self.assertIsNone(self.e.by_id.get(ev['id']))
        self.assertNotIn(ev, self.e.date_tree.inorder())
        self.assertNotIn(ev['id'], [r['event']['id'] for r in self.e.rank()])
        self.assertEqual(self.e.trie.suggest('poetry'), [])
        self.assertNotIn(NEW_EVENT['venue'], self.e.graph.adj)
        self.assertEqual(len(self.e.events), 6)
        self.assert_indexes_in_sync()

    def test_undo_is_last_in_first_out_across_action_types(self):
        ev = self.e.add_event(NEW_EVENT)
        self.e.vote(ev['id'])
        self.e.vote(1)
        self.assertEqual(self.e.undo_last(), 'Last vote has been undone.')    # vote(1)
        self.assertEqual(self.e.by_id.get(1)['votes'], 48)
        self.assertEqual(self.e.undo_last(), 'Last vote has been undone.')    # vote(new)
        self.assertEqual(ev['votes'], 0)
        self.assertEqual(self.e.undo_last(), 'Last event creation has been undone.')
        self.assertEqual(self.e.undo_last(), 'Nothing to undo.')

    def test_ids_are_not_reused_after_undoing_an_add(self):
        first = self.e.add_event(NEW_EVENT)
        self.e.undo_last()
        second = self.e.add_event(NEW_EVENT)
        self.assertEqual(first['id'], 7)
        self.assertEqual(second['id'], 8)

    def test_undo_vote_for_event_that_was_removed_is_safe(self):
        ev = self.e.add_event(NEW_EVENT)
        self.e.vote(ev['id'])
        # Remove the event behind the stack's back, then undo the vote on it.
        self.e.events.remove_id(ev['id'])
        self.e._rebuild_indexes()
        self.assertEqual(self.e.undo_last(), 'Last vote has been undone.')

    def test_undo_does_not_touch_bookings_or_history(self):
        self.e.view_event(1)
        self.e.book(1, 'Ayesha')
        self.assertEqual(self.e.undo_last(), 'Nothing to undo.')
        self.assertEqual(len(self.e.booking_queue), 1)
        self.assertEqual(self.e.history.values(), ['Lahore Live Music Night'])


class TestViewHistory(EngineTestCase):
    def test_view_returns_event_and_records_title_in_both_lists(self):
        ev = self.e.view_event(1)
        self.assertEqual(ev['title'], 'Lahore Live Music Night')
        self.assertEqual(self.e.recent.values(), ['Lahore Live Music Night'])
        self.assertEqual(self.e.history.values(), ['Lahore Live Music Night'])

    def test_view_unknown_event_returns_none_and_records_nothing(self):
        self.assertIsNone(self.e.view_event(999))
        self.assertEqual(self.e.recent.values(), [])
        self.assertEqual(self.e.history.values(), [])

    def test_views_are_recorded_in_order_with_duplicates(self):
        for eid in (3, 1, 3):
            self.e.view_event(eid)
        expected = ['Open Air Qawwali Evening', 'Lahore Live Music Night', 'Open Air Qawwali Evening']
        self.assertEqual(self.e.recent.values(), expected)
        self.assertEqual(self.e.history.values(), expected)
        self.assertEqual(self.e.recent.size, 3)

    def test_limits_return_first_n_vs_last_n(self):
        for eid in (1, 2, 3, 4):
            self.e.view_event(eid)
        self.assertEqual(self.e.recent.values(2), ['Lahore Live Music Night', 'Campus Tech & AI Workshop'])
        self.assertEqual(self.e.history.values(2), ['Open Air Qawwali Evening', 'Startup Founders Meetup'])

    def test_view_does_not_change_votes(self):
        self.e.view_event(1)
        self.assertEqual(self.e.by_id.get(1)['votes'], 48)


class TestBookings(EngineTestCase):
    def test_successful_booking(self):
        item, err = self.e.book(1, '  Ayesha  ')
        self.assertIsNone(err)
        self.assertEqual(item['name'], 'Ayesha')
        self.assertEqual(item['event_id'], 1)
        self.assertEqual(item['event'], 'Lahore Live Music Night')
        self.assertEqual(item['ticket_ref'], 'EVT-1-00001')
        self.assertEqual(len(self.e.booking_queue), 1)
        self.assertEqual(self.e.seat_ring.values(), ['EVT-1-00001'])

    def test_ticket_numbers_increment_across_events(self):
        a, _ = self.e.book(1, 'A')
        b, _ = self.e.book(3, 'B')
        self.assertEqual((a['ticket_ref'], b['ticket_ref']), ('EVT-1-00001', 'EVT-3-00002'))

    def test_booking_unknown_event(self):
        self.assertEqual(self.e.book(999, 'X'), (None, 'Event not found.'))
        self.assertEqual(len(self.e.booking_queue), 0)

    def test_booking_accepts_string_event_id(self):
        item, err = self.e.book('2', 'X')
        self.assertIsNone(err)
        self.assertEqual(item['event_id'], 2)

    def test_capacity_is_five_then_rejects(self):
        for i in range(5):
            item, err = self.e.book(1, f'Guest {i}')
            self.assertIsNone(err)
        item, err = self.e.book(1, 'Overflow')
        self.assertIsNone(item)
        self.assertIn('capacity reached', err)
        self.assertEqual(len(self.e.booking_queue), 5)
        self.assertEqual(self.e.seat_ring.size, 5)

    def test_rejected_booking_does_not_consume_a_ticket_number(self):
        for i in range(5):
            self.e.book(1, f'G{i}')
        self.e.book(1, 'Overflow')
        self.e.process_booking()
        item, _ = self.e.book(1, 'Next')
        self.assertEqual(item['ticket_ref'], 'EVT-1-00006')

    def test_process_booking_is_fifo(self):
        for name in ('first', 'second', 'third'):
            self.e.book(1, name)
        self.assertEqual(self.e.process_booking()['name'], 'first')
        self.assertEqual(self.e.process_booking()['name'], 'second')
        self.assertEqual(self.e.process_booking()['name'], 'third')

    def test_process_booking_on_empty_queue(self):
        self.assertIsNone(self.e.process_booking())
        self.assertEqual(self.e.seat_ring.size, 0)

    def test_processing_frees_a_seat_and_ring_wraps_around(self):
        refs = [self.e.book(1, f'G{i}')[0]['ticket_ref'] for i in range(5)]
        self.e.process_booking()
        self.assertEqual(self.e.seat_ring.size, 4)
        item, err = self.e.book(1, 'Late')
        self.assertIsNone(err)
        self.assertEqual(self.e.seat_ring.values(), refs[1:] + [item['ticket_ref']])

    def test_queue_and_ring_stay_in_step(self):
        for round_ in range(4):
            for i in range(3):
                self.e.book(1, f'r{round_}g{i}')
            self.e.process_booking()
            self.e.process_booking()
            self.assertEqual(len(self.e.booking_queue), self.e.seat_ring.size)
            self.assertEqual([b['ticket_ref'] for b in self.e.booking_queue.values()],
                             self.e.seat_ring.values())

    def test_stats_report_pending_bookings(self):
        self.e.book(1, 'A')
        self.e.book(2, 'B')
        self.assertEqual(self.e.stats()['pending_bookings'], 2)
        self.e.process_booking()
        self.assertEqual(self.e.stats()['pending_bookings'], 1)


class TestStats(EngineTestCase):
    def test_stats_track_adds_votes_and_undo(self):
        self.e.add_event(NEW_EVENT)                 # new city + new event
        self.e.vote(1)
        s = self.e.stats()
        self.assertEqual((s['total_events'], s['total_votes'], s['cities']), (7, 255, 4))
        self.e.undo_last()
        self.e.undo_last()
        s = self.e.stats()
        self.assertEqual((s['total_events'], s['total_votes'], s['cities']), (6, 254, 3))

    def test_avl_height_stays_logarithmic_with_many_events(self):
        for i in range(200):
            self.e.add_event({**NEW_EVENT, 'title': f'Event {i}', 'date': f'2028-{1 + i % 12:02d}-{1 + i % 28:02d}'})
        self.assertEqual(self.e.stats()['total_events'], 206)
        self.assertLessEqual(self.e.stats()['avl_height'], 12)
        self.assert_indexes_in_sync()


if __name__ == '__main__':
    unittest.main()
