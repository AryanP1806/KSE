# A simple class for a tree node.
class Node:
    """A node in the binary search tree."""
    def __init__(self, key):
        self.key = key   # The value of the node
        self.left = None # The left child node
        self.right = None# The right child node

# The class for the whole tree.
class BinarySearchTree:
    """A simple Binary Search Tree."""
    def __init__(self):
        # The tree starts empty. The root is the top-most node.
        self.root = None

    # --- Add a new value to the tree ---
    def insert(self, key):
        """Adds a new node with the given key to the tree."""
        new_node = Node(key)

        # If the tree is empty, the new node becomes the root.
        if self.root is None:
            self.root = new_node
            return

        # Start from the root to find the right spot for the new node.
        current_node = self.root
        while True:
            if key < current_node.key:
                # Go left
                if current_node.left is None:
                    # If there's no left child, put the new node here.
                    current_node.left = new_node
                    return
                # Otherwise, keep going left.
                current_node = current_node.left
            elif key > current_node.key:
                # Go right
                if current_node.right is None:
                    # If there's no right child, put the new node here.
                    current_node.right = new_node
                    return
                # Otherwise, keep going right.
                current_node = current_node.right
            else:
                # If the key is already in the tree, we don't add it again.
                return

    # --- Find a value in the tree ---
    def search(self, key):
        """Looks for a key in the tree. Returns the node if found, otherwise None."""
        current_node = self.root
        # Keep searching as long as we haven't fallen off the tree.
        while current_node is not None:
            if key == current_node.key:
                # We found it!
                return current_node
            elif key < current_node.key:
                # The key we are looking for is smaller, so we go left.
                current_node = current_node.left
            else:
                # The key we are looking for is larger, so we go right.
                current_node = current_node.right
        # If the loop finishes, the key was not found.
        return None

    # --- Remove a value from the tree ---
    def delete(self, key):
        """Removes a node with the given key from the tree."""
        self.root = self._delete_recursive(self.root, key)

    def _delete_recursive(self, current_node, key):
        """A helper function to find and delete the node."""
        # If the tree is empty or the node is not found.
        if current_node is None:
            return current_node

        # Find the node to delete by going left or right.
        if key < current_node.key:
            current_node.left = self._delete_recursive(current_node.left, key)
        elif key > current_node.key:
            current_node.right = self._delete_recursive(current_node.right, key)
        else:
            # We found the node to delete. Now we handle the 3 cases.
            
            # Case 1: The node has one child or no children.
            if current_node.left is None:
                return current_node.right # Replace the node with its right child (or None).
            elif current_node.right is None:
                return current_node.left # Replace the node with its left child.

            # Case 2: The node has two children.
            # We need to find the smallest node in the right part of the tree.
            temp = self._find_smallest_node(current_node.right)
            
            # Copy the value of that smallest node here.
            current_node.key = temp.key

            # Now, delete that smallest node that we just copied.
            current_node.right = self._delete_recursive(current_node.right, temp.key)
            
        return current_node

    def _find_smallest_node(self, node):
        """Finds the node with the smallest key in a given subtree."""
        # The smallest value is always the one furthest to the left.
        while node.left is not None:
            node = node.left
        return node

    # --- Different ways to print the tree values ---
    def inorder_traversal(self):
        """Prints tree values in order (Left, Root, Right)."""
        result = []
        self._inorder_recursive(self.root, result)
        return result

    def _inorder_recursive(self, node, result):
        if node:
            self._inorder_recursive(node.left, result)
            result.append(node.key)
            self._inorder_recursive(node.right, result)

    def preorder_traversal(self):
        """Prints tree values in pre-order (Root, Left, Right)."""
        result = []
        self._preorder_recursive(self.root, result)
        return result

    def _preorder_recursive(self, node, result):
        if node:
            result.append(node.key)
            self._preorder_recursive(node.left, result)
            self._preorder_recursive(node.right, result)

    def postorder_traversal(self):
        """Prints tree values in post-order (Left, Right, Root)."""
        result = []
        self._postorder_recursive(self.root, result)
        return result

    def _postorder_recursive(self, node, result):
        if node:
            self._postorder_recursive(node.left, result)
            self._postorder_recursive(node.right, result)
            result.append(node.key)


# --- How to use the code ---
if __name__ == "__main__":
    bst = BinarySearchTree()

    # Add some numbers to the tree.
    print("Adding numbers: 50, 30, 20, 40, 70, 60, 80")
    bst.insert(50)
    bst.insert(30)
    bst.insert(20)
    bst.insert(40)
    bst.insert(70)
    bst.insert(60)
    bst.insert(80)
    
    # Print the tree in sorted order.
    # This should print: [20, 30, 40, 50, 60, 70, 80]
    print("\nIn-order (sorted):", bst.inorder_traversal())

    # Look for a number.
    print("\nIs 40 in the tree?")
    if bst.search(40):
        print("Yes, 40 is in the tree.")
    else:
        print("No, 40 is not in the tree.")

    print("\nIs 90 in the tree?")
    if bst.search(90):
        print("Yes, 90 is in the tree.")
    else:
        print("No, 90 is not in the tree.")
        
    # Delete a number.
    print("\nDelete 20...")
    bst.delete(20)
    print("In-order after deleting 20:", bst.inorder_traversal())
    
    print("\nDelete 70...")
    bst.delete(70)
    print("In-order after deleting 70:", bst.inorder_traversal())
    
    # Delete the root
    print("\nDelete 50 (the root)...")
    bst.delete(50)
    print("In-order after deleting 50:", bst.inorder_traversal())
    print("The new root should be 60.")

