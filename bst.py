# A class to represent a single node in a Binary Search Tree (BST)
class Node:
    """
    Node class for the Binary Search Tree.
    Each node holds a key value and pointers to left and right children.
    """
    def __init__(self, key):
        self.key = key  # The value stored in the node
        self.left = None  # Pointer to the left child node
        self.right = None # Pointer to the right child node

class BinarySearchTree:
    """
    Binary Search Tree class that encapsulates all the core operations.
    """
    def __init__(self):
        self.root = None # The root of the BST, initially None

    # --- Insertion Operation ---
    def insert(self, key):
        """Public method to insert a new key into the BST."""
        if self.root is None:
            self.root = Node(key)
        else:
            self._insert_recursive(self.root, key)

    def _insert_recursive(self, current_node, key):
        """Private recursive helper method for insertion."""
        if key < current_node.key:
            # Go to the left subtree
            if current_node.left is None:
                current_node.left = Node(key)
            else:
                self._insert_recursive(current_node.left, key)
        elif key > current_node.key:
            # Go to the right subtree
            if current_node.right is None:
                current_node.right = Node(key)
            else:
                self._insert_recursive(current_node.right, key)
        # If key is equal to current_node.key, we do nothing (no duplicates).

    # --- Search Operation ---
    def search(self, key):
        """Public method to search for a key in the BST."""
        return self._search_recursive(self.root, key)

    def _search_recursive(self, current_node, key):
        """Private recursive helper method for searching."""
        # Base cases: root is null or key is present at root
        if current_node is None or current_node.key == key:
            return current_node

        # Key is greater than root's key, so search in right subtree
        if key > current_node.key:
            return self._search_recursive(current_node.right, key)

        # Key is smaller than root's key, so search in left subtree
        return self._search_recursive(current_node.left, key)

    # --- Deletion Operation ---
    def delete(self, key):
        """Public method to delete a key from the BST."""
        self.root = self._delete_recursive(self.root, key)

    def _delete_recursive(self, current_node, key):
        """Private recursive helper method for deletion."""
        # Base case: if the tree is empty
        if current_node is None:
            return current_node

        # Recur down the tree
        if key < current_node.key:
            current_node.left = self._delete_recursive(current_node.left, key)
        elif key > current_node.key:
            current_node.right = self._delete_recursive(current_node.right, key)
        else:
            # Node with only one child or no child
            if current_node.left is None:
                return current_node.right
            elif current_node.right is None:
                return current_node.left

            # Node with two children: Get the inorder successor (smallest in the right subtree)
            temp = self._find_min_value_node(current_node.right)
            
            # Copy the inorder successor's content to this node
            current_node.key = temp.key

            # Delete the inorder successor
            current_node.right = self._delete_recursive(current_node.right, temp.key)
            
        return current_node

    def _find_min_value_node(self, node):
        """Helper to find the node with the minimum key value in a subtree."""
        current = node
        # Loop down to find the leftmost leaf
        while current.left is not None:
            current = current.left
        return current

    # --- Traversal Operations ---
    def inorder_traversal(self):
        """Performs in-order traversal (Left, Root, Right)."""
        result = []
        self._inorder_recursive(self.root, result)
        return result

    def _inorder_recursive(self, current_node, result):
        if current_node:
            self._inorder_recursive(current_node.left, result)
            result.append(current_node.key)
            self._inorder_recursive(current_node.right, result)

    def preorder_traversal(self):
        """Performs pre-order traversal (Root, Left, Right)."""
        result = []
        self._preorder_recursive(self.root, result)
        return result

    def _preorder_recursive(self, current_node, result):
        if current_node:
            result.append(current_node.key)
            self._preorder_recursive(current_node.left, result)
            self._preorder_recursive(current_node.right, result)

    def postorder_traversal(self):
        """Performs post-order traversal (Left, Right, Root)."""
        result = []
        self._postorder_recursive(self.root, result)
        return result

    def _postorder_recursive(self, current_node, result):
        if current_node:
            self._postorder_recursive(current_node.left, result)
            self._postorder_recursive(current_node.right, result)
            result.append(current_node.key)


# --- Example Usage ---
if __name__ == "__main__":
    bst = BinarySearchTree()

    # Insert elements
    nodes_to_insert = [50, 30, 20, 40, 70, 60, 80]
    for node_key in nodes_to_insert:
        bst.insert(node_key)
    
    print("BST created with nodes:", nodes_to_insert)

    # In-order traversal (should print sorted keys)
    print("\nIn-order traversal:", bst.inorder_traversal())

    # Pre-order traversal
    print("Pre-order traversal:", bst.preorder_traversal())

    # Post-order traversal
    print("Post-order traversal:", bst.postorder_traversal())

    # Search for a node
    key_to_search = 40
    if bst.search(key_to_search):
        print(f"\nNode with key {key_to_search} found in the tree.")
    else:
        print(f"\nNode with key {key_to_search} not found.")

    key_to_search = 90
    if bst.search(key_to_search):
        print(f"Node with key {key_to_search} found in the tree.")
    else:
        print(f"Node with key {key_to_search} not found.")
        
    # Delete a leaf node (20)
    print("\nDeleting node 20 (a leaf node)...")
    bst.delete(20)
    print("In-order traversal after deleting 20:", bst.inorder_traversal())
    
    # Delete a node with one child (70)
    print("\nDeleting node 70 (node with one child)...")
    bst.delete(70)
    print("In-order traversal after deleting 70:", bst.inorder_traversal())
    
    # Delete a node with two children (50 - the root)
    print("\nDeleting node 50 (the root node)...")
    bst.delete(50)
    print("In-order traversal after deleting 50:", bst.inorder_traversal())
    print("New root should be 60 (the in-order successor of 50).")
