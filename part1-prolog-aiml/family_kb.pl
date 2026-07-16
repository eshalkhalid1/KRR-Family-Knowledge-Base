% ============================================================
%   FAMILY KNOWLEDGE BASE — Pakistani Family
%   Facts: male, female, parent, dob, married
% ============================================================

% --- FACT TYPE 1: male(Name) ---
male(ali).
male(ahmad).
male(hamza).
male(usman).
male(bilal).
male(tariq).
male(zaid).
male(omar).
male(hassan).
male(ibrahim).

% --- FACT TYPE 2: female(Name) ---
female(ayesha).
female(fatima).
female(zainab).
female(maryam).
female(sana).
female(hira).
female(nadia).
female(rabia).
female(amna).
female(sofia).

% --- FACT TYPE 3: parent(Parent, Child) ---
% Generation 1 -> Generation 2
parent(tariq,   ali).
parent(tariq,   zainab).
parent(rabia,   ali).
parent(rabia,   zainab).
parent(usman,   ahmad).
parent(usman,   hira).
parent(nadia,   ahmad).
parent(nadia,   hira).

% Generation 2 -> Generation 3
parent(ali,     hamza).
parent(ali,     maryam).
parent(ayesha,  hamza).
parent(ayesha,  maryam).
parent(zainab,  omar).
parent(zainab,  amna).
parent(ahmad,   omar).
parent(ahmad,   amna).

% Generation 3 -> Generation 4
parent(hamza,   ibrahim).
parent(sofia,   ibrahim).

% --- FACT TYPE 4: dob(Name, Year) ---
dob(tariq,   1950).
dob(rabia,   1953).
dob(usman,   1948).
dob(nadia,   1951).
dob(ali,     1975).
dob(ayesha,  1977).
dob(zainab,  1978).
dob(ahmad,   1973).
dob(hira,    1976).
dob(hamza,   2000).
dob(sofia,   2002).
dob(maryam,  2003).
dob(omar,    2001).
dob(amna,    2004).
dob(ibrahim, 2025).

% --- FACT TYPE 5: married(Husband, Wife) ---
married(tariq,  rabia).
married(usman,  nadia).
married(ali,    ayesha).
married(ahmad,  zainab).
married(hamza,  sofia).

% ============================================================
%   RULES  (35+)
% ============================================================

% 1. father
father(X, Y) :- male(X), parent(X, Y).

% 2. mother
mother(X, Y) :- female(X), parent(X, Y).

% 3. son
son(X, Y) :- male(X), parent(Y, X).

% 4. daughter
daughter(X, Y) :- female(X), parent(Y, X).

% 5. sibling
sibling(X, Y) :- parent(Z, X), parent(Z, Y), X \= Y.

% 6. brother
brother(X, Y) :- male(X), sibling(X, Y).

% 7. sister
sister(X, Y) :- female(X), sibling(X, Y).

% 8. grandparent
grandparent(X, Y) :- parent(X, Z), parent(Z, Y).

% 9. grandfather
grandfather(X, Y) :- male(X), grandparent(X, Y).

% 10. grandmother
grandmother(X, Y) :- female(X), grandparent(X, Y).

% 11. grandson
grandson(X, Y) :- male(X), grandparent(Y, X).

% 12. granddaughter
granddaughter(X, Y) :- female(X), grandparent(Y, X).

% 13. ancestor base
ancestor(A, B) :- parent(A, B).

% 14. ancestor recursive
ancestor(A, B) :- parent(A, Z), ancestor(Z, B).

% 15. descendant
descendant(A, B) :- ancestor(B, A).

% 16. uncle
uncle(X, Y) :- male(X), sibling(X, Z), parent(Z, Y).

% 17. aunt
aunt(X, Y) :- female(X), sibling(X, Z), parent(Z, Y).

% 18. nephew
nephew(X, Y) :- male(X), sibling(Y, Z), parent(Z, X).

% 19. niece
niece(X, Y) :- female(X), sibling(Y, Z), parent(Z, X).

% 20. cousin
cousin(X, Y) :- parent(A, X), parent(B, Y), sibling(A, B).

% 21. spouse
spouse(X, Y) :- married(X, Y).
spouse(X, Y) :- married(Y, X).

% 22. husband
husband(X, Y) :- male(X), married(X, Y).

% 23. wife
wife(X, Y) :- female(X), married(X, Y).

% 24. father_in_law
father_in_law(X, Y) :- spouse(Y, Z), father(X, Z).

% 25. mother_in_law
mother_in_law(X, Y) :- spouse(Y, Z), mother(X, Z).

% 26. son_in_law
son_in_law(X, Y) :- male(X), spouse(X, Z), parent(Y, Z).

% 27. daughter_in_law
daughter_in_law(X, Y) :- female(X), spouse(X, Z), parent(Y, Z).

% 28. brother_in_law
brother_in_law(X, Y) :- male(X), spouse(Y, Z), sibling(X, Z).
brother_in_law(X, Y) :- male(X), spouse(X, Z), sibling(Z, Y).

% 29. sister_in_law
sister_in_law(X, Y) :- female(X), spouse(Y, Z), sibling(X, Z).
sister_in_law(X, Y) :- female(X), spouse(X, Z), sibling(Z, Y).

% 30. great_grandparent
great_grandparent(X, Y) :- parent(X, Z), grandparent(Z, Y).

% 31. great_grandfather
great_grandfather(X, Y) :- male(X), great_grandparent(X, Y).

% 32. great_grandmother
great_grandmother(X, Y) :- female(X), great_grandparent(X, Y).

% 33. older_than
older_than(X, Y) :- dob(X, YX), dob(Y, YY), YX < YY.

% 34. same_generation
same_generation(X, Y) :- dob(X, YX), dob(Y, YY), YX =:= YY, X \= Y.

% 35. age_difference
age_difference(X, Y, Diff) :- dob(X, YX), dob(Y, YY), Diff is abs(YX - YY).
