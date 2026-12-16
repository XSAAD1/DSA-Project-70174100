"""Unit tests for every data structure and algorithm implemented in ds_engine.py.

Covered: DynamicArray, SinglyLinkedList, DoublyLinkedList, Stack, Queue,
CircularQueue, HashTable (separate chaining), Trie, AVLTree, MaxHeap, MinHeap,
Graph (BFS, DFS, Dijkstra).

Run from the project root:
    python -m unittest discover -s tests -v
"""
import heapq
import math
import os
import random
import sys
import unittest
from collections import deque

# Make `import ds_engine` work no matter where the tests are launched from.
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from ds_engine import (  # noqa: E402
    AVLTree, CircularQueue, DoublyLinkedList, DynamicArray, Graph, HashTable,
    MaxHeap, MinHeap, Queue, SinglyLinkedList, Stack, Trie,
)


# --------------------------------------------------------------------------
# 1. Dynamic Array
# --------------------------------------------------------------------------
class TestDynamicArray(unittest.TestCase):
    def test_new_array_is_empty(self):
        arr = DynamicArray()
        self.assertEqual(len(arr), 0)
        self.assertEqual(arr.values(), [])

    def test_append_keeps_insertion_order(self):
        arr = DynamicArray()
        for i in (3, 1, 2):
            arr.append({'id': i})
        self.assertEqual([x['id'] for x in arr.values()], [3, 1, 2])
        self.assertEqual(len(arr), 3)

    def test_grows_to_many_elements(self):
        arr = DynamicArray()
        for i in range(1000):
            arr.append({'id': i})
        self.assertEqual(len(arr), 1000)
        self.assertEqual(arr.values()[999]['id'], 999)

    def test_remove_id_removes_matching_record_only(self):
        arr = DynamicArray()
        for i in (1, 2, 3):
            arr.append({'id': i})
        arr.remove_id(2)
        self.assertEqual([x['id'] for x in arr.values()], [1, 3])

    def test_remove_id_removes_every_duplicate(self):
        arr = DynamicArray()
        for i in (1, 2, 2, 3):
            arr.append({'id': i})
        arr.remove_id(2)
        self.assertEqual([x['id'] for x in arr.values()], [1, 3])

    def test_remove_missing_id_is_noop(self):
        arr = DynamicArray()
        arr.append({'id': 1})
        arr.remove_id(99)
        self.assertEqual(len(arr), 1)

    def test_remove_from_empty_array_is_safe(self):
        arr = DynamicArray()
        arr.remove_id(1)
        self.assertEqual(len(arr), 0)

    def test_record_without_id_key_raises_keyerror(self):
        arr = DynamicArray()
        arr.append({'name': 'no id here'})
        with self.assertRaises(KeyError):
            arr.remove_id(1)


# --------------------------------------------------------------------------
# 2. Singly Linked List
# --------------------------------------------------------------------------
class TestSinglyLinkedList(unittest.TestCase):
    def test_empty_list(self):
        sll = SinglyLinkedList()
        self.assertIsNone(sll.head)
        self.assertIsNone(sll.tail)
        self.assertEqual(sll.size, 0)
        self.assertEqual(sll.values(), [])

    def test_first_append_sets_head_and_tail(self):
        sll = SinglyLinkedList()
        sll.append('a')
        self.assertIs(sll.head, sll.tail)
        self.assertEqual(sll.head.value, 'a')
        self.assertIsNone(sll.head.next)
        self.assertEqual(sll.size, 1)

    def test_append_links_nodes_in_order(self):
        sll = SinglyLinkedList()
        for v in 'abc':
            sll.append(v)
        self.assertEqual(sll.head.value, 'a')
        self.assertEqual(sll.head.next.value, 'b')
        self.assertEqual(sll.tail.value, 'c')
        self.assertIsNone(sll.tail.next)
        self.assertEqual(sll.values(), ['a', 'b', 'c'])
        self.assertEqual(sll.size, 3)

    def test_values_limit_returns_oldest_first(self):
        sll = SinglyLinkedList()
        for v in range(5):
            sll.append(v)
        self.assertEqual(sll.values(2), [0, 1])
        self.assertEqual(sll.values(0), [])
        self.assertEqual(sll.values(50), [0, 1, 2, 3, 4])

    def test_duplicates_are_kept(self):
        sll = SinglyLinkedList()
        for v in ('x', 'x', 'x'):
            sll.append(v)
        self.assertEqual(sll.values(), ['x', 'x', 'x'])
        self.assertEqual(sll.size, 3)


# --------------------------------------------------------------------------
# 3. Doubly Linked List
# --------------------------------------------------------------------------
class TestDoublyLinkedList(unittest.TestCase):
    def test_empty_list(self):
        dll = DoublyLinkedList()
        self.assertIsNone(dll.head)
        self.assertIsNone(dll.tail)
        self.assertEqual(dll.size, 0)
        self.assertEqual(dll.values(), [])

    def test_single_node_has_no_neighbours(self):
        dll = DoublyLinkedList()
        dll.append('only')
        self.assertIs(dll.head, dll.tail)
        self.assertIsNone(dll.head.prev)
        self.assertIsNone(dll.head.next)

    def test_forward_and_backward_links(self):
        dll = DoublyLinkedList()
        for v in 'abc':
            dll.append(v)
        self.assertIsNone(dll.head.prev)
        self.assertIsNone(dll.tail.next)
        self.assertEqual(dll.head.next.value, 'b')
        self.assertEqual(dll.tail.prev.value, 'b')
        self.assertIs(dll.head.next.prev, dll.head)
        self.assertIs(dll.tail.prev.next, dll.tail)

    def test_values_are_returned_oldest_to_newest(self):
        dll = DoublyLinkedList()
        for v in range(5):
            dll.append(v)
        self.assertEqual(dll.values(), [0, 1, 2, 3, 4])
        self.assertEqual(dll.size, 5)

    def test_values_limit_returns_most_recent_items(self):
        """Unlike the singly list, the doubly list walks back from the tail."""
        dll = DoublyLinkedList()
        for v in range(5):
            dll.append(v)
        self.assertEqual(dll.values(2), [3, 4])
        self.assertEqual(dll.values(0), [])
        self.assertEqual(dll.values(99), [0, 1, 2, 3, 4])


# --------------------------------------------------------------------------
# 4. Stack
# --------------------------------------------------------------------------
class TestStack(unittest.TestCase):
    def test_pop_on_empty_stack_returns_none(self):
        s = Stack()
        self.assertIsNone(s.pop())
        self.assertEqual(len(s), 0)

    def test_lifo_order(self):
        s = Stack()
        for v in (1, 2, 3):
            s.push(v)
        self.assertEqual(len(s), 3)
        self.assertEqual([s.pop(), s.pop(), s.pop()], [3, 2, 1])
        self.assertIsNone(s.pop())

    def test_push_after_pop(self):
        s = Stack()
        s.push('a')
        s.push('b')
        s.pop()
        s.push('c')
        self.assertEqual(s.pop(), 'c')
        self.assertEqual(s.pop(), 'a')

    def test_duplicates_and_mixed_types(self):
        s = Stack()
        for v in (1, 1, 'x', {'k': 1}):
            s.push(v)
        self.assertEqual(s.pop(), {'k': 1})
        self.assertEqual(s.pop(), 'x')
        self.assertEqual(s.pop(), 1)
        self.assertEqual(s.pop(), 1)


# --------------------------------------------------------------------------
# 5. Queue (FIFO)
# --------------------------------------------------------------------------
class TestQueue(unittest.TestCase):
    def test_empty_queue(self):
        q = Queue()
        self.assertIsNone(q.dequeue())
        self.assertEqual(len(q), 0)
        self.assertEqual(q.values(), [])
        self.assertFalse(q, 'an empty queue must be falsy (Graph.bfs relies on this)')

    def test_fifo_order(self):
        q = Queue()
        for v in ('first', 'second', 'third'):
            q.enqueue(v)
        self.assertTrue(q)
        self.assertEqual(len(q), 3)
        self.assertEqual(q.dequeue(), 'first')
        self.assertEqual(q.dequeue(), 'second')
        self.assertEqual(q.values(), ['third'])
        self.assertEqual(q.dequeue(), 'third')
        self.assertIsNone(q.dequeue())

    def test_interleaved_enqueue_dequeue(self):
        q = Queue()
        q.enqueue(1)
        q.enqueue(2)
        self.assertEqual(q.dequeue(), 1)
        q.enqueue(3)
        self.assertEqual(q.values(), [2, 3])

    def test_duplicates_are_kept(self):
        q = Queue()
        for _ in range(3):
            q.enqueue('same')
        self.assertEqual(len(q), 3)
        self.assertEqual(q.values(), ['same'] * 3)

    def test_compaction_reclaims_dequeued_space(self):
        q = Queue()
        for i in range(64):
            q.enqueue(i)
        for i in range(31):
            self.assertEqual(q.dequeue(), i)
        self.assertEqual(q.front, 31, 'no compaction before 32 dequeues')
        self.assertEqual(q.dequeue(), 31)
        self.assertEqual(q.front, 0, 'front resets once compaction happens')
        self.assertEqual(len(q.items), 32)
        self.assertEqual(len(q), 32)
        self.assertEqual(q.values(), list(range(32, 64)))

    def test_matches_reference_deque_over_many_operations(self):
        rng = random.Random(2024)
        q, ref = Queue(), deque()
        for step in range(3000):
            if ref and rng.random() < 0.45:
                self.assertEqual(q.dequeue(), ref.popleft())
            else:
                q.enqueue(step)
                ref.append(step)
            self.assertEqual(len(q), len(ref))
        self.assertEqual(q.values(), list(ref))


# --------------------------------------------------------------------------
# 6. Circular Queue
# --------------------------------------------------------------------------
class TestCircularQueue(unittest.TestCase):
    def test_default_capacity_is_five(self):
        cq = CircularQueue()
        self.assertEqual(cq.capacity, 5)
        self.assertEqual(cq.size, 0)

    def test_dequeue_from_empty_returns_none(self):
        cq = CircularQueue(3)
        self.assertIsNone(cq.dequeue())
        self.assertEqual(cq.values(), [])

    def test_enqueue_until_full_then_reject(self):
        cq = CircularQueue(3)
        self.assertTrue(cq.enqueue('a'))
        self.assertTrue(cq.enqueue('b'))
        self.assertTrue(cq.enqueue('c'))
        self.assertFalse(cq.enqueue('d'))
        self.assertEqual(cq.size, 3)
        self.assertEqual(cq.values(), ['a', 'b', 'c'])

    def test_fifo_order(self):
        cq = CircularQueue(4)
        for v in (1, 2, 3):
            cq.enqueue(v)
        self.assertEqual([cq.dequeue(), cq.dequeue(), cq.dequeue()], [1, 2, 3])
        self.assertIsNone(cq.dequeue())

    def test_wrap_around_reuses_freed_slots(self):
        cq = CircularQueue(3)
        for v in 'abc':
            cq.enqueue(v)
        self.assertEqual(cq.dequeue(), 'a')
        self.assertTrue(cq.enqueue('d'))
        self.assertEqual(cq.front, 1)
        self.assertEqual(cq.data, ['d', 'b', 'c'], 'new item physically wraps to slot 0')
        self.assertEqual(cq.values(), ['b', 'c', 'd'], 'logical order is unchanged')

    def test_dequeue_clears_the_slot(self):
        cq = CircularQueue(2)
        cq.enqueue('x')
        cq.dequeue()
        self.assertEqual(cq.data, [None, None])

    def test_full_again_after_wrap(self):
        cq = CircularQueue(2)
        cq.enqueue(1)
        cq.enqueue(2)
        cq.dequeue()
        cq.enqueue(3)
        self.assertFalse(cq.enqueue(4))
        self.assertEqual(cq.values(), [2, 3])

    def test_capacity_one(self):
        cq = CircularQueue(1)
        self.assertTrue(cq.enqueue('x'))
        self.assertFalse(cq.enqueue('y'))
        self.assertEqual(cq.dequeue(), 'x')
        self.assertTrue(cq.enqueue('y'))
        self.assertEqual(cq.values(), ['y'])

    def test_zero_capacity_rejects_everything(self):
        cq = CircularQueue(0)
        self.assertFalse(cq.enqueue('x'))
        self.assertIsNone(cq.dequeue())

    def test_matches_bounded_reference_over_many_operations(self):
        rng = random.Random(7)
        cq, ref, cap = CircularQueue(5), deque(), 5
        for step in range(3000):
            if rng.random() < 0.5:
                accepted = cq.enqueue(step)
                self.assertEqual(accepted, len(ref) < cap)
                if accepted:
                    ref.append(step)
            else:
                self.assertEqual(cq.dequeue(), ref.popleft() if ref else None)
            self.assertEqual(cq.size, len(ref))
            self.assertEqual(cq.values(), list(ref))


# --------------------------------------------------------------------------
# 7. Hash Table (separate chaining)
# --------------------------------------------------------------------------
class TestHashTable(unittest.TestCase):
    def test_empty_table(self):
        ht = HashTable()
        self.assertEqual(ht.count, 0)
        self.assertEqual(ht.capacity, 17)
        self.assertEqual(len(ht.buckets), 17)
        self.assertIsNone(ht.get('missing'))
        self.assertEqual(ht.items(), [])

    def test_put_and_get(self):
        ht = HashTable()
        ht.put('apple', 1)
        ht.put('banana', 2)
        self.assertEqual(ht.get('apple'), 1)
        self.assertEqual(ht.get('banana'), 2)
        self.assertEqual(ht.count, 2)

    def test_put_existing_key_updates_value_without_growing(self):
        ht = HashTable()
        ht.put('k', 'old')
        ht.put('k', 'new')
        self.assertEqual(ht.get('k'), 'new')
        self.assertEqual(ht.count, 1)
        self.assertEqual(len(ht.items()), 1)

    def test_falsy_values_are_stored_correctly(self):
        ht = HashTable()
        ht.put('zero', 0)
        ht.put('empty', '')
        self.assertEqual(ht.get('zero'), 0)
        self.assertEqual(ht.get('empty'), '')

    def test_integer_keys_like_event_ids(self):
        ht = HashTable()
        for i in range(1, 50):
            ht.put(i, f'event-{i}')
        self.assertEqual(ht.get(25), 'event-25')
        self.assertIsNone(ht.get(500))

    def test_int_and_string_keys_do_not_clash(self):
        """1 and '1' land in the same bucket but are different keys."""
        ht = HashTable()
        ht.put(1, 'int')
        ht.put('1', 'str')
        self.assertEqual(ht._index(1), ht._index('1'))
        self.assertEqual(ht.get(1), 'int')
        self.assertEqual(ht.get('1'), 'str')
        self.assertEqual(ht.count, 2)

    def test_index_is_always_inside_the_bucket_array(self):
        ht = HashTable(capacity=11)
        for key in ['', 'a', 'Eventora', 12345, -7, 3.14, 'ünïcødé']:
            self.assertTrue(0 <= ht._index(key) < 11)

    def test_collisions_are_chained_in_one_bucket(self):
        ht = HashTable(capacity=1)  # every key must collide
        for k in ('a', 'b', 'c'):
            ht.put(k, k.upper())
        self.assertEqual(len(ht.buckets[0]), 3)
        self.assertEqual([ht.get(k) for k in 'abc'], ['A', 'B', 'C'])
        self.assertEqual(ht.count, 3)

    def test_remove_from_middle_of_a_chain(self):
        ht = HashTable(capacity=1)
        for k in 'abc':
            ht.put(k, k)
        self.assertTrue(ht.remove('b'))
        self.assertIsNone(ht.get('b'))
        self.assertEqual(ht.get('a'), 'a')
        self.assertEqual(ht.get('c'), 'c')
        self.assertEqual(ht.count, 2)

    def test_remove_missing_key_returns_false(self):
        ht = HashTable()
        ht.put('x', 1)
        self.assertFalse(ht.remove('nope'))
        self.assertEqual(ht.count, 1)

    def test_remove_then_reinsert(self):
        ht = HashTable()
        ht.put('x', 1)
        self.assertTrue(ht.remove('x'))
        self.assertFalse(ht.remove('x'))
        ht.put('x', 2)
        self.assertEqual(ht.get('x'), 2)
        self.assertEqual(ht.count, 1)

    def test_items_returns_all_pairs(self):
        ht = HashTable()
        expected = {f'k{i}': i for i in range(40)}
        for k, v in expected.items():
            ht.put(k, v)
        self.assertEqual(dict(ht.items()), expected)
        self.assertEqual(len(ht.items()), 40)

    def test_many_more_keys_than_buckets(self):
        ht = HashTable(capacity=7)
        for i in range(500):
            ht.put(i, i * 2)
        self.assertEqual(ht.count, 500)
        self.assertTrue(all(ht.get(i) == i * 2 for i in range(500)))


# --------------------------------------------------------------------------
# 8. Trie (autocomplete)
# --------------------------------------------------------------------------
class TestTrie(unittest.TestCase):
    def test_empty_trie_has_no_suggestions(self):
        t = Trie()
        self.assertEqual(t.suggest('a'), [])
        self.assertEqual(t.suggest(''), [])

    def test_basic_prefix_search(self):
        t = Trie()
        for w in ('apple', 'application', 'apt', 'banana'):
            t.insert(w)
        self.assertEqual(t.suggest('app'), ['apple', 'application'])
        self.assertEqual(t.suggest('ban'), ['banana'])

    def test_suggestions_are_alphabetical(self):
        t = Trie()
        for w in ('delta', 'alpha', 'charlie', 'bravo'):
            t.insert(w)
        self.assertEqual(t.suggest(''), ['alpha', 'bravo', 'charlie', 'delta'])

    def test_prefix_that_is_itself_a_word_comes_first(self):
        t = Trie()
        for w in ('Concerto', 'Concert', 'Concert Hall'):
            t.insert(w)
        self.assertEqual(t.suggest('Conc'), ['concert', 'concert hall', 'concerto'])

    def test_search_is_case_insensitive_and_results_are_lowercase(self):
        t = Trie()
        t.insert('Lahore Live Music Night')
        self.assertEqual(t.suggest('LAHORE'), ['lahore live music night'])
        self.assertEqual(t.suggest('lahore l'), ['lahore live music night'])

    def test_unknown_prefix_returns_empty_list(self):
        t = Trie()
        t.insert('hello')
        self.assertEqual(t.suggest('help'), [])
        self.assertEqual(t.suggest('xyz'), [])
        self.assertEqual(t.suggest('hello world'), [])

    def test_prefix_longer_than_any_word_returns_empty_list(self):
        t = Trie()
        t.insert('hi')
        self.assertEqual(t.suggest('hiya'), [])

    def test_duplicate_insert_gives_one_suggestion(self):
        t = Trie()
        t.insert('Festival')
        t.insert('festival')
        t.insert('FESTIVAL')
        self.assertEqual(t.suggest('fest'), ['festival'])

    def test_limit_is_respected(self):
        t = Trie()
        for i in range(10):
            t.insert(f'word{i}')
        self.assertEqual(len(t.suggest('word')), 8, 'default limit is 8')
        self.assertEqual(t.suggest('word', 3), ['word0', 'word1', 'word2'])
        self.assertEqual(t.suggest('word', 0), [])
        self.assertEqual(len(t.suggest('word', 100)), 10)

    def test_words_with_spaces_and_punctuation(self):
        t = Trie()
        t.insert('Campus Tech & AI Workshop')
        self.assertEqual(t.suggest('campus tech &'), ['campus tech & ai workshop'])

    def test_empty_string_word_is_stored_as_a_word(self):
        t = Trie()
        t.insert('')
        self.assertEqual(t.suggest(''), [''])

    def test_non_string_word_is_rejected(self):
        t = Trie()
        with self.assertRaises(AttributeError):
            t.insert(123)
        with self.assertRaises(AttributeError):
            t.insert(None)

    def test_every_suggestion_starts_with_the_prefix(self):
        t = Trie()
        words = ['music', 'museum', 'mural', 'mushroom', 'movie', 'market', 'mu']
        for w in words:
            t.insert(w)
        result = t.suggest('mu', 50)
        self.assertEqual(result, sorted(w for w in words if w.startswith('mu')))


# --------------------------------------------------------------------------
# 9. AVL Tree
# --------------------------------------------------------------------------
def _avl_node_keys(node):
    return [] if node is None else _avl_node_keys(node.left) + [node.key] + _avl_node_keys(node.right)


class TestAVLTree(unittest.TestCase):
    def assert_valid_avl(self, node):
        """Assert balance <= 1 and correct stored height at EVERY node; return height."""
        if node is None:
            return 0
        lh = self.assert_valid_avl(node.left)
        rh = self.assert_valid_avl(node.right)
        self.assertLessEqual(abs(lh - rh), 1, f'node {node.key} is unbalanced')
        self.assertEqual(node.height, 1 + max(lh, rh), f'stale height at {node.key}')
        return 1 + max(lh, rh)

    def assert_valid_tree(self, tree):
        self.assert_valid_avl(tree.root)
        keys = _avl_node_keys(tree.root)
        self.assertEqual(keys, sorted(keys), 'in-order keys must be sorted (BST property)')
        self.assertEqual(len(keys), len(set(keys)), 'no duplicate keys')

    def test_empty_tree(self):
        t = AVLTree()
        self.assertIsNone(t.root)
        self.assertEqual(t.height(), 0)
        self.assertEqual(t.inorder(), [])
        self.assertEqual(t.comparisons, 0)

    def test_single_insert(self):
        t = AVLTree()
        t.insert(10, 'ten')
        self.assertEqual(t.root.key, 10)
        self.assertEqual(t.height(), 1)
        self.assertEqual(t.inorder(), ['ten'])

    def test_left_left_case_rotates_right(self):
        t = AVLTree()
        for k in (30, 20, 10):
            t.insert(k, k)
        self.assertEqual((t.root.key, t.root.left.key, t.root.right.key), (20, 10, 30))
        self.assertEqual(t.height(), 2)

    def test_right_right_case_rotates_left(self):
        t = AVLTree()
        for k in (10, 20, 30):
            t.insert(k, k)
        self.assertEqual((t.root.key, t.root.left.key, t.root.right.key), (20, 10, 30))
        self.assertEqual(t.height(), 2)

    def test_left_right_case_double_rotation(self):
        t = AVLTree()
        for k in (30, 10, 20):
            t.insert(k, k)
        self.assertEqual((t.root.key, t.root.left.key, t.root.right.key), (20, 10, 30))
        self.assertEqual(t.height(), 2)

    def test_right_left_case_double_rotation(self):
        t = AVLTree()
        for k in (10, 30, 20):
            t.insert(k, k)
        self.assertEqual((t.root.key, t.root.left.key, t.root.right.key), (20, 10, 30))
        self.assertEqual(t.height(), 2)

    def test_inorder_returns_values_sorted_by_key(self):
        t = AVLTree()
        for k in (50, 20, 70, 10, 30, 60, 80):
            t.insert(k, f'v{k}')
        self.assertEqual(t.inorder(), ['v10', 'v20', 'v30', 'v50', 'v60', 'v70', 'v80'])
        self.assert_valid_tree(t)

    def test_duplicate_key_updates_value_instead_of_adding_a_node(self):
        t = AVLTree()
        t.insert('2027-01-01', 'first')
        t.insert('2027-01-01', 'second')
        self.assertEqual(t.inorder(), ['second'])
        self.assertEqual(t.height(), 1)

    def test_duplicate_key_inside_larger_tree_keeps_tree_valid(self):
        t = AVLTree()
        for k in range(1, 8):
            t.insert(k, f'old{k}')
        t.insert(4, 'new4')
        self.assertEqual(t.inorder(), ['old1', 'old2', 'old3', 'new4', 'old5', 'old6', 'old7'])
        self.assert_valid_tree(t)

    def test_ascending_inserts_stay_balanced(self):
        t = AVLTree()
        for i in range(1, 1001):
            t.insert(i, i)
        self.assert_valid_tree(t)
        self.assertEqual(t.inorder(), list(range(1, 1001)))
        self.assertLessEqual(t.height(), 1.44 * math.log2(1002))
        self.assertLessEqual(t.height(), 11, 'a plain BST would be 1000 tall')

    def test_descending_inserts_stay_balanced(self):
        t = AVLTree()
        for i in range(1000, 0, -1):
            t.insert(i, i)
        self.assert_valid_tree(t)
        self.assertLessEqual(t.height(), 11)

    def test_perfect_tree_height(self):
        t = AVLTree()
        for k in (4, 2, 6, 1, 3, 5, 7):
            t.insert(k, k)
        self.assertEqual(t.height(), 3)

    def test_random_inserts_preserve_all_avl_invariants(self):
        rng = random.Random(99)
        for _ in range(20):
            t = AVLTree()
            keys = rng.sample(range(10_000), 200)
            for k in keys:
                t.insert(k, k)
            self.assert_valid_tree(t)
            self.assertEqual(t.inorder(), sorted(keys))

    def test_string_keys_like_event_dates(self):
        t = AVLTree()
        for d in ('2027-03-22', '2027-01-18', '2027-02-12'):
            t.insert(d, d)
        self.assertEqual(t.inorder(), ['2027-01-18', '2027-02-12', '2027-03-22'])

    def test_comparisons_counter(self):
        t = AVLTree()
        t.insert(10, 'a')   # empty tree: nothing to compare
        self.assertEqual(t.comparisons, 0)
        t.insert(5, 'b')    # compared with root
        self.assertEqual(t.comparisons, 1)
        t.insert(15, 'c')   # compared with root
        self.assertEqual(t.comparisons, 2)

    def test_mixing_incomparable_key_types_raises_typeerror(self):
        t = AVLTree()
        t.insert(1, 'int key')
        with self.assertRaises(TypeError):
            t.insert('a', 'string key')


# --------------------------------------------------------------------------
# 10. Max Heap (event demand ranking)
# --------------------------------------------------------------------------
class TestMaxHeap(unittest.TestCase):
    def assert_max_heap_property(self, heap):
        for i in range(1, len(heap.a)):
            self.assertGreaterEqual(heap.a[(i - 1) // 2][0], heap.a[i][0])

    def test_empty_heap(self):
        h = MaxHeap()
        self.assertIsNone(h.pop())
        self.assertEqual(h.sorted_items(), [])

    def test_single_element(self):
        h = MaxHeap()
        h.push(5, 'only')
        self.assertEqual(h.pop(), (5, 'only'))
        self.assertIsNone(h.pop())

    def test_pop_returns_highest_priority_first(self):
        h = MaxHeap()
        for p, name in [(48, 'concert'), (35, 'workshop'), (67, 'qawwali'), (21, 'film')]:
            h.push(p, name)
        self.assertEqual(h.pop(), (67, 'qawwali'))
        self.assertEqual(h.pop(), (48, 'concert'))
        self.assertEqual(h.pop(), (35, 'workshop'))
        self.assertEqual(h.pop(), (21, 'film'))
        self.assertIsNone(h.pop())

    def test_root_is_always_the_maximum(self):
        h = MaxHeap()
        for p in (3, 9, 1, 12, 7):
            h.push(p, str(p))
            self.assertEqual(h.a[0][0], max(x[0] for x in h.a))

    def test_heap_property_holds_after_every_operation(self):
        rng = random.Random(5)
        h = MaxHeap()
        for _ in range(300):
            h.push(rng.randint(0, 50), 'x')
            self.assert_max_heap_property(h)
        for _ in range(150):
            h.pop()
            self.assert_max_heap_property(h)

    def test_duplicate_priorities_are_all_returned(self):
        h = MaxHeap()
        h.push(5, 'a')
        h.push(5, 'b')
        h.push(5, 'c')
        h.push(9, 'top')
        self.assertEqual(h.pop(), (9, 'top'))
        rest = [h.pop() for _ in range(3)]
        self.assertEqual({item for _, item in rest}, {'a', 'b', 'c'})
        self.assertTrue(all(p == 5 for p, _ in rest))

    def test_items_never_compared_so_dicts_are_allowed(self):
        """Engine stores dict records; equal priorities must not compare the dicts."""
        h = MaxHeap()
        h.push(1, {'title': 'A'})
        h.push(1, {'title': 'B'})
        self.assertEqual(h.pop()[0], 1)

    def test_zero_and_negative_priorities(self):
        h = MaxHeap()
        for p in (0, -5, 3, -1):
            h.push(p, p)
        self.assertEqual([h.pop()[0] for _ in range(4)], [3, 0, -1, -5])

    def test_sorted_items_is_descending(self):
        h = MaxHeap()
        for p in (2, 9, 1, 5, 5):
            h.push(p, f'e{p}')
        self.assertEqual([p for p, _ in h.sorted_items()], [9, 5, 5, 2, 1])

    def test_sorted_items_does_not_modify_the_heap(self):
        h = MaxHeap()
        for p in (4, 8, 6):
            h.push(p, p)
        snapshot = list(h.a)
        first = h.sorted_items()
        second = h.sorted_items()
        self.assertEqual(first, second)
        self.assertEqual(h.a, snapshot)
        self.assertEqual(h.pop(), (8, 8))

    def test_push_after_pop(self):
        h = MaxHeap()
        h.push(1, 'a')
        h.push(3, 'c')
        h.pop()
        h.push(2, 'b')
        self.assertEqual([h.pop()[0], h.pop()[0]], [2, 1])

    def test_matches_python_sort_on_random_data(self):
        rng = random.Random(11)
        values = [rng.randint(-1000, 1000) for _ in range(500)]
        h = MaxHeap()
        for v in values:
            h.push(v, v)
        self.assertEqual([p for p, _ in h.sorted_items()], sorted(values, reverse=True))
        self.assertEqual([h.pop()[0] for _ in range(len(values))], sorted(values, reverse=True))


# --------------------------------------------------------------------------
# 11. Min Heap (priority processing for Dijkstra)
# --------------------------------------------------------------------------
class TestMinHeap(unittest.TestCase):
    def assert_min_heap_property(self, heap):
        for i in range(1, len(heap.a)):
            self.assertLessEqual(heap.a[(i - 1) // 2], heap.a[i])

    def test_empty_heap(self):
        h = MinHeap()
        self.assertEqual(len(h), 0)
        self.assertIsNone(h.pop())

    def test_pop_returns_smallest_first(self):
        h = MinHeap()
        for v in (7, 2, 8, 1, 5):
            h.push(v)
        self.assertEqual(len(h), 5)
        self.assertEqual([h.pop() for _ in range(5)], [1, 2, 5, 7, 8])
        self.assertEqual(len(h), 0)
        self.assertIsNone(h.pop())

    def test_tuples_are_ordered_by_distance_then_node(self):
        h = MinHeap()
        for item in [(5, 'B'), (2, 'Z'), (2, 'A'), (9, 'C')]:
            h.push(item)
        self.assertEqual(h.pop(), (2, 'A'))
        self.assertEqual(h.pop(), (2, 'Z'))
        self.assertEqual(h.pop(), (5, 'B'))
        self.assertEqual(h.pop(), (9, 'C'))

    def test_duplicates(self):
        h = MinHeap()
        for v in (3, 3, 1, 1):
            h.push(v)
        self.assertEqual([h.pop() for _ in range(4)], [1, 1, 3, 3])

    def test_negative_numbers_and_floats(self):
        h = MinHeap()
        for v in (0.5, -2, 3, -2.5, 0):
            h.push(v)
        self.assertEqual([h.pop() for _ in range(5)], [-2.5, -2, 0, 0.5, 3])

    def test_heap_property_holds_after_every_operation(self):
        rng = random.Random(21)
        h = MinHeap()
        for _ in range(300):
            h.push(rng.randint(0, 100))
            self.assert_min_heap_property(h)
        for _ in range(150):
            h.pop()
            self.assert_min_heap_property(h)

    def test_interleaved_push_pop_matches_heapq(self):
        rng = random.Random(33)
        mine, ref = MinHeap(), []
        for _ in range(2000):
            if ref and rng.random() < 0.4:
                self.assertEqual(mine.pop(), heapq.heappop(ref))
            else:
                v = rng.randint(0, 500)
                mine.push(v)
                heapq.heappush(ref, v)
            self.assertEqual(len(mine), len(ref))


# --------------------------------------------------------------------------
# 12-15. Graph + BFS + DFS + Dijkstra
# --------------------------------------------------------------------------
def make_sample_graph():
    """
        A --1-- B --2-- D --3-- E
         \\             /
          5--- C ---1--
    Undirected. Cheapest A->C goes A-B-D-C (cost 4), not the direct edge (5).
    """
    g = Graph()
    for a, b, w in [('A', 'B', 1), ('A', 'C', 5), ('B', 'D', 2), ('C', 'D', 1), ('D', 'E', 3)]:
        g.add_edge(a, b, w)
    return g


class TestGraphStructure(unittest.TestCase):
    def test_new_graph_is_empty(self):
        self.assertEqual(Graph().adj, {})

    def test_edges_are_undirected(self):
        g = Graph()
        g.add_edge('A', 'B', 4)
        self.assertEqual(g.adj['A'], [('B', 4)])
        self.assertEqual(g.adj['B'], [('A', 4)])

    def test_nodes_are_created_automatically(self):
        g = Graph()
        g.add_edge('X', 'Y', 1)
        self.assertEqual(set(g.adj), {'X', 'Y'})

    def test_multiple_edges_from_one_node(self):
        g = make_sample_graph()
        self.assertEqual(g.adj['D'], [('B', 2), ('C', 1), ('E', 3)])

    def test_negative_weight_is_rejected_and_graph_unchanged(self):
        g = Graph()
        with self.assertRaises(ValueError):
            g.add_edge('A', 'B', -1)
        self.assertEqual(g.adj, {}, 'a rejected edge must not leave partial nodes behind')

    def test_zero_weight_is_allowed(self):
        g = Graph()
        g.add_edge('A', 'B', 0)
        self.assertEqual(g.dijkstra('A', 'B'), {'distance': 0, 'path': ['A', 'B']})


class TestBFS(unittest.TestCase):
    def test_visits_level_by_level(self):
        self.assertEqual(make_sample_graph().bfs('A'), ['A', 'B', 'C', 'D', 'E'])

    def test_bfs_from_a_different_start(self):
        self.assertEqual(make_sample_graph().bfs('E'), ['E', 'D', 'B', 'C', 'A'])

    def test_unknown_start_returns_empty_list(self):
        self.assertEqual(make_sample_graph().bfs('ZZZ'), [])
        self.assertEqual(Graph().bfs('A'), [])

    def test_isolated_node_returns_only_itself(self):
        g = Graph()
        g.adj['Lonely'] = []
        self.assertEqual(g.bfs('Lonely'), ['Lonely'])

    def test_only_reachable_component_is_visited(self):
        g = Graph()
        g.add_edge('A', 'B', 1)
        g.add_edge('X', 'Y', 1)
        self.assertEqual(g.bfs('A'), ['A', 'B'])

    def test_cycle_does_not_loop_forever(self):
        g = Graph()
        for a, b in [('A', 'B'), ('B', 'C'), ('C', 'A')]:
            g.add_edge(a, b, 1)
        self.assertEqual(g.bfs('A'), ['A', 'B', 'C'])

    def test_self_loop_and_parallel_edges_visit_each_node_once(self):
        g = Graph()
        g.add_edge('A', 'A', 1)
        g.add_edge('A', 'B', 1)
        g.add_edge('A', 'B', 2)
        self.assertEqual(g.bfs('A'), ['A', 'B'])

    def test_visits_nodes_in_non_decreasing_hop_distance(self):
        g = Graph()
        for a, b in [(0, 1), (0, 2), (1, 3), (2, 4), (3, 5), (4, 5), (5, 6)]:
            g.add_edge(a, b, 1)
        hops = {0: 0, 1: 1, 2: 1, 3: 2, 4: 2, 5: 3, 6: 4}
        order = g.bfs(0)
        self.assertEqual(sorted(order), list(range(7)))
        self.assertEqual([hops[n] for n in order], sorted(hops[n] for n in order))


class TestDFS(unittest.TestCase):
    def test_goes_deep_before_wide(self):
        self.assertEqual(make_sample_graph().dfs('A'), ['A', 'B', 'D', 'C', 'E'])

    def test_dfs_differs_from_bfs_on_same_graph(self):
        g = make_sample_graph()
        self.assertNotEqual(g.dfs('A'), g.bfs('A'))
        self.assertEqual(sorted(g.dfs('A')), sorted(g.bfs('A')))

    def test_unknown_start_returns_empty_list(self):
        self.assertEqual(make_sample_graph().dfs('ZZZ'), [])
        self.assertEqual(Graph().dfs('A'), [])

    def test_isolated_node(self):
        g = Graph()
        g.adj['Lonely'] = []
        self.assertEqual(g.dfs('Lonely'), ['Lonely'])

    def test_only_reachable_component_is_visited(self):
        g = Graph()
        g.add_edge('A', 'B', 1)
        g.add_edge('X', 'Y', 1)
        self.assertEqual(g.dfs('X'), ['X', 'Y'])

    def test_cycle_and_self_loop_do_not_loop_forever(self):
        g = Graph()
        g.add_edge('A', 'B', 1)
        g.add_edge('B', 'C', 1)
        g.add_edge('C', 'A', 1)
        g.add_edge('A', 'A', 1)
        self.assertEqual(g.dfs('A'), ['A', 'B', 'C'])

    def test_long_path_does_not_hit_recursion_limit(self):
        g = Graph()
        n = 5000  # deeper than Python's default recursion limit
        for i in range(n - 1):
            g.add_edge(i, i + 1, 1)
        self.assertEqual(g.dfs(0), list(range(n)))
        self.assertEqual(g.bfs(0), list(range(n)))

    def test_visits_exactly_the_reachable_nodes_in_random_graphs(self):
        rng = random.Random(3)
        for _ in range(30):
            g = Graph()
            for _ in range(rng.randint(3, 25)):
                g.add_edge(rng.randint(0, 14), rng.randint(0, 14), rng.randint(1, 9))
            start = rng.choice(list(g.adj))
            seen, stack = set(), [start]
            while stack:  # independent reachability oracle
                u = stack.pop()
                if u not in seen:
                    seen.add(u)
                    stack.extend(v for v, _ in g.adj[u])
            for order in (g.dfs(start), g.bfs(start)):
                self.assertEqual(set(order), seen)
                self.assertEqual(len(order), len(set(order)), 'no node visited twice')
                self.assertEqual(order[0], start)


class TestDijkstra(unittest.TestCase):
    def test_indirect_route_beats_direct_edge(self):
        self.assertEqual(make_sample_graph().dijkstra('A', 'C'),
                         {'distance': 4, 'path': ['A', 'B', 'D', 'C']})

    def test_longest_route_in_sample_graph(self):
        self.assertEqual(make_sample_graph().dijkstra('A', 'E'),
                         {'distance': 6, 'path': ['A', 'B', 'D', 'E']})

    def test_graph_is_undirected_so_reverse_route_works(self):
        self.assertEqual(make_sample_graph().dijkstra('E', 'A'),
                         {'distance': 6, 'path': ['E', 'D', 'B', 'A']})

    def test_start_equals_target(self):
        self.assertEqual(make_sample_graph().dijkstra('C', 'C'),
                         {'distance': 0, 'path': ['C']})

    def test_unreachable_target(self):
        g = Graph()
        g.add_edge('A', 'B', 1)
        g.add_edge('X', 'Y', 1)
        self.assertEqual(g.dijkstra('A', 'Y'), {'distance': None, 'path': []})

    def test_isolated_target_node(self):
        g = Graph()
        g.add_edge('A', 'B', 1)
        g.adj['Island'] = []
        self.assertEqual(g.dijkstra('A', 'Island'), {'distance': None, 'path': []})

    def test_unknown_nodes(self):
        g = make_sample_graph()
        none_result = {'distance': None, 'path': []}
        self.assertEqual(g.dijkstra('ZZZ', 'A'), none_result)
        self.assertEqual(g.dijkstra('A', 'ZZZ'), none_result)
        self.assertEqual(g.dijkstra('ZZZ', 'YYY'), none_result)
        self.assertEqual(Graph().dijkstra('A', 'B'), none_result)

    def test_parallel_edges_use_the_cheapest(self):
        g = Graph()
        g.add_edge('A', 'B', 10)
        g.add_edge('A', 'B', 3)
        self.assertEqual(g.dijkstra('A', 'B'), {'distance': 3, 'path': ['A', 'B']})

    def test_float_weights(self):
        g = Graph()
        g.add_edge('A', 'B', 0.5)
        g.add_edge('B', 'C', 0.25)
        g.add_edge('A', 'C', 1.0)
        self.assertEqual(g.dijkstra('A', 'C'), {'distance': 0.75, 'path': ['A', 'B', 'C']})

    def test_zero_weight_edges(self):
        g = Graph()
        g.add_edge('A', 'B', 0)
        g.add_edge('B', 'C', 0)
        g.add_edge('A', 'C', 1)
        self.assertEqual(g.dijkstra('A', 'C'), {'distance': 0, 'path': ['A', 'B', 'C']})

    def test_greedy_first_step_is_not_always_best(self):
        """The cheapest first edge (A-B=1) leads to an expensive detour."""
        g = Graph()
        g.add_edge('A', 'B', 1)
        g.add_edge('B', 'T', 100)
        g.add_edge('A', 'C', 5)
        g.add_edge('C', 'T', 5)
        self.assertEqual(g.dijkstra('A', 'T'), {'distance': 10, 'path': ['A', 'C', 'T']})

    def test_path_endpoints_and_edges_are_valid(self):
        g = make_sample_graph()
        result = g.dijkstra('A', 'E')
        path = result['path']
        self.assertEqual((path[0], path[-1]), ('A', 'E'))
        total = 0
        for u, v in zip(path, path[1:]):
            total += min(w for n, w in g.adj[u] if n == v)
        self.assertEqual(total, result['distance'])

    def test_matches_floyd_warshall_on_random_graphs(self):
        """Compare against an independent all-pairs shortest-path algorithm."""
        rng = random.Random(1234)
        for _ in range(25):
            g = Graph()
            for _ in range(rng.randint(5, 30)):
                g.add_edge(rng.randint(0, 11), rng.randint(0, 11), rng.randint(1, 20))
            nodes = list(g.adj)
            dist = {a: {b: (0 if a == b else math.inf) for b in nodes} for a in nodes}
            for u in nodes:
                for v, w in g.adj[u]:
                    dist[u][v] = min(dist[u][v], w)
            for k in nodes:
                for i in nodes:
                    for j in nodes:
                        if dist[i][k] + dist[k][j] < dist[i][j]:
                            dist[i][j] = dist[i][k] + dist[k][j]
            for s in nodes:
                for t in nodes:
                    result = g.dijkstra(s, t)
                    if math.isinf(dist[s][t]):
                        self.assertEqual(result, {'distance': None, 'path': []})
                    else:
                        self.assertEqual(result['distance'], dist[s][t], f'{s}->{t}')
                        self.assertEqual(result['path'][0], s)
                        self.assertEqual(result['path'][-1], t)
                        cost = sum(min(w for n, w in g.adj[u] if n == v)
                                   for u, v in zip(result['path'], result['path'][1:]))
                        self.assertEqual(cost, result['distance'])


if __name__ == '__main__':
    unittest.main()
