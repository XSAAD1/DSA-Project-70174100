# EVENTORA
## Community-Powered Event Discovery Platform
### Data Structures and Algorithms — Project Report

**Project type:** Web-based academic prototype  
**Implementation language:** Python  
**Frontend:** HTML, CSS, JavaScript  
**Backend interface:** Python WSGI (standard library)  
**Core focus:** Custom Data Structures and algorithmic operations

---

## 1. Abstract

Eventora is a community-powered event discovery prototype. It allows people to browse experiences, search for events, vote for the activities they want in their city, request new events, and submit booking requests. The purpose of the project is to demonstrate how Data Structures support practical application features rather than presenting structures only as isolated classroom examples.

The application uses a dynamic array to maintain event records, linked lists to track browsing activity, a stack for undo, a queue and circular queue for booking flow, a hash table for event lookup, a Trie for prefix autocomplete, an AVL tree for date ordering, heaps for demand ranking and shortest-path priority processing, and a graph for venue-network traversal. A responsive web interface exposes these operations through a simple user workflow.

## 2. Problem Statement

People often discover events through scattered social posts and may not find a simple way to express demand for an event that is not yet available. Organizers also need a signal of which experiences a community is interested in. Eventora models a small event-discovery system in which users can explore existing events, vote for them, and submit new ideas. The system is also used to demonstrate the selection of appropriate Data Structures for common operations such as lookup, ordering, ranking, history, and traversal.

## 3. Objectives

1. Build a usable event-discovery web prototype.
2. Apply multiple Data Structures to real application features.
3. Implement core structures and algorithms manually in Python.
4. Demonstrate searching, sorting/ranking, traversal, booking order, and undo.
5. Explain the time complexity and practical reason for each structure.
6. Validate the most important operations with repeatable automated tests.

## 4. Main Features

- Browse seeded sample events and inspect event details.
- Search by event title, category, or city.
- Receive title-prefix suggestions through Trie traversal.
- Vote for an event and see demand rankings update.
- Submit a community event request.
- Undo the most recent vote or event creation.
- Submit booking requests to a FIFO queue.
- Enforce a five-item pending booking capacity using a circular queue.
- Process the next booking in FIFO order.
- Explore venue connections using BFS, DFS, and Dijkstra.
- Inspect structure counts and selected internal state in the Data Structures Lab.

## 5. System Architecture

```mermaid
flowchart TD
    U[User in Chrome] --> F[HTML / CSS / JavaScript Interface]
    F --> API[Python WSGI Application]
    API --> E[Eventora Engine]
    E --> A[Dynamic Array]
    E --> L[Linked Lists]
    E --> S[Stack]
    E --> Q[Queue and Circular Queue]
    E --> H[Hash Table and Trie]
    E --> T[AVL Tree]
    E --> HP[Max Heap and Min Heap]
    E --> G[Graph: BFS / DFS / Dijkstra]
```

The browser communicates with the Python application through JSON endpoints. The application delegates data operations to a single Eventora engine instance. The engine maintains the active event collection and its supporting indexes. When vote counts change or an event is undone, the relevant indexes are rebuilt so the hash table, Trie, AVL tree, and demand heap remain consistent with the active event list.

## 6. Data Structures Used

| Data Structure | Where it is used | Reason for selection |
|---|---|---|
| Dynamic Array | Main event collection | Efficient append and indexed/list-style iteration |
| Singly Linked List | Recent event views | Demonstrates node-based sequential history |
| Doubly Linked List | Browsing history | Supports traversal in both directions |
| Stack | Undo action history | Last-In, First-Out behavior matches undo |
| Queue | Booking requests | First-In, First-Out booking processing |
| Circular Queue | Pending booking references | Fixed-capacity buffer with wrap-around reuse |
| Hash Table | Event ID lookup | Average constant-time lookup with separate chaining |
| Trie | Event title autocomplete | Efficient prefix-based suggestions |
| AVL Tree | Event date index | Maintains sorted order while remaining height-balanced |
| Max Heap | Event demand ranking | Highest vote count is available at the root |
| Min Heap | Dijkstra priority queue | Extracts the smallest tentative path cost |
| Graph | Venue network | Models connections and supports traversal/path algorithms |

## 7. Algorithms

### 7.1 Trie Prefix Search
The query is traversed character by character from the root. If a character edge does not exist, no suggestion is possible. Once the prefix node is reached, a depth-first traversal collects complete titles up to the requested result limit.

### 7.2 AVL Insertion
Each insertion follows binary-search-tree ordering. Node heights are updated while recursion returns. The balance factor is calculated as the height of the left subtree minus the height of the right subtree. LL, RR, LR, and RL cases are corrected using rotations.

### 7.3 Heap-Based Demand Ranking
Every event is inserted into a Max Heap using its vote count as priority. The application returns a sorted ranking by repeatedly removing the maximum from a copy of the heap. After a vote change, the index is rebuilt to avoid stale priority entries.

### 7.4 Graph Traversal
BFS uses a queue to explore neighbors level by level. DFS uses a stack to explore a branch before backtracking. Dijkstra uses a custom Min Heap to repeatedly select the currently lowest tentative path cost. Edge weights are non-negative illustrative values.

## 8. Complexity Analysis

Let `n` be the number of events, `h` the AVL tree height, `m` the length of a Trie prefix, and `V` and `E` the number of graph vertices and edges.

| Operation | Time Complexity | Notes |
|---|---|---|
| Dynamic Array append | Amortized O(1) | Python list-backed dynamic array |
| Linked-list append | O(1) | Tail pointer is maintained |
| Stack push/pop | O(1) | List-backed stack |
| Queue enqueue/dequeue | O(1) amortized | Front index and occasional compaction |
| Circular Queue enqueue/dequeue | O(1) | Modulo indexing |
| Hash lookup | Average O(1), worst O(n) | Separate chaining |
| Trie prefix walk | O(m) plus output traversal | Depends on returned suggestions |
| AVL insertion/search | O(log n) | Height remains logarithmic |
| Heap insert/remove | O(log n) | Binary heap |
| Full heap ranking | O(n log n) | Sorting via repeated max removal |
| BFS / DFS | O(V + E) | Adjacency-list representation |
| Dijkstra | O((V + E) log V) | Binary Min Heap and non-negative weights |

## 9. Testing and Validation

The project includes an automated test suite in `tests/test_eventora.py`. The current suite contains 14 passing tests, covering:

- Circular Queue wrap-around and capacity enforcement.
- Queue FIFO behavior.
- Max Heap and Min Heap ordering.
- AVL sorted insertion and height bound.
- Dijkstra shortest-path result.
- Vote update and undo consistency.
- Event creation and synchronized index removal on undo.
- Booking capacity and FIFO processing.
- Linked-list history recording.
- WSGI health endpoint, validation, home page, static assets, and event/vote/undo API flow.

Run the tests with:

```bash
python -m unittest discover -s tests -v
```

## 10. Limitations

- The prototype stores application state in memory. Data resets when the process restarts or the host restarts the service.
- The booking queue is a demonstration of queue behavior, not a payment, ticket issuance, or real seat-inventory system.
- The graph's edge weights are illustrative units and must not be interpreted as real driving distances or travel-time estimates.
- The project does not include user authentication, organizer accounts, payment processing, email notifications, or a persistent database.
- A free hosting provider may pause inactive services and may have resource limits.

## 11. Future Enhancements

1. Add persistent storage and database-backed event records.
2. Add authentication and separate attendee/organizer roles.
3. Add real venue coordinates and a verified routing service.
4. Add real seat inventory and booking confirmation workflows.
5. Add event moderation and duplicate-request detection.
6. Add analytics for demand by city, category, and date.

## 12. Conclusion

Eventora demonstrates that Data Structures are not only theoretical concepts; they can directly support common application requirements. The project connects each selected structure with a specific feature: lookup, autocomplete, ordered indexing, demand ranking, browsing history, undo, booking order, and graph analysis. The prototype provides a practical foundation for explaining implementation choices, algorithms, and complexity during a project demonstration or viva.
