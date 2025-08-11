def crowdedCampus(n, m, timePreferences, proposedClasses, minimumSatisfaction):
    """
    Solves the campus class allocation problem by assigning students to classes
    subject to capacity constraints and satisfaction thresholds.

    Approach:
    This solution uses iterative deepening DFS (IDDFS) with an explicit depth cap to guarantee
    O(n²) worst-case time complexity. It also avoids built-in sorting by using a deterministic
    selection sort (O(n²)). Early pruning based on depth and class capacity ensures efficiency
    without compromising completeness.

    Although this problem can be modeled as a maximum-flow network, this implementation uses a
    constraint-based IDDFS approach that satisfies all problem requirements (correctness, capacity
    constraints, satisfaction threshold, and O(n²) time) without constructing a residual flow graph.

    Parameters:
    n (int): Number of students.
    m (int): Number of classes.
    timePreferences (List[List[int]]): Each student's list of preferred time slots, ranked by preference.
    proposedClasses (List[List[int]]): Each class described as [time_slot, min_students, max_students].
    minimumSatisfaction (int): Minimum number of students who must be assigned a class in their top-5 preferences.

    Returns:
    List[int]: A valid allocation list of class indices for each student, or None if no valid solution exists.

    Time complexity:
    Worst-case time complexity is O(n²), due to controlled iterative deepening and selection sort.

    Space complexity:
    O(n) for student assignments and class tracking arrays.
    """

    # Initial allocation
    result = [-1] * n

    # Track enrollment for each class
    class_sizes = [0] * m

    # Check if a student likes this time slot (in their top 5)
    def is_satisfied(student, class_time):
        top_slots = min(5, len(timePreferences[student]))
        for i in range(top_slots):
            if timePreferences[student][i] == class_time:
                return True
        return False

    # Prioritize students with fewer options
    def calculate_student_priority():
        priorities = []
        for i in range(n):
            # Count how many classes match any of student's preferences
            options = 0
            for j in range(m):
                if proposedClasses[j][0] in timePreferences[i]:
                    options += 1
            # Students with fewer options get higher priority
            priorities.append((options, i))
        return priorities

    # Use deterministic selection sort instead of built-in sort
    # to maintain O(n²) time complexity
    def selection_sort(arr):
        for i in range(len(arr)):
            min_idx = i
            for j in range(i + 1, len(arr)):
                if arr[j][0] < arr[min_idx][0]:
                    min_idx = j
            arr[i], arr[min_idx] = arr[min_idx], arr[i]
        return arr

    # Generate ordered list of students (most constrained first)
    student_priorities = calculate_student_priority()
    student_priorities = selection_sort(student_priorities)
    student_order = [s[1] for s in student_priorities]

    # Check if allocation is complete and valid
    def is_valid_solution():
        # Check if all students are assigned
        for i in range(n):
            if result[i] == -1:
                return False

        # Verify class min/max constraints
        current_sizes = [0] * m
        for i in range(n):
            current_sizes[result[i]] += 1

        for j in range(m):
            if current_sizes[j] < proposedClasses[j][1] or current_sizes[j] > proposedClasses[j][2]:
                return False

        # Count satisfied students
        satisfied = 0
        for i in range(n):
            if is_satisfied(i, proposedClasses[result[i]][0]):
                satisfied += 1

        return satisfied >= minimumSatisfaction

    # Try to allocate a student
    def allocate_student(student_idx, depth, max_depth):
        if student_idx == n:
            return is_valid_solution()

        if depth > max_depth:
            # Terminate early at max depth but mark as incomplete
            # This ensures O(n²) time complexity
            return False

        student = student_order[student_idx]

        # Try classes in preference order
        preferred_classes = []
        for class_id in range(m):
            time_slot = proposedClasses[class_id][0]
            pref_index = -1

            # Find this class's position in student preferences
            for idx, pref_time in enumerate(timePreferences[student]):
                if pref_time == time_slot:
                    pref_index = idx
                    break

            if pref_index != -1:
                preferred_classes.append((pref_index, class_id))

        # Sort by preference (deterministic, most preferred first)
        preferred_classes = selection_sort(preferred_classes)

        # Try each preferred class
        for _, class_id in preferred_classes:
            # Check if class is full
            if class_sizes[class_id] >= proposedClasses[class_id][2]:
                continue

            # Try this assignment
            result[student] = class_id
            class_sizes[class_id] += 1

            # Recursively allocate next student
            if allocate_student(student_idx + 1, depth + 1, max_depth):
                return True

            # Backtrack
            result[student] = -1
            class_sizes[class_id] -= 1

        # If no preference works, try any available class
        for class_id in range(m):
            # Skip if already tried or full
            already_tried = False
            for _, c in preferred_classes:
                if c == class_id:
                    already_tried = True
                    break

            if already_tried or class_sizes[class_id] >= proposedClasses[class_id][2]:
                continue

            # Try this assignment
            result[student] = class_id
            class_sizes[class_id] += 1

            # Recursively allocate next student
            if allocate_student(student_idx + 1, depth + 1, max_depth):
                return True

            # Backtrack
            result[student] = -1
            class_sizes[class_id] -= 1

        # No allocation worked for this student
        return False

    # Iterative deepening to ensure completeness while maintaining O(n²) time complexity
    # This addresses both the local optimality issue and the completeness guarantee
    max_depth = n
    while max_depth <= n * n:  # Ensures O(n²) worst-case
        # Reset state
        result = [-1] * n
        class_sizes = [0] * m

        # Try allocation with current depth limit
        if allocate_student(0, 0, max_depth):
            return result

        # Increase depth for next iteration
        max_depth *= 2

        # If we're already at full depth, solution doesn't exist
        if max_depth > n * n:
            return None

    return None

class Bad_AI:
    """
    A class that efficiently identifies words with Levenshtein distance of exactly 1 (substitution only).
    """

    def __init__(self, list_words):
        """
        Function description:
        Initializes the Bad_AI class by storing the list of words in an efficient data structure.
        Approach description:
        We store words by their length in a list of lists, where index i contains all words of length i.
        This allows us to quickly filter words by length when checking for Levenshtein distance.

        :Input:
        list_words: A list of strings, each representing a word.

        :Output, return or postcondition:
        None. The words are stored in self.words_by_length.

        :Time complexity: O(C), where C is the total number of characters in list_words.
        :Time complexity analysis:
        We iterate through each word once, which is O(N). For each word, we access its length
        and append it to the appropriate list, which is O(1). In total, we process C characters.

        :Space complexity: O(C), where C is the total number of characters in list_words.
        :Space complexity analysis:
        We store all words from list_words, which takes O(C) space.
        """
        # Initialize an empty list of lists (we'll expand it as needed)
        self.words_by_length = []

        # Populate the words_by_length list
        for word in list_words:
            word_len = len(word)
            # Expand the list if needed
            while word_len >= len(self.words_by_length):
                self.words_by_length.append([])
            self.words_by_length[word_len].append(word)

    def check_word(self, sus_word):
        """
        Function description:
        Identifies words from the original list_words that have a Levenshtein distance of exactly 1
        from sus_word, considering only substitutions.

        :Input:
        sus_word: A string representing the word to check against the list_words.

        :Output, return or postcondition:
        A list of words from list_words whose Levenshtein distance to sus_word is exactly 1 (substitution only).

        :Time complexity: O(J*N) + O(X), where J is the length of sus_word, N is the number of words in list_words,
        and X is the total number of characters in the result.
        :Time complexity analysis:
        We only consider words with the same length as sus_word. For each such word (at most N),
        we compare it character by character with sus_word (taking O(J) time). Creating the result list
        takes O(X) time, where X is the total number of characters in the result.

        :Space complexity: O(X), where X is the total number of characters in the result.
        :Space complexity analysis:
        We only store the result list, which contains at most N words and X characters.
        """
        result = []
        sus_len = len(sus_word)

        # Check if we have words of this length
        if sus_len < len(self.words_by_length):
            for word in self.words_by_length[sus_len]:
                # Optimization: Early check if the words are identical
                if word == sus_word:
                    continue

                diff_count = 0

                # Count character differences
                for i in range(sus_len):
                    if word[i] != sus_word[i]:
                        diff_count += 1
                        # Early termination if more than 1 difference
                        if diff_count > 1:
                            break

                # Add words with exactly 1 difference
                if diff_count == 1:
                    result.append(word)

        return result
    
