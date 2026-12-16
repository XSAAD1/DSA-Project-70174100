# Eventora — Community-Powered Event Discovery
### Data Structures & Algorithms Project

Eventora is a web-based event discovery and demand analysis application developed as an academic Data Structures and Algorithms (DSA) project. It allows users to explore events, search for experiences, vote for events they are interested in, request new events, and join booking queues.

The application demonstrates the practical implementation of manually developed data structures and algorithms through an interactive web interface.

## Group Members

| No. | Member Name | SAP ID |
|---|---|---|
| 1 | Muhammad Saad | 70174100 |
| 2 | Eman Munawar | 70180852 |

## Project Information

- **Project Name:** Eventora
- **Course:** Data Structures and Algorithms
- **Project Type:** Web-Based Application
- **Programming Language:** Python
- **Frontend:** HTML, CSS, JavaScript

## Project Links

### 1. Live Application

Explore and interact with the deployed Eventora application.

**Live Website:**  
https://eventora-ds-project.onrender.com

### 2. Demo Video

Watch the complete demonstration of Eventora, including its interface, features, data structures, and algorithms.

**[Watch Eventora – DSA Project Demo](https://github.com/XSAAD1/DSA-Project-70174100/blob/main/Eventora_DSA_Project_Demo.mp4)**

### 3. GitHub Repository

Explore the complete source code, application files, unit tests, and project documentation.

**[View GitHub Repository – DSA-Project-70174100](https://github.com/XSAAD1/DSA-Project-70174100)**

## Key Features

- Responsive and modern interface for desktop and mobile browsers.
- Discover events and search by title, city, or category.
- Trie-powered title autocomplete.
- Community voting and Max Heap-based event demand ranking.
- Custom Min Heap for Dijkstra's priority processing.
- Event creation with validation.
- Stack-based undo for the latest vote or event creation.
- FIFO booking Queue.
- Fixed-capacity Circular Queue with five pending places.
- Hash Table with separate chaining for event ID lookup.
- AVL Tree for event-date indexing and balanced searching.
- Graph algorithms including BFS, DFS, and Dijkstra's shortest path.
- Singly and Doubly Linked Lists for recent views and browsing history.
- Live Data Structures dashboard and algorithm explorer.

## Data Structures and Algorithms Implemented

| Data Structure / Algorithm | Application |
|---|---|
| Dynamic Array | Stores event records |
| Singly Linked List | Recent viewed events |
| Doubly Linked List | Browsing history |
| Stack | Undo functionality |
| Queue | FIFO booking processing |
| Circular Queue | Pending booking capacity |
| Hash Table | Event ID lookup |
| Trie | Search autocomplete |
| AVL Tree | Event-date indexing |
| Max Heap | Event demand ranking |
| Min Heap | Dijkstra priority processing |
| Graph | Venue network representation |
| BFS | Breadth-first graph traversal |
| DFS | Depth-first graph traversal |
| Dijkstra | Shortest-path calculation |

## Time Complexity Analysis

Let:
- `n` = number of events
- `m` = length of a Trie query
- `V` = number of graph vertices
- `E` = number of graph edges

| Structure / Algorithm | Typical Time Complexity |
|---|---|
| Dynamic Array | Append: Amortized O(1), Search: O(n) |
| Singly Linked List | Append: O(1), Traversal: O(n) |
| Doubly Linked List | Append: O(1), Reverse Traversal: O(n) |
| Stack | Push/Pop: O(1) |
| Queue | Enqueue/Dequeue: O(1) |
| Circular Queue | Enqueue/Dequeue: O(1) |
| Hash Table | Average Lookup: O(1), Worst: O(n) |
| Trie | Prefix Search: O(m + output traversal) |
| AVL Tree | Insert/Search: O(log n), Traversal: O(n) |
| Max Heap | Insert/Remove: O(log n), Full Ranking: O(n log n) |
| Min Heap | Insert/Remove: O(log V) |
| BFS / DFS | O(V + E) |
| Dijkstra | O((V + E) log V) with a binary heap |

## Technologies Used

- **Python 3.10+** — Backend application and data structure implementations.
- **HTML5** — Webpage structure.
- **CSS3** — Styling and responsive interface.
- **Vanilla JavaScript** — Frontend interactions.
- **WSGI / Gunicorn** — Web application serving and deployment.

No external database is used. Application data is stored in memory for this academic prototype.

## How to Run Locally

### Requirements

- Python 3.10 or newer.
- A modern web browser such as Google Chrome.

### Installation Steps

1. Clone or download this repository.
2. Extract the project folder if downloaded as a ZIP file.
3. Open a terminal inside the project directory.
4. Install dependencies:

```bash
python -m pip install -r requirements.txt
```

5. Start the application:

```bash
python app.py
```

6. Open the following URL in your browser:

```text
http://localhost:8000
```

Keep the terminal open while using the application.

## Running Tests

Eventora includes unit tests to verify the implementation of its data structures and algorithms.

Run the tests using Python's built-in unittest framework:

```bash
python -m unittest discover -s tests -v
```

This command discovers and executes the test cases inside the `tests` directory and displays their results in the terminal.

## Deployment

Eventora is deployed as a public web application using Render.

Deployment configuration:

- **Hosting Platform:** Render
- **Repository:** GitHub
- **Build Command:** `pip install -r requirements.txt`
- **Start Command:** `gunicorn app:app`

The hosting provider's availability, sleep policy, and usage limits may change.

## Academic Limitations

- This project is an academic prototype, not a production ticketing platform.
- Event records, votes, and data structures are stored in memory.
- Data may reset when the server restarts or the application is redeployed.
- Graph edge weights represent illustrative costs, not verified road distances or travel ETAs.
- The Circular Queue represents a maximum of five pending booking references, not actual seat inventory or payment processing.
- The Stack supports undo for the latest event creation or vote.
- Booking processing is handled separately through FIFO queue operations.

## Suggested Project Demonstration

The following sequence can be used during the project presentation:

1. Open the Discover page and explore sample events.
2. Search using a partial event title to demonstrate Trie autocomplete.
3. Vote for an event and observe the Max Heap demand ranking.
4. Create a new event and observe the event list and AVL Tree date index.
5. Undo the latest event creation.
6. Add bookings and demonstrate the Circular Queue capacity.
7. Process a booking to demonstrate FIFO behavior.
8. Open the DS Lab and demonstrate BFS, DFS, and Dijkstra.
9. Explain the data structures and their time complexities.

## Project Source Code

All source files, application assets, test files, and documentation required for the project are available in this public GitHub repository.

**Developed By:**

- Muhammad Saad — 70174100
- Eman Munawar — 70180852

**University:** University of Lahore  
**Program:** BS Computer Science

---

*Eventora — Bringing Data Structures to Real-World Applications.*
