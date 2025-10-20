from trie import Trie


class Homework(Trie):
    def check_valid_pattern(self, pattern):
        """Перевіряє валідність вхідного патерна"""
        if not isinstance(pattern, str):
            return False
        return True

    def count_words_with_suffix(self, pattern) -> int:
        """
        Підраховує кількість слів, що закінчуються на вказаний суфікс.
        Використовує ефективний алгоритм з обходом дерева без отримання всіх слів.
        """
        if not self.check_valid_pattern(pattern):
            return 0

        if not pattern:
            return self.size

        count = 0

        def _collect_words_with_suffix(node, current_path):
            nonlocal count

            if node.value is not None:
                word = ''.join(current_path)
                if word.endswith(pattern):
                    count += 1

            for char, child_node in node.children.items():
                current_path.append(char)
                _collect_words_with_suffix(child_node, current_path)
                current_path.pop()

        _collect_words_with_suffix(self.root, [])
        return count

    def has_prefix(self, prefix) -> bool:
        """
        Перевіряє, чи існує хоча б одне слово з заданим префіксом.
        Повертає True, якщо префікс знайдено, False у протилежному випадку.
        """
        if not self.check_valid_pattern(prefix):
            return False

        current = self.root

        for char in prefix:
            if char not in current.children:
                return False
            current = current.children[char]

        return True


if __name__ == "__main__":
    trie = Homework()
    words = ["apple", "application", "banana", "cat"]
    for i, word in enumerate(words):
        trie.put(word, i)

    # Перевірка кількості слів, що закінчуються на заданий суфікс
    assert trie.count_words_with_suffix("e") == 1  # apple
    assert trie.count_words_with_suffix("ion") == 1  # application
    assert trie.count_words_with_suffix("a") == 1  # banana
    assert trie.count_words_with_suffix("at") == 1  # cat

    # Перевірка наявності префікса
    assert trie.has_prefix("app") == True  # apple, application
    assert trie.has_prefix("bat") == False
    assert trie.has_prefix("ban") == True  # banana
    assert trie.has_prefix("ca") == True  # cat
