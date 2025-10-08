class Node:
    def __init__(self, roll, name, empty):
        self.roll = roll
        self.name = name
        self.empty = empty
        self.next = None

    def __repr__(self):
        return f"Node({self.roll}, {self.name}, {self.empty})"

class LinkedList:
    def __init__(self):
        self.head = None
        self.tail = None
        self.length = 0

    def append(self, roll, name, empty):
        new_node = Node(roll, name, empty)
        if self.head is None:
            self.head = new_node
            self.tail = new_node
        else:
            self.tail.next = new_node
            self.tail = new_node
        self.length += 1

    def __repr__(self):
        node = self.head
        nodes = []
        while node is not None:
            nodes.append(f"({node.roll}, {node.name}, {node.empty})")
            node = node.next
        nodes.append("None")
        return " -> ".join(nodes)

    def selection_sort(self, key  = lambda node: node.roll):

        if self.head is None or self.head.next is None:
            return 
        current = self.head

        while current:
            min_node = current
            runner = current.next
            while runner:
                if key(runner) < key(min_node):
                    min_node = runner
                runner = runner.next
            
            if min_node != current:
                temp_roll = current.roll
                temp_name = current.name
                temp_empty = current.empty

                current.roll = min_node.roll
                current.name = min_node.name
                current.empty = min_node.empty

                min_node.roll = temp_roll
                min_node.name = temp_name
                min_node.empty = temp_empty

            current = current.next

ll = LinkedList()

ll.append(1, "Aryan", 3)
ll.append(4, "Deep", 6)
ll.append(7, "Rock", 9)
ll.append(2, "Ocean", 0) 
print("Original Linked List:", ll)

ll.selection_sort()
print("Sorted by roll:", ll)

ll_2 = LinkedList()
ll_2.append(10, "Aryan", 2)
ll_2.append(3, "Rock", 1)
ll_2.append(7, "Roll", 6)
ll_2.append(1, "Rule", 9)

print("\nOriginal Linked List 2:", ll_2)
ll_2.selection_sort(key=lambda node: node.name) # Sorts by name
print("Sorted by name:", ll_2)
