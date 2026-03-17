"""
Well when I read the problem statement my initial idea was to use a list but then I thought it would not be suitable for this because the 
key-value pairs need to be accessed and updated in O(1) time. Using a list the time complexity would become O(n).

So next I thought of using a hashmap but that would mean I would need to keep track of the order of all the elements as well, which again leads to a O(n) time complexity for maintaining the order.

So I decided to use a combination of a hashmap and a doubly linked list to achieve O(1) time complexity for both get and put operations.

Working:

It is a simple idea I am using a hashmap for look up achieving O(1) time complexity and a doubly linked list to maintain the order of elements.
The least recently used data will always remain at the end of the list, And the most recently used data at the start of the list.
The head and tail of the dll are initialized with dummy nodes so there will be no future need to check (if head or tail is None) for every update.
Count variable is used to keep track of the number of elements in the cache.

get():

In the get() function we first check if the key is present in the hashmap. If it is, we remove the node from its current position in the 
doubly linked list and add it to the front (most recently used position). ANd then return the value, if the key is not present in the hashmap we simply return -1.

put():
    
In the put() function we first check if the key is present in the hashmap. If it is, we update the value and move the node to the front. If the key is not present, we create a new node and add it to the front.
If the cache is full, we remove the least recently used node from the end of the list. And update the count if it is a new node.

_remove_node():

This is a helper function used to remove a node from the doubly linked list. It is called when a node needs to be removed from its current position.

_add_to_front():

This is also a helper function used immediately after removing a node to add it to the front of the list.

_remove_lru():

This helper function used to remove the least recently used node from the hashmap and the end of the list. And then reduce the count by one.

"""
import threading

class Node:
    def __init__(self, key, value):
        self.key = key
        self.value = value
        self.prev = None
        self.next = None

class LRUCache:
    def __init__(self, capacity: int):
        """Initialize the cache with a fixed capacity."""
        self.capacity = capacity
        self.count = 0
        self.cache = {} 
        self.head = Node(-1, -1)  # Most Recently Used side
        self.tail = Node(-1, -1)  # Least Recently Used side
        self.head.next = self.tail
        self.tail.prev = self.head


    def get(self, key: int) -> int:
        """Return value for key and mark it as recently used, or -1 if missing."""
        if key in self.cache:
            node = self.cache[key]
            self._remove_node(node)
            self._add_to_front(node)
            return node.value
        return -1

    def put(self, key: int, value: int) -> None:
        """Insert or update key with value, evicting LRU when at capacity."""
        if key in self.cache:
            node = self.cache[key]
            node.value = value
            self._remove_node(node)
            self._add_to_front(node)
        else:
            if self.count >= self.capacity:
                self._remove_lru()
            new_node = Node(key,value)
            self.cache[key] = new_node
            self._add_to_front(new_node)
            self.count += 1


    def _remove_node(self, node: Node):
        """Detach a node from the linked list."""
        node.prev.next = node.next
        node.next.prev = node.prev

    def _add_to_front(self, node: Node):
        """Insert a node right after the head (mark as most recently used)."""
        node.next = self.head.next
        self.head.next.prev = node
        self.head.next = node
        node.prev = self.head

    def _remove_lru(self):
        """Remove the least recently used node from the cache and list."""
        lru = self.tail.prev
        self.cache.pop(lru.key)
        self._remove_node(lru)
        self.count-=1

"""
Final Discussion & Analysis

Time & Space Complexity:
Both get() and put() run in O(1) time. That was the whole point of this design! The space complexity is O(K), where K is the capacity limit, 
since we store at most K nodes in the linked list and K keys in the hash map.

Trade-offs: Why a Hash Map + Doubly Linked List?
Why combine them? Simple a hash map gives me instant O(1) lookups, but it has no idea what order things were added in. 
A list is great for order, but searching or shifting items takes O(N) time. By combining them, the hash map stores the exact memory address of the list nodes.
This lets me instantly jump to a node and use the prev and next pointers to rip it out and move it to the front without shifting any other data.

Concurrency: Making the LRU Cache Thread-Safe
If this cache was in a real multi-threaded backend, it would break almost immediately. If two threads call put() at the exact same millisecond, the linked list pointers
would get completely corrupted. To fix this, I would wrap the core logic inside get() and put() with a Mutex Lock (like threading.Lock() in Python). 
That way, only one thread can read or modify the cache at a time.

"""

# implementation of that thread-safe logic


class Node:
    def __init__(self, key, value):
        self.key = key
        self.value = value
        self.prev = None
        self.next = None

class LRUCache:
    """Thread-safe LRU cache with O(1) get and put operations."""
    def __init__(self, capacity: int):
        """Initialize the cache with a fixed capacity."""
        self.capacity = capacity
        self.count = 0
        self.cache = {} 
        self.head = Node(-1, -1)  
        self.tail = Node(-1, -1)  
        self.head.next = self.tail
        self.tail.prev = self.head
        
        # 1. Initialize the Mutex Lock
        self.lock = threading.Lock()

    def get(self, key: int) -> int:
        # 2. Acquire lock before reading/modifying
        with self.lock:
            if key in self.cache:
                node = self.cache[key]
                self._remove_node(node)
                self._add_to_front(node)
                return node.value
            return -1

    def put(self, key: int, value: int) -> None:
        # 3. Acquire lock before reading/modifying
        with self.lock:
            if key in self.cache:
                node = self.cache[key]
                node.value = value
                self._remove_node(node)
                self._add_to_front(node)
            else:
                if self.count >= self.capacity:
                    self._remove_lru()
                new_node = Node(key, value)
                self.cache[key] = new_node
                self._add_to_front(new_node)
                self.count += 1

    def _remove_node(self, node: Node):
        node.prev.next = node.next
        node.next.prev = node.prev

    def _add_to_front(self, node: Node):
        node.next = self.head.next
        self.head.next.prev = node
        self.head.next = node
        node.prev = self.head

    def _remove_lru(self):
        lru = self.tail.prev
        self.cache.pop(lru.key)
        self._remove_node(lru)
        self.count -= 1