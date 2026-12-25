# Twelve-smell baseline (Fowler, *Refactoring*, ch. 3)

Documented repo standards override this baseline. Smells are judgment calls, not violations. The remedies below are options, not automatic fixes.

- **Mysterious Name:** a function, variable, or type whose name hides what it does or holds -> rename it; if no honest name comes, the design is murky.
- **Duplicated Code:** the same logic shape appears in more than one hunk or file in the change -> extract the shared shape and call it from both.
- **Feature Envy:** a method reaches into another object's data more than its own -> move the method onto the data it envies.
- **Data Clumps:** the same fields or params keep travelling together -> bundle them into one type.
- **Primitive Obsession:** a primitive or string stands in for a domain concept -> give the concept its own small type.
- **Repeated Switches:** the same `switch`/`if`-cascade on the same type recurs across the change -> replace with polymorphism or one shared map.
- **Shotgun Surgery:** one logical change forces scattered edits across many files -> gather what changes together into one module.
- **Divergent Change:** one file or module changes for several unrelated reasons -> split so each module changes for one reason.
- **Speculative Generality:** abstraction, parameters, or hooks added for needs the spec does not have -> delete and inline until a real need appears.
- **Message Chains:** long `a.b().c().d()` walks the caller should not depend on -> hide the walk behind one method on the first object.
- **Middle Man:** a class or function that mostly delegates onward -> cut it and call the real target directly.
- **Refused Bequest:** a subclass or implementer ignores or overrides most of what it inherits -> drop inheritance and use composition.
