# Architecture vocabulary

slickfab talks about the structure of a codebase in a few fixed terms. This file is their one source. Steps that need them carry the block below word for word in their section `Vertrag`; `tests/test_contract_blocks.py` keeps every copy equal to this source. Explanations and examples stay here, so the steps stay short.

The terms follow John Ousterhout's idea of deep modules and the way Matt Pocock prepared it for coding agents. Sources and licence: [docs/research/architektur.md](research/architektur.md).

<!-- vertrag:architektur -->
Terms for the structure of a codebase; a spec uses them with exactly this meaning.

- **Module:** anything with an inside and an outside, from a function to a package. Callers see only its interface.
- **Interface:** what a caller must know: signature, invariants, allowed order of calls, error cases. What is not in it, no caller may rely on.
- **Depth:** much behaviour behind a small interface. A shallow module's interface is nearly as big as its inside.
- **Seam:** a place where behaviour can be swapped without changing the callers.
- **Adapter:** one concrete implementation behind a seam.
- **Leverage:** what callers gain from a module: many callers, each needing to know little.
- **Locality:** a change and the knowledge it needs stay inside one module.

- **Deletion test:** imagine the module gone and its callers doing its work. If the complexity vanishes, it was a pass-through; if it spreads into the callers, the module earns its place.
- **The interface is the test surface.** Tests reach a module through its interface, not around it.
- **One adapter is a hypothetical seam; two make a real one.** Do not build a seam ahead for a single implementation.

In a repo without a module map, all of this is a recommendation, not a requirement.

Answer in the user's language.
<!-- /vertrag:architektur -->

## Explanations

### Module and interface

A module is defined by its boundary, not by its size. A single function can be a module; so can a whole package with dozens of files. What matters is that a caller can use it correctly from the interface alone.

The interface is more than the signature. A function `charge(order)` also promises things a type cannot show: that `order` must already be confirmed (invariant), that `authorize` comes before `charge` (order of calls), and that a declined card raises a specific error instead of returning `None` (error case). If one of these is missing from the written interface, every caller has to read the inside, and the module stops hiding anything.

### Depth, leverage and locality

A deep module does a lot behind a little: a file system call `read(path)` hides caching, permissions, disk layout and retries. A shallow module, such as a class that only forwards every call to another class with the same arguments, adds an interface to learn without hiding anything.

Leverage and locality are the two payoffs of depth. Leverage: many callers use the module, and each needs to know little about it. Locality: when the behaviour changes, the change and the knowledge needed for it stay in one place. For an agent, locality is the main gain: it reads one module instead of five.

### Deletion test

Ask what would happen if the module were deleted and its callers did its job themselves.

- The complexity disappears with it: the module was a pass-through. It cost an interface and gave nothing back. Merge it into its caller or its callee.
- The complexity spreads into several callers, each with its own copy of the same rules: the module earns its place.

The test is useful in a spec before a new module is created (would it pass?) and in a review when a change adds a layer.

### Seams and adapters

A seam is a place where one implementation can be replaced by another without touching the callers, for example the mail sender behind an interface that the tests replace with a fake. An adapter is one implementation behind a seam.

With only one adapter, the seam is a guess about the future. It costs an interface now and may sit in the wrong place when the second implementation arrives. Once a second adapter exists (often the fake in the tests), the seam is real and its place is proven. So: no seam ahead of time for a single implementation; create it when the second one comes.

### The interface is the test surface

Tests call a module the same way its callers do. A test that has to reach past the interface (private functions, internal state, call counters) is a sign of one of two things: the test is cut wrong, or the interface lacks something that callers will need too. This matches the rule in `implement`: tests check behaviour from the outside.

### Module map

A repo can describe its modules in an `ARCHITECTURE.md` (module names, what each owns, how they relate). If it has one, a spec uses its module names. If it has none, the terms above are still useful, but nothing in slickfab treats them as a requirement.
