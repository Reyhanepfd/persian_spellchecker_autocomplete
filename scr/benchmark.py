
import sys

from src.trie import Trie
from src.radix_tree import RadixTree
from src.corpus import load_corpus


def estimate_memory(root):
    """
    Estimate memory usage of a tree recursively.
    Includes nodes, dictionaries, edge labels and frequencies.
    """

    visited = set()

    def calculate(node):

        if id(node) in visited:
            return 0

        visited.add(id(node))

        total = sys.getsizeof(node)
        total += sys.getsizeof(node.children)
        total += sys.getsizeof(node.frequency)

        for edge, child in node.children.items():

            total += sys.getsizeof(edge)
            total += calculate(child)

        return total

    return calculate(root)


def main():

    trie = Trie()
    radix = RadixTree()

    file_path = "data/words.txt"

    load_corpus(file_path, trie)
    load_corpus(file_path, radix)

    trie_memory = estimate_memory(trie.root)
    radix_memory = estimate_memory(radix.root)

    print("\nTREE MEMORY COMPARISON")
    print("-" * 45)

    print(f"Trie words: {len(trie)}")
    print(f"Radix words: {len(radix)}")

    print(f"Trie nodes: {trie.count_nodes()}")
    print(f"Radix nodes: {radix.count_nodes()}")

    print(f"Trie memory: {trie_memory:,} bytes")
    print(f"Radix memory: {radix_memory:,} bytes")

    if trie_memory > 0:

        reduction = (
            (trie_memory - radix_memory)
            / trie_memory
        ) * 100

        print(
            f"Estimated memory change: {reduction:.2f}%"
        )


if __name__ == "__main__":
    main()
