# Eventora — Community-Powered Event Discovery (Data Structures Edition)

Eventora is a student-built event discovery prototype. People explore local experiences, vote for events they want, request new events, and join a booking queue. The application is intentionally designed to demonstrate **manually implemented Data Structures and algorithms** in a working web application.

## Highlights
- Premium responsive interface for desktop and mobile browsers.
- Discover events and search by title, city, or category.
- Trie-powered title autocomplete.
- Community voting and Max Heap demand ranking and a custom Min Heap for Dijkstra priority processing (rebuilt after updates to prevent stale priorities).
- Event creation with validation and Stack-based undo for the most recent vote or event creation.
- FIFO booking Queue integrated with a fixed-capacity Circular Queue (five pending places).
- Hash Table with separate chaining for event ID lookup.
- AVL Tree date index with in-order traversal and balancing rotations.
- Graph algorithms: BFS, DFS, and Dijkstra shortest path.
- Singly and Doubly Linked Lists for recent views and browsing history.
- Live structure dashboard and algorithm explorer.

## Technology
- Python 3.10+
- Python WSGI web server (standard library)
- HTML, CSS and vanilla JavaScript
- No database is used. Application data is held in memory for this academic prototype.

## Run locally
1. Install Python 3.10 or newer. No third-party package is needed for local execution.
2. Extract this project folder.
3. Open a terminal in the extracted `Eventora_DS_Final` directory.
4. Install dependencies:
   ```bash
   python -m pip install -r requirements.txt
   ```
5. Start the app:
   ```bash
   python app.py
   ```
6. Open `http://localhost:8000` in Chrome.

Keep the terminal open while using the app. The server listens on `0.0.0.0` to allow LAN access when firewall/network settings permit. For deployment, use the included `Procfile` with a Python host that supports WSGI/Gunicorn.

## Free deployment outline (Render or similar)
1. Create a GitHub repository and upload all project files.
2. Create a new **Web Service** from that repository.
3. Build command: `pip install -r requirements.txt`
4. Start command: `gunicorn app:app`
5. Deploy and share the generated public HTTPS URL.

The free hosting provider's availability, sleep policy and limits may change. This demo uses in-memory data, so records and votes reset when the server restarts or redeploys. It is not a production ticketing platform.

## Data Structures and complexity
Let `n` be the number of events, `h` the AVL height, `m` the length of a Trie query, and `V`, `E` the graph vertices and edges.

| Structure / algorithm | Application role | Typical complexity |
|---|---|---|
| Dynamic Array | Stores event records | Append amortized O(1), scan O(n) |
| Singly Linked List | Recent viewed events | Append O(1), traversal O(n) |
| Doubly Linked List | View history | Append O(1), reverse traversal O(n) |
| Stack | Undo last vote/event creation | Push/pop O(1) |
| Queue | FIFO booking processing | Enqueue/dequeue O(1) |
| Circular Queue | Fixed pending-booking capacity | Enqueue/dequeue O(1) |
| Hash Table (separate chaining) | Find event by ID | Average O(1), worst O(n) |
| Trie | Event-title prefix suggestions | O(m + output traversal) |
| AVL Tree | Ordered event-date index | Insert/search O(log n); traversal O(n) |
| Max Heap | Sort demand by vote count | Insert O(log n), remove max O(log n), full ranking O(n log n) |
| Min Heap | Dijkstra priority queue | Insert/remove min O(log V) |
| Graph BFS / DFS | Traverse venue network | O(V + E) |
| Dijkstra | Lowest-cost path with non-negative weights | O((V + E) log V) with binary heap |

## Important academic notes
- The graph's edge weights are illustrative costs, not verified road distances or travel ETAs.
- The Circular Queue represents a maximum of five pending booking references in this demo. It is not a real seat inventory or payment system.
- Event records and all structures are in-memory; restarting the app resets changes.
- The Stack supports undo for the latest event creation or vote. Booking processing is a separate FIFO operation.
- The custom Hash Table uses separate chaining; the AVL Tree, Max Heap and Min Heap are implemented in this project's own Python code.

## Suggested demonstration sequence
1. Open Discover and inspect the sample events.
2. Search a partial title to show Trie autocomplete.
3. Vote for an event and show the Max Heap ranking update.
4. Submit a new event and show it in the event list and AVL date index.
5. Undo the new event and demonstrate index synchronization.
6. Book up to five places and demonstrate the Circular Queue capacity; process the next booking to show FIFO behavior.
7. Open DS Lab and run BFS, DFS, and Dijkstra between venues.
8. Explain the complexity table and the in-memory prototype limitation.

## Tests
Run:
```bash
python -m unittest discover -s tests -v
```

## Suggested GitHub commands
```bash
git init
git add .
git commit -m "Build Eventora Data Structures project"
git branch -M main
git remote add origin YOUR_REPOSITORY_URL
git push -u origin main
```
