"""
Well when I looked at the event scheduler problem, I saw it basically came down to handling overlapping intervals.For the first part, 
just checking if I can attend all events, the idea was pretty straightforward. If the events are just given in a random order, it's a mess to track. 
So my first thought was simply to sort them based on their start times. Once they are sorted in a timeline, I just need to iterate through them and compare
adjacent events. If a current event starts before the previous one ends, then there's a clash.But the second part, finding the minimum rooms required,
was a bit trickier.I knew I had to sort the events by start time again.
But keeping track of which rooms are free and which are occupied was the main challenge. 

My initial idea was to keep a list of end times for the rooms in use. But then for every new event, 
I'd have to scan that whole list to find a room that frees up early enough, which would push the time complexity to $O(n^2)$.
So I realized I only ever really care about the room that gets freed up the earliest. If the earliest available room isn't ready for my current event,
none of the other rooms will be either. This made me realize a Min-Heap was the perfect fit because it gives me the minimum element in $O(1)$ time.

Working:

can_attend_all():

First, we sort the events by their start time. Then I just run a loop starting from the second event. I check if the current_start time is strictly less than the previous_end time. 
If it is, they overlap, so I return False. If the loop finishes without finding any overlaps, I just return True.

min_rooms_required():

Just like before, we sort the events by start time. I use a list called free_rooms but I treat it as a min-heap using Python's heapq module. 
This heap specifically stores the end times of the events currently occupying a room.

For each event, I check the top of the heap (free_rooms[0]). 
If the earliest finishing room gets free before or exactly when my current event starts, it means I can reuse that room! So I pop that old end time from the heap.
Whether I reused a room or had to get a new one, I push the current event's end time into the heap to block it off. 
By the end of the loop, the size of the heap tells me exactly how many simultaneous rooms were running at peak capacity.

"""

from typing import List, Tuple
import heapq

class EventScheduler:
    """Utilities for checking overlaps and room usage for events."""


    def can_attend_all(self, events: List[Tuple[int, int]]) -> bool:
        """Return True if no events overlap, False otherwise."""
        if not events:
            return True   
        events.sort(key=lambda x: x[0])

        for i in range(1, len(events)):
            previous_end = events[i-1][1]
            current_start = events[i][0]
            if current_start < previous_end:
                return False
                
        return True

    def min_rooms_required(self, events: List[Tuple[int, int]]) -> int:
        """Return the minimum number of rooms needed for all events."""
        if not events:
            return 0
        events.sort(key=lambda x: x[0])

        free_rooms = []
        
        for event in events:
            start_time, end_time = event

            if free_rooms and free_rooms[0] <= start_time:
                heapq.heappop(free_rooms)

            heapq.heappush(free_rooms, end_time)

        return len(free_rooms)

""" My Thought Process: Room Requirement Calculation

When trying to figure out the minimum number of rooms required, I realized that just sorting the events by start time wasn't enough. I needed a way to keep track of when occupied rooms would become available again. 

The Algorithmic Logic:

1.  Chronological Sorting: First, I sort the events by their start time ($O(N \log N)$). This is crucial because we have to process the timeline exactly as it happens in the real world.
2.  The Min-Heap Strategy: Instead of constantly checking every single occupied room to see if it's free, I used a Min-Heap (via Python's heapq). I use this heap to store the end times of the events currently happening. Because it's a min-heap, the room that finishes the *earliest* will automatically always be at the top (free_rooms[0]).
3.  Checking for Reusability: As I iterate through my sorted events, I grab the start_time of the current event and look at the top of the heap. If the earliest finishing room is done before or at the exact same time my current event starts (free_rooms[0] <= start_time), I get to reuse that room! I pop that old end time out of the heap.
4.  Allocating the Room: Whether I just emptied out an old room to reuse it, or I had to open up a brand new room, I push the current event's end_time into the heap. 
5.  The Final Count: The absolute genius of using the heap this way is that the size of the heap naturally expands to represent the maximum number of overlapping events. Once the loop finishes, the length of the heap len(free_rooms) is exactly the minimum number of rooms needed.


Time & Space Complexity:

For both functions, the time complexity is O(N \log N) because sorting the events right at the start is the biggest bottleneck. 
The space complexity is O(N) for the heap, which happens if every single event overlaps and we have to open N different rooms.

Future Proofing: Assigning Specific Rooms
If I had to actually assign names like "Room A" or "Room B" to the events, one heap wouldn't be enough. I’d use two heaps:

An available_rooms min-heap just storing the IDs of empty rooms.

An active_rooms min-heap storing tuples of (end_time, room_id).
When a new event starts, I'd pop any finished rooms from active_rooms and push their IDs back into available_rooms, 
then just grab the top free ID for the current event.

"""

