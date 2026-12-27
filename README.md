# WordChecker — incremental dictionary filtering in C

Given a secret word and a stream of guesses, WordChecker reports the clues for each guess and counts how many dictionary words still fit **all** the clues. New words can enter the dictionary during a round.

The key distinction is between a **legal guess** and a **possible answer**. A word ruled out by the first clue can still be guessed later. [The implementation](progetto.c) keeps one node per word and links it into two data structures to answer these questions separately.

## Run a round

Use GCC or Clang on a POSIX system. The original implementation uses `getchar_unlocked` and assumes signed `char` for EOF and letter counts.

```sh
cc -std=gnu11 -O2 -fsigned-char progetto.c -o wordchecker
./wordchecker < examples/session.in
```

[The example](examples/session.in) sets the secret to `apple` and guesses `alley`, `maple`, then `apple`. The program prints the following lines.

```text
+|/|/
3
ample
angle
apple
/|+++
1
ok
```

The first `a` matches exactly (`+`). The first `l` is misplaced (`|`), consuming the only `l` in the secret. The second `l` therefore gets `/`. Three answers remain. The command `+stampa_filtrate` prints them in ASCII order. Guessing `maple` narrows the list to one.

## How filtering works

- **Dictionary.** An unbalanced binary search tree stores every legal word. A lookup or tree insertion costs **O(kh)** for word length **k** and tree height **h** measured in nodes. Inserting **n** sorted words produces a chain of height **n**.
- **Candidates.** The first valid, incorrect guess scans the tree in reverse order and prepends compatible nodes to a doubly linked list. This costs **O(kn)**. Later guesses filter only the **m** surviving candidates in **O(km)**, in addition to the dictionary lookup. Removing a known node takes constant time.
- **New words.** Each insertion during a round also checks accumulated position and frequency constraints. Inserting a compatible word into the ordered list can require scanning up to **m** candidates.

## Check the implementation

```sh
python3 tests/test_wordchecker.py -v
```

The [tests](tests/test_wordchecker.py) compile a temporary binary and use only the Python 3.8+ standard library. They cover the example, invalid guesses, dictionary updates, round resets and ASCII ordering. A separate scoring function checks all **729** secret–guess pairs of three-letter words over `{a, b, c}`, including the candidate counts and lists after each incorrect guess.

Individual project for Algorithms and Principles of Computer Science, Politecnico di Milano, 2021–22. **Grade 30/30 with honors.** [Original specification in Italian](Assignment%20%28in%20italian%29.pdf)
