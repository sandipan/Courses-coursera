# **AKS primality test: from fundamentals to the polynomial-time proof**

Our objective is to understand and establish why the AKS algorithm can test whether an integer \\(N\\) is prime in deterministic polynomial time.

We will build the argument in stages:

1. Why Fermat's little theorem is insufficient.
2. The polynomial identity behind AKS.
3. Why we work modulo \\(X^r-1\\).
4. The role of multiplicative order and the choice of \\(r\\).
5. Why testing only a small number of polynomial identities is sufficient.
6. How polynomial arithmetic is implemented efficiently.
7. How all the bounds combine to give the original AKS complexity of approximately \\(\widetilde O((\ln N)^{12})\\).

One important qualification: proving the correctness of AKS and proving its polynomial running time are two different tasks. We need both.

## **1. Fundamentals: Fermat's little theorem**

Recall Fermat's little theorem:

If \\(N\\) is prime and \\(\gcd(a,N)=1\\), then

\\[ a^{N-1}\equiv1\pmod N. \\]

Equivalently, for every integer \\(a\\),

\\[ a^N\equiv a\pmod N. \\]

This suggests a primality test:

- Choose an integer \\(a\\).
- Calculate \\(a^N\bmod N\\).
- Check whether the result equals \\(a\\).

Unfortunately, the converse is not always true.

There are composite numbers that satisfy Fermat-like congruences. For example, Carmichael numbers can pass Fermat tests for every integer coprime to them.

Thus, Fermat's theorem gives a necessary condition for primality, but not a sufficient condition.

AKS addresses this problem using a polynomial identity.

## **2. The key polynomial identity**

Suppose \\(N\\) is prime.

By the binomial theorem,

\\[ (X+a)^N = \sum\_{k=0}^{N} \binom Nk X^k a^{N-k}. \\]

For prime \\(N\\), we have

\\[ N\mid\binom Nk \\]

for every \\(1\leq k\leq N-1\\).

Therefore, modulo \\(N\\), all intermediate terms vanish:

\\[ (X+a)^N \equiv X^N+a^N\pmod N. \\]

Using Fermat's little theorem:

\\[ a^N\equiv a\pmod N. \\]

Consequently,

\\[ \boxed{(X+a)^N\equiv X^N+a\pmod N.} \\]

This is the central algebraic observation behind AKS.

**But why is this useful?**

Because polynomial identities contain much more information than ordinary numerical congruences.

A composite number may satisfy

\\[ a^N\equiv a\pmod N \\]

for several values of \\(a\\), but satisfying a sufficiently rich collection of polynomial congruences is much more restrictive.

## **3. The first obstacle: polynomial expansion is too expensive**

Consider directly calculating

\\[ (X+a)^N. \\]

Its degree is \\(N\\).

If \\(N\\) has \\(L\\) bits, then approximately

\\[ N=2^L. \\]

A polynomial of degree \\(N\\) would therefore require exponentially many coefficients.

We need a way to keep the degree small.

This is where AKS introduces a polynomial modulus.

## **4. The polynomial quotient ring**

Let us define

\\[ R=\mathbb Z_N[X]/(X^r-1). \\]

This notation means that we perform polynomial arithmetic with two restrictions:

\\[ \text{Coefficients are reduced modulo }N \\]

and

\\[ X^r\equiv1. \\]

For example, suppose \\(r=4\\). Then:

\\[ X^5=X\cdot X^4\equiv X \\]

\\[ X^6\equiv X^2,\qquad X^7\equiv X^3. \\]

Thus every polynomial can be represented as

\\[ f(X)=c_0+c_1X+c_2X^2+c_3X^3 \\]

with coefficients between \\(0\\) and \\(N-1\\).

In general, every polynomial has at most \\(r\\) coefficients.

**Why is this important?**

An unrestricted polynomial of degree \\(N\\) may require \\(N+1\\) coefficients. In the quotient ring, we need only \\(r\\) coefficients.

If we can guarantee that

\\[ r=\operatorname{poly}(\log N), \\]

then polynomial representation itself has polynomial size.

### **A small illustration**

Take \\(r=3\\), and consider

\\[ f(X)=2+3X+4X^2+5X^3+6X^4. \\]

Since \\(X^3\equiv1\\),

\\[ X^4\equiv X. \\]

Therefore,

\\[ f(X)\equiv(2+5)+(3+6)X+4X^2. \\]

So:

\\[ \boxed{f(X)\equiv7+9X+4X^2} \\]

and then we reduce the coefficients modulo \\(N\\).

This is how AKS keeps the polynomial degree bounded.

## **5. Why do we need multiplicative order?**

AKS must choose a suitable \\(r\\).

We define the multiplicative order of \\(N\\) modulo \\(r\\) as

\\[ \operatorname{ord}\_r(N) = \min\\{k\geq1:N^k\equiv1\pmod r\\}. \\]

We require:

\\[ \boxed{\operatorname{ord}\_r(N)>4(\log_2 N)^2} \\]

Also, we require

\\[ \gcd(N,r)=1. \\]

Why?

If the multiplicative order is large, the sequence

\\[ N,N^2,N^3,\ldots \\]

produces many distinct residues modulo \\(r\\).

These distinct residues are essential in the correctness proof: they help establish that a composite number cannot pass all the polynomial tests.

### **How large does&#x20;**\\(r\\)**&#x20;need to be?**

The original AKS argument establishes that a suitable \\(r\\) exists satisfying

\\[ \boxed{r\leq 16(\log_2 N)^5} \\]

for sufficiently large \\(N\\).

Here is the intuition behind the existence argument.

Suppose every \\(r\\) up to a certain bound had small multiplicative order.

Then each \\(r\\) would divide one of the numbers

\\[ N^1-1,N^2-1,\ldots,N^{4(\log_2N)^2}-1. \\]

Consequently, the least common multiple of all integers up to that bound would divide a product of these numbers.

But the product has an upper bound approximately

\\[ N^{O((\log N)^3)} = 2^{O((\log N)^4)}. \\]

On the other hand, the least common multiple of the first \\(m\\) positive integers grows exponentially in \\(m\\).

Choosing \\(m\\) proportional to \\((\log N)^5\\) gives a contradiction.

Therefore, some suitable \\(r\\) must exist.

The rigorous version uses the elementary estimate

\\[ \operatorname{lcm}(1,2,\ldots,m)\geq 2^m \\]

for sufficiently large \\(m\\).

The original paper gives the more precise bound above.&#x20;

[image](https://www.google.com/s2/favicons?domain=https://www.ic.unicamp.br\&sz=32)

Instituto de Computação+1



## **6. The AKS algorithm**

We can now describe the algorithm.

Let \\(L=\lceil\log_2N\rceil\\).

1. Check whether \\(N\\) is a perfect power. If it is, return COMPOSITE.
2. Find the smallest suitable \\(r\\) satisfying the multiplicative-order condition.
3. Check whether any \\(a\leq r\\) has a nontrivial common divisor with \\(N\\). If so, return COMPOSITE.
4. If \\(N\leq r\\), return PRIME.
5. For

\\[ a=1,\ldots,\left\lfloor2\sqrt{\varphi(r)}\log_2N\right\rfloor, \\]

check whether

\\[ \boxed{ (X+a)^N\equiv X^N+a \pmod{(X^r-1,N)} } \\]

If any test fails, return COMPOSITE.

6\. Otherwise, return PRIME.

The important point is that both \\(r\\) and the number of values of \\(a\\) are polynomially bounded in \\(L\\).

The correctness proof establishes that a composite number cannot pass all these tests. Its central argument uses two finite groups, their sizes, and a polynomial root-counting argument. We can examine that separately after establishing the runtime.

## **7. How expensive is one polynomial congruence test?**

This is the central computational step.

We need to compute

\\[ (X+a)^N \pmod{(X^r-1,N)}. \\]

We use **binary exponentiation**, just as we do for ordinary modular exponentiation.

Suppose

\\[ N=(b_kb\_{k-1}\cdots b_1b_0)\_2. \\]

Then

\\[ N=\sum\_{i=0}^{k}b_i2^i. \\]

We calculate successive squares:

\\[ P_0=X+a \\]

\\[ P_1=P_0^2 \\]

\\[ P_2=P_1^2=P_0^4 \\]

\\[ P_3=P_2^2=P_0^8 \\]

and so on.

Every multiplication is performed modulo

\\[ (X^r-1,N). \\]

Finally, multiply the powers corresponding to the positions where \\(b_i=1\\).

The number of polynomial multiplications is

\\[ O(\log N)=O(L). \\]

### **Cost of one polynomial multiplication**

Each polynomial has at most \\(r\\) coefficients.

A straightforward multiplication initially requires \\(O(r^2)\\) coefficient multiplications.

However, we can use fast integer arithmetic to obtain a soft-linear bound in the polynomial representation size.

If each coefficient has \\(O(L)\\) bits, the multiplication cost is

\\[ \widetilde O(rL). \\]

The tilde hides logarithmic factors.

Therefore, one modular exponentiation costs

\\[ O(L)\times\widetilde O(rL). \\]

Hence:

\\[ \boxed{\widetilde O(rL^2)} \\]

per polynomial congruence test.

This is the key computational estimate.

## **8. Total number of polynomial tests**

The algorithm tests

\\[ A=\left\lfloor2\sqrt{\varphi(r)}L\right\rfloor \\]

different values of \\(a\\).

Recall Euler's totient bound:

\\[ \varphi(r)\leq r. \\]

Therefore,

\\[ A\leq 2\sqrt r L. \\]

We already established that each test costs

\\[ \widetilde O(rL^2). \\]

Multiplying:

\\[ T\_{\text{tests}} = O(\sqrt r L)\times\widetilde O(rL^2). \\]

Thus,

\\[ \boxed{T\_{\text{tests}}=\widetilde O(r^{3/2}L^3)} \\]

Now substitute the bound

\\[ r=O(L^5). \\]

We obtain

\\[ T\_{\text{tests}} = \widetilde O\left((L^5)^{3/2}L^3\right). \\]

Since

\\[ (L^5)^{3/2}=L^{7.5}, \\]

we get

\\[ \boxed{T\_{\text{tests}}=\widetilde O(L^{10.5})} \\]

This is the refined analysis of the original AKS paper.

## **9. Finding the suitable&#x20;**\\(r\\)

We must also account for the time required to find \\(r\\).

We search successive values of \\(r\\) and test whether

\\[ N^k\not\equiv1\pmod r \\]

for every

\\[ 1\leq k\leq4L^2. \\]

For each candidate \\(r\\), this requires \\(O(L^2)\\) modular multiplications.

Each modular multiplication involves \\(O(L)\\)-bit integers and costs \\(\widetilde O(L)\\).

Therefore, each candidate costs

\\[ \widetilde O(L^3). \\]

Since we need to examine at most \\(O(L^5)\\) candidates:

\\[ T\_{\text{find }r} = \widetilde O(L^5)\times\widetilde O(L^3). \\]

Hence:

\\[ \boxed{T\_{\text{find }r}=\widetilde O(L^8)} \\]

This is smaller than the polynomial testing cost of \\(\widetilde O(L^{10.5})\\).

The remaining operations (GCD, perfect-power testing, etc.) also take polynomial time and do not dominate.

## **10. Put everything together**

We have established:

| Operation                   | Running time                 |
| --------------------------- | ---------------------------- |
| Perfect-power testing       | \\(\widetilde O(L^3)\\)      |
| Finding \\(r\\)             | \\(\widetilde O(L^8)\\)      |
| GCD checks                  | Polynomial in \\(L\\)        |
| Polynomial congruence tests | \\(\widetilde O(L^{10.5})\\) |

Therefore, the overall refined running time is

\\[ \boxed{T(N)=\widetilde O(L^{10.5})} \\]

where

\\[ L=\log_2N. \\]

In particular, this establishes the polynomial upper bound

\\[ \boxed{T(N)=O((\log N)^{12})} \\]

because the suppressed logarithmic factors are absorbed by the extra polynomial power.

## **11. An important historical clarification**

There are several versions of the AKS complexity analysis.

| Analysis                        | Running time                        |
| ------------------------------- | ----------------------------------- |
| Early AKS analysis              | \\(\widetilde O((\log N)^{12})\\)   |
| Refined original paper analysis | \\(\widetilde O((\log N)^{10.5})\\) |
| Improved sieve-based analysis   | \\(\widetilde O((\log N)^{7.5})\\)  |

The published refinement uses stronger number-theoretic results to improve the bound on \\(r\\).&#x20;

[image](https://www.google.com/s2/favicons?domain=https://www.ic.unicamp.br\&sz=32)

Instituto de Computação+1



The original research paper is available here:

[Agrawal, Kayal and Saxena — PRIMES is in P (original research paper)](https://www.ic.unicamp.br/~rdahab/cursos/mo637-mc933/Welcome_files/numTheory/papers/AKS_v3.pdf?utm_source=chatgpt.com#page=2).

## **12. What have we actually proved?**

There are two distinct mathematical claims:

**Claim A: Correctness**

If \\(N\\) is prime, all required polynomial congruences hold.

If \\(N\\) is composite, the combination of:

- perfect-power elimination,
- multiplicative-order selection,
- GCD checks,
- polynomial congruences,

ensures that at least one test detects compositeness.

The difficult part is proving the second direction. The original proof constructs two groups and uses polynomial root counting to show that passing all the tests forces \\(N\\) to be a prime power. The perfect-power check then forces \\(N\\) to be prime.&#x20;

[image](https://www.google.com/s2/favicons?domain=https://www.ic.unicamp.br\&sz=32)

Instituto de Computação+1



**Claim B: Polynomial complexity**

We have shown:

\\[ r=O(L^5), \\]

\\[ \text{number of tests}=O(\sqrt r L), \\]

\\[ \text{cost per test}=\widetilde O(rL^2). \\]

Combining:

\\[ T(N)=\widetilde O(r^{3/2}L^3) =\widetilde O(L^{10.5}). \\]

Thus:

\\[ \boxed{\text{PRIMES}\in P} \\]

Main result

## **13. Suggested next step: understand the correctness proof**

I would strongly recommend studying the correctness proof next, because that is where the real mathematical beauty of AKS lies.

In particular, three ideas deserve careful derivation:

1. **Introspective numbers:** Why do \\(N\\) and a prime divisor \\(p\\) behave identically under the polynomial congruences?
2. **Group construction:** How do we construct two groups whose sizes must be simultaneously large and small if \\(N\\) is composite?
3. **Polynomial root-counting:** Why does a polynomial of degree \\(d\\) having more than \\(d\\) roots force a contradiction?

These three ideas establish why the polynomial tests actually prove primality, rather than merely providing a necessary condition.

One distinction worth retaining: the runtime calculation above is not itself the proof of correctness. Both proofs are necessary to establish a deterministic polynomial-time primality algorithm.


```python

```
