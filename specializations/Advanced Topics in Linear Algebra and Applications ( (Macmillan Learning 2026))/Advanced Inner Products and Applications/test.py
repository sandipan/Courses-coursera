def orthonormal_basis(S):
	S = gram_schmidt(S)
	for i in range(len(S)):
		S[i] = S[i] / S[i].norm()
	return S

def QR(A):
	Q = orthonormal_basis([A.col(i) for i in range(A.cols)])
	Q = sp.Matrix.hstack(*Q)
	R = Q.T*A
	return Q, R


def inner_prod(p, q):
	return p.subs(x,0)*q.subs(x,0) + 2*p.subs(x,1)*q.subs(x,1) + 2*p.subs(x,2)*q.subs(x,2) + p.subs(x,3)*q.subs(x,3)

import sympy as sp

x, a = sp.symbols('x a')
p, q = 1 + x, 1- x + a* x**2
#print(sp.solve(inner_prod(p,q), a))

A, B = sp.Matrix([[1,-3],[1,1]]), sp.Matrix([[1,1],[-3,5]])
#print(A.T@B)
#print((A.T@B).trace())
e = []
for v,r in (A.T@B).eigenvals().items():
	e += [v]*r
#print(sum(e))

def weighted_inner_prod(u, v, w):
	return sum(w[i]*u[i]*v[i] for i in range(len(u)))

u, v, w = sp.Matrix([-5,2]), sp.Matrix([-3,3]), sp.Matrix([2,3])
#print(weighted_inner_prod(u, v, w))

# proj_g(f): <g, f> / <g, g> 
#print(sp.integrate(x*sp.sin(x), (x, 0, 2*sp.pi)) / sp.integrate(sp.sin(x)*sp.sin(x), (x, 0, 2*sp.pi)))

def inner_prod(p, q):
	return p.subs(x,0)*q.subs(x,0) + 2*p.subs(x,1)*q.subs(x,1) + p.subs(x,2)*q.subs(x,2)

p, q = x + 2, 3*x - 1
#print(inner_prod(p,q))

def inner_prod_f(p, q):
	return sp.integrate(p*q, (x, -1, 1)) 

def proj_val_f(p, q):
	return inner_prod_f(q, p) / inner_prod_f(q, q)

def proj_f(p, q):
	return proj_val_f(p, q)*q

def proj_space_f(p, S):
	coord = {}
	f = 0
	for q in S:
		coord[str(q)] = proj_val_f(p, q)
		f += coord[str(q)]*q
	return coord, f

x = sp.symbols('x')
S_legendra = [1, x, 1/2*(3*x**2-1), 1/2*(5*x**3-3*x)] # P3 basis
p = 10*x**3+3*x**2-11*x+2
#print(proj_space_f(p, S_legendra))

def inner_prod_f(f, g):
	return 1/sp.pi*sp.integrate(f*g, (x, -sp.pi, sp.pi))

x = sp.symbols('x')
n = 5
S_fourier = [1]
for k in range(1,n+1):
	S_fourier += [sp.cos(k*x), sp.sin(k*x)] # Fourier basis
p = x
#print(proj_space_f(p, S_fourier))


x = sp.symbols('x')
n = 5

def inner_prod_f(f, g, n):
    points = [-sp.pi + 2*sp.pi*k/n for k in range(n)]
    return sp.simplify(
        sp.Rational(2, n) *
        sum(
            (f*g).subs(x, pt)
            for pt in points
        )
    )

# Projection coefficient of p onto q
def proj_val_f(p, q, n):
    return sp.simplify(
        inner_prod_f(p, q, n) / inner_prod_f(q, q, n)
    )

def proj_f(p, q, n):
    return proj_val_f(p, q, n)*q

def proj_space_f(p, S, n):
    coord = {}
    f = sp.Integer(0)

    for q in S:
        coeff = proj_val_f(p, q, n)
        coord[str(q)] = coeff
        f += coeff*q

    return coord, sp.simplify(f)

# Construct a real DFT basis
def fourier_basis(n):
    S = [sp.Integer(1)]
    for k in range(1, (n-1)//2 + 1):
        S += [sp.cos(k*x), sp.sin(k*x)]
    if n % 2 == 0:
        S.append(sp.cos(n*x/2))
    return S

S_fourier = fourier_basis(n)
p = x
coord, projection = proj_space_f(p, S_fourier, n)

#print("Basis:", S_fourier)
#print("Coefficients:", coord)
#print("Projection:", projection)



import sympy as sp

x = sp.symbols('x')
n = 4

# Sample points and function values
points = [-sp.pi/2, 0, sp.pi/2, sp.pi]
p_values = [-1, 0, 1, 2]

# Discrete inner product
def inner_prod_f(f, g, n):
    return sp.simplify(sp.Rational(2, n) * sum((f*g).subs(x, pt) for pt in points))

# Projection coefficient of p onto q
def proj_val_f(p, q, n, p_values):
    numerator = sp.Rational(2, n) * sum(
        p_values[j] * q.subs(x, points[j])
        for j in range(n)
    )
    return sp.simplify(numerator / inner_prod_f(q, q, n))

def proj_f(p, q, n, p_values):
    return proj_val_f(p, q, n, p_values)*q

# Construct real Fourier basis
def fourier_basis(n):
    S = [sp.Integer(1)]
    for k in range(1, (n-1)//2 + 1):
        S += [sp.cos(k*x), sp.sin(k*x)]
    if n % 2 == 0:
        S.append(sp.cos(n*x/2))
    return S

# Fourier projection
def proj_space_f(p, S, n, p_values):
    coord = {}
    f = sp.Integer(0)
    for q in S:
        coeff = proj_val_f(p, q, n, p_values)
        coord[str(q)] = coeff
        f += coeff*q
    return coord, sp.simplify(f)

# First-order Fourier approximation
S_fourier = fourier_basis(n)
S_first = S_fourier[:3]

coord, g1 = proj_space_f(p_values, S_first, n, p_values)

#print("Fourier basis:", S_first)
#print("Coefficients:", coord)
#print("First-order approximation:", g1)

# Verify inner products
#for q in S_first:
#    print(f"<{q}, {q}> =", inner_prod_f(q, q, n))



def inner_prod_f(f, g):
	return 1/sp.pi*sp.integrate(f*g, (x, -sp.pi, sp.pi))

def normalize_basis_f(B):
	for i in range(len(B)):
		v = B[i]
		B[i] = v / sp.sqrt(inner_prod_f(v, v))
	return B

B = [1, sp.cos(x), sp.sin(x)]
#print([inner_prod_f(v, v) for v in B])
B = normalize_basis_f(B)
#print(B)
#print(proj_space_f(sp.sin(x/2)*sp.sin(x/2), B))
#print(proj_space_f(x**2, B))

def inner_prod(u, v):
	return sum(u[i]*v[i]*w[i] for i in range(u.shape[0]))

def proj_val(u, v): # proj of u on v
	return inner_prod(v, u) / inner_prod(v, v)

def proj(u, v): # proj of u on v: proj_v(u)
	#print(u, v, proj_val(u, v))
	return proj_val(u, v)*v

def proj_space(u, S):
	p = sp.zeros(u.shape[0],1)
	for v in S:
		p = p + proj(u, v)
	return p

w = [2,3,1]
u = sp.Matrix([3,25,33])
S = [sp.Matrix([4,5,1]), sp.Matrix([-3,2,-6])]
#print(proj_space(u, S))

def gram_schmidt(S):
	oS = [S[0]]
	for w in S[1:]:
		u = w 
		for v in oS:
			u = u - proj(w, v)
		oS.append(u)
	return oS

S = [sp.Matrix([1,1,1]), sp.Matrix([1,1,0]), sp.Matrix([1,0,0])]
#S = gram_schmidt(S)
#print(S)

def inner_prod_f(f, g):
	return sp.integrate(f*g, (x, -1, 1))

def proj_val_f(p, q):
	return inner_prod_f(q, p) / inner_prod_f(q, q)

def proj_f(p, q):
	return proj_val_f(p, q)*q

def gram_schmidt_f(S):
	oS = [S[0]]
	for w in S[1:]:
		u = w 
		for v in oS:
			u = u - proj_f(u, v)
		oS.append(u)
	return oS

S = [1, x, x**2, x**3]
S = gram_schmidt_f(S)
#print(S)
S = normalize_basis_f(S)
#print(S)

#print(proj_space_f(sp.sin(x)+sp.cos(x), S)[1].evalf())

def inner_prod(p, q):
	return 2*p.subs(x,-1)*q.subs(x,-1) + 3*p.subs(x,0)*q.subs(x,0) + 2*p.subs(x,1)*q.subs(x,1)

p, q, r = 2 + a*x, 2 - x, 4 - a*x**2
#print(inner_prod(p, q), sp.solve(inner_prod(p, q), a))
#print(inner_prod(q, r), sp.solve(inner_prod(q, r), a))
#print(inner_prod(r, p), sp.solve(inner_prod(r, p), a))


def inner_prod(A, B):
	return (A.T@B).trace()

a = sp.symbols('a')
A, B, C = sp.Matrix([[1,a],[2,1]]), sp.Matrix([[a,2],[1,2]]), sp.Matrix([[3*a,-2],[-a,a]])

#print(inner_prod(A,B))
#print(inner_prod(B,C))
#print(inner_prod(C,A))
#print(sp.solve(inner_prod(A,B), a))
#print(sp.solve(inner_prod(B,C), a))
#print(sp.solve(inner_prod(C,A), a))


def inner_prod_f(f, g):
	return 1/sp.pi*sp.integrate(f*g, (x, -sp.pi, sp.pi))

S = [1, sp.cos(x), sp.sin(x)]
S= normalize_basis_f(S)
#print(S)
#print(proj_space_f(sp.sin(x)**3, S)[1])

def inner_prod(u, v):
	return sum(u[i]*v[i]*w[i] for i in range(u.shape[0]))

def proj_space(u, S):
	p = sp.zeros(u.shape[0],1)
	w = []
	for v in S:
		pv = proj_val(u,v)
		p = p + pv*v
		w.append(pv)
	print(w)
	return p

def linreg_proj(data):
	A = data[:,:-1]
	y = data[:,-1]
	A = [sp.ones(y.shape[0],1), A[:,0]]
	#print(A, y)
	return proj_space(y, A)

def linreg_normal(data):
	A = data[:,:-1]
	y = data[:,-1]
	A1 = A.col_insert(0,sp.ones(y.shape[0],1))
	w = (A1.T@A1).LUsolve(A1.T@y)
	print(w)
	return A1@w

#data = sp.Matrix([[-6,2.9],[-3,1.5],[-2,2],[2,2.7],[3,3.3],[6,1.1]])
#w = [1 for _ in range(data.shape[0])]
#print(linreg_proj(data))
#print(linreg_normal(data))
#w = [1,5,5,5,5,1] # weighted

#data = sp.Matrix([[-2,2],[-1,-1],[0,0],[1,1],[2,-2]])
#w = [1,3,3,3,1] # weighted
#data = sp.Matrix([[-4,0],[-1,2],[0,3],[1,4],[4,6]])
#w = [1,4,4,4,1] # weighted
#t = sp.symbols('t')
#data = sp.Matrix([[-1,0],[0,1],[1,0]])
#w = [1,t,1] # weighted
#print(linreg_proj(data))

x1, x2 = sp.symbols('x1, x2')

def Q(x, A):
	return (x.T@A@x).expand()[0]

x = sp.Matrix([x1, x2])
A = sp.Matrix([[3,1],[1,-2]])
#print(Q(x, A))

def solve_A(lhs, rhs):
	# Term-by-term coefficient comparison
	# Convert to polynomials
	P_lhs = sp.Poly(lhs, x1, x2, x3)
	P_rhs = sp.Poly(rhs, x1, x2, x3)

	# Collect all monomials
	monomials = set(P_lhs.monoms()) | set(P_rhs.monoms())

	# Generate coefficient equations
	eqs = [
	    sp.Eq(P_lhs.coeff_monomial(m),
	          P_rhs.coeff_monomial(m))
	    for m in monomials
	]
	sol = sp.solve(eqs, (a, b, c, d, e, f))
	#print(sol)
	# Set free variables to zero
	#free_vars = set((a, b, c, d, e, f)) - set(sol.keys())
	# Set free variables to zero
	#zero_subs = {v: 0 for v in free_vars}

	# Substitute into all solution expressions
	#sol = {v: expr.subs(zero_subs) for v, expr in sol.items()}

	# Include the free variables themselves
	#sol.update(zero_subs)
	return sp.Matrix([[sol[a],sol[b],sol[c]],[sol[b],sol[d],sol[e]],[sol[c],sol[e],sol[f]]])
	#return sp.Matrix([[sol[a],sol[b],sol[c]],[sol[d],sol[e],sol[f]],[sol[i],sol[j],sol[k]]])

def find_A(q, A):
	lhs, rhs = Q(x, A), q
	#print(lhs)
	#print(rhs)
	return solve_A(lhs, rhs)

# a b c
# b d e
# c e f
x1, x2, x3 = sp.symbols('x1 x2 x3')
a,b,c,d,e,f = sp.symbols('a b c d e f')
x = sp.Matrix([x1, x2, x3])
A = sp.Matrix([[a,b,c],[b,d,e],[c,e,f]])
A = find_A(3*x1**2 - 7*x3**2 - 4*x1*x2	+ 10*x2*x3, A)
#print(A)
x0 = sp.Matrix([1,3,-2])
#print(x0.T@A@x0)

def optimize_quadratic_unitnorm(A):
	eigenpairs = A.eigenvects()
	#print(eigenpairs)
	min_pair = min(eigenpairs, key=lambda p: p[0]) #sp.N(sp.re(p[0]),8).evalf(chop=True))
	max_pair = max(eigenpairs, key=lambda p: p[0]) #sp.N(sp.re(p[0]),8).evalf(chop=True))
	return {'min': (min_pair[0], min_pair[2]), 'max': (max_pair[0], max_pair[2])}
	#return {'min': (sp.N(sp.re(min_pair[0]),8).evalf(), min_pair[2]), 'max': (sp.N(sp.re(max_pair[0]),8).evalf(), max_pair[2])}

def constrained_optimum(f, g, variables):

    lam = sp.symbols('lam', real=True)
    L = f - lam*g
    eqs = [
        sp.diff(L, v)
        for v in (*variables, lam)
    ]
    solutions = sp.solve(eqs, (*variables, lam), dict=True)
    # Hessian of the Lagrangian w.r.t. variables
    H = sp.hessian(L, variables)

    for sol in solutions:
        point = tuple(sol[v] for v in variables)
        # Evaluate objective
        value = f.subs(sol)
        # Evaluate constraint Hessian
        H0 = H.subs(sol)
        # Tangent space: grad(g)^T d = 0
        grad_g = sp.Matrix([sp.diff(g, v) for v in variables])
        grad_at_point = grad_g.subs(sol)
        # For this particular problem, classify using
        # eigenvalues of the restricted Hessian.
        # The unit sphere has a 2D tangent space.
        if point[0] != 0:
            tangent = sp.Matrix([[0, 0], [1, 0], [0, 1]])
        elif point[1] != 0:
            tangent = sp.Matrix([[1, 0], [0, 0], [0, 1]])
        else:
            tangent = sp.Matrix([[1, 0], [0, 1], [0, 0]])
        H_restricted = tangent.T * H0 * tangent
        eigs = list(H_restricted.eigenvals().keys())

        if all(e.is_positive for e in eigs):
            kind = "Local minimum"
        elif all(e.is_negative for e in eigs):
            kind = "Local maximum"
        else:
            kind = "Saddle point"
            continue
        print(f"Point: {point}")
        print(f"Function value: {value}")
        print(f"Classification: {kind}")
        print("-" * 40)

x1, x2, x3 = sp.symbols('x1 x2 x3', real=True)
x = sp.Matrix([x1, x2, x3])
a,b,c,d,e,f = sp.symbols('a b c d e f')
A = sp.Matrix([[a,b,c],[b,d,e],[c,e,f]])
#A = find_A(4*x1**2 - 3*x2**2 + 7*x3**2, A)
#ff = x2**2 + 2*x1*x2 + 4*x1*x3 + 2*x2*x3
#ff = 5*x1**2 + 8*x2**2 + 4*x1*x2
#ff = 50*x1**2 + 20*x2**2 + 40*x1*x2
ff = x2**2 + 2*x1*x2 + 4*x1*x3 + 2*x2*x3
A = find_A(ff, A)
#print(A)
res = optimize_quadratic_unitnorm(A)
g = x.dot(x) - 1
e, v = res['min'][0], sp.Matrix(res['min'][1])
v = v / v.norm()
#print(v.T@A@v, e, v)
e, v = res['max'][0], sp.Matrix(res['max'][1])
v = v / v.norm()
#print(v.T@A@v, e, v)
#print(sp.N(sp.re(v.T@A@v),8).evalf(chop=True), e)
#constrained_optimum(ff, g, (x1, x2, x3))

#x1, x2, x3 = sp.symbols('x1 x2 x3', real=True)
#x = sp.Matrix([x1, x2, x3])
#f = 4*x1**2 - 3*x2**2 + 7*x3**2
#g = x.dot(x) - 1

#constrained_optimum(f, g, (x1, x2, x3))
	
#x1, x2, x3 = sp.symbols('x1 x2 x3')
#x = sp.Matrix([x1, x2, x3])
#f = 4*x1**2 - 3*x2**2 + 7*x3**2
#g = x.dot(x) - 1
#constrained_optimum(f, g, (x1, x2, x3))


def is_PD(A):
	eigenvalues = A.eigenvals()
	eigenvalues = [sp.N(sp.re(e), 10).evalf(chop=True) for e in list(eigenvalues.keys())]
	print(eigenvalues)
	return 'PD' if all([e > 0 for e in eigenvalues]) and all(A[:i, :i].det() > 0 for i in range(1, A.rows + 1)) else 'ND' if all([e < 0 for e in eigenvalues]) else 'ID'


x1, x2, x3 = sp.symbols('x1 x2 x3')
a,b,c,d,e,f = sp.symbols('a b c d e f')
x = sp.Matrix([x1, x2, x3])
A = sp.Matrix([[a,b,c],[b,d,e],[c,e,f]])
A = find_A(x2**2 + 2*x1*x2 + 4*x1*x3 + 2*x2*x3, A)
#print(A)
#print(is_PD(A))
#A = sp.Matrix([[6,12],[12,-1]])
#A = sp.Matrix([[-5,2,1],[2,-5,-1],[1,-1,-8]])
#A = sp.Matrix([[13,-4,2],[-4,13,-2],[2,-2,10]])
#A = sp.Matrix([[6,7],[7,6]])
#A = sp.Matrix([[2,4,2],[4,7,-1],[2,-1,2]])
#A = sp.Matrix([[5,4,1],[4,7,3],[1,3,2]])
#print(is_PD(A), A.is_positive_definite, A.is_negative_definite)




def Diagonalize(A):

	# Step 1: Characteristic polynomial
	lam = sp.symbols('lam')
	char_poly = A.charpoly(lam).as_expr()

	# Step 2: Eigenvalues and algebraic multiplicities
	eigenvalues = A.eigenvals()

	# Step 3: Eigenvectors and eigenspaces
	eigenvectors = A.eigenvects()
	#eigenvectors = [v[-1][0].normalized() for v in eigenvectors]
	#print(eigenvectors)

	# Step 4: Check diagonalizability
	is_diagonalizable = A.is_diagonalizable()

	#print("Characteristic polynomial:", char_poly)
	#print("Eigenvalues:", eigenvalues)
	#print("Eigenvectors:", eigenvectors)
	#print("Diagonalizable:", is_diagonalizable)
	P, D = None, None

	# Step 5: Diagonalization
	if is_diagonalizable:
	    P, D = A.diagonalize()
	    for i in range(P.shape[1]):
	    	P[:,i] = P[:,i].normalized()
	    #print("P =")
	    #sp.pprint(P)
	    #print("D =")
	    #sp.pprint(D)
	    # Step 6: Verification
	    #print("Verification:", P.inv() * A * P == D)

	return P, D

#A = sp.Matrix([[5,2],[2,8]])
A = sp.Matrix([[3,5],[5,3]])
x = sp.Matrix([x1, x2])
#print(Q(x,A))
P, D = Diagonalize(A)
#print(P, D)
y1, y2 = sp.symbols('y1 y2')
y = sp.Matrix([y1, y2])
#print(Q(y,D))
y = P.T@x
#print(Q(y,D))

def solve_A(lhs, rhs): # A symmetric
	# Term-by-term coefficient comparison
	# Convert to polynomials
	P_lhs = sp.Poly(lhs, x1, x2)
	P_rhs = sp.Poly(rhs, x1, x2)

	# Collect all monomials
	monomials = set(P_lhs.monoms()) | set(P_rhs.monoms())

	# Generate coefficient equations
	eqs = [
	    sp.Eq(P_lhs.coeff_monomial(m),
	          P_rhs.coeff_monomial(m))
	    for m in monomials
	]
	sol = sp.solve(eqs, (a, b, c))
	#print(sol)
	# Set free variables to zero
	free_vars = set((a, b, c)) - set(sol.keys())
	# Set free variables to zero
	zero_subs = {v: 0 for v in free_vars}

	# Substitute into all solution expressions
	sol = {v: expr.subs(zero_subs) for v, expr in sol.items()}

	# Include the free variables themselves
	sol.update(zero_subs)

	return sp.Matrix([[sol[a],sol[b]],[sol[b],sol[c]]])

def find_A(q, A):
	lhs, rhs = Q(x, A), q
	#print(lhs)
	#print(rhs)
	return solve_A(lhs, rhs)

x1, x2 = sp.symbols('x1 x2')
a,b,c = sp.symbols('a b c')
x = sp.Matrix([x1, x2])
A = sp.Matrix([[a,b],[b,c]]) # A symmetric
A = find_A(4*x1**2-x2**2+12*x1*x2, A)
#print(A)
#print(Q(x,A))
P, D = Diagonalize(A)
#print(P, D)
y1, y2 = sp.symbols('y1 y2')
y = sp.Matrix([y1, y2])
#print(Q(y,D))
y = P.T@x
#print(Q(y,D))

def cholesky_from_LU(A):
	L, U, _ = A.LUdecomposition()
	D = sp.diag(*U.diagonal())
	#print(D)
	return L*D.applyfunc(lambda x: x**(1/2)).applyfunc(sp.Integer)

A = sp.Matrix([[4,8,-8],[8,25,11],[-8,11,98]])
L, U, _ = A.LUdecomposition()
#print(L, U)
L, D = A.LDLdecomposition()
#print(L, D)
L = cholesky_from_LU(A)
#print(L)
L = A.cholesky()
#print(L)

def inner_prod_complex_f(f, g):
	return sp.integrate(f*sp.conjugate(g), (x, 0, 1))

def proj_val_f(p, q):
	return inner_prod_complex_f(p, q) / inner_prod_complex_f(q, q)

def proj_f(p, q):
	return proj_val_f(p, q)*q

def gram_schmidt_f(S):
	oS = [S[0]]
	for w in S[1:]:
		u = w 
		for v in oS:
			u = u - proj_f(u, v)
		oS.append(u.expand())
	return oS

x = sp.symbols('x', real=True)
f = x + 1*sp.I
g = 1 - 3*x*sp.I
#print(inner_prod_complex_f(f, g))

def inner_prod_complex_f(f, g):
	return (1/sp.pi)*sp.integrate(f*sp.conjugate(g), (x, -sp.pi, sp.pi))

#print(proj_f(sp.cos(2*x)+sp.I*sp.sin(2*x),sp.cos(x)+sp.I*sp.sin(x)))  # unformalized DFT basis vectors

S = [f, g]
S = gram_schmidt_f(S)
#print(S)
#S = normalize_basis_f(S)
#print(S)

def matrix_inner_product(A, B):
	return sum(A[i,j]*sp.conjugate(B[i,j]) for i in range(2) for j in range(2))

C = sp.Matrix([[3-4*sp.I, 1+3*sp.I], [-sp.I, -2+3*sp.I]])
#print(sp.sqrt(sp.expand_complex(matrix_inner_product(C, C)))) # norm
A = sp.Matrix([[-2+sp.I, -2+6*sp.I], [4, 8+6*sp.I]])
B = sp.Matrix([[8-2*sp.I, 6+5*sp.I], [6+3*sp.I, 8+4*sp.I]])
#print(sp.expand_complex(matrix_inner_product(A, B))) 

def inner_prod_complex(u, v):
	return sp.expand_complex(sum(u[i]*sp.conjugate(v[i]) for i in range(len(u))))

def proj_val(u, v): # proj of u on v
	return inner_prod_complex(u, v) / inner_prod_complex(v, v)

def proj(u, v): # proj of u on v: proj_v(u)
	#print(u, v, proj_val(u, v))
	return proj_val(u, v)*v

def proj_space(u, S):
	p = sp.zeros(u.shape[0],1)
	for v in S:
		p = p + proj(u, v)
	return sp.expand_complex(p)

def gram_schmidt(S):
	oS = [S[0]]
	for w in S[1:]:
		u = w 
		for v in oS:
			u = u - proj(u, v)
		oS.append(u.expand())
	return oS

u, S = sp.Matrix([2+sp.I, 3+sp.I, 1-sp.I]), [sp.Matrix([2*sp.I*(-sp.I),2*sp.I*(1+2*sp.I), 2*sp.I*1]), sp.Matrix([sp.I*(2*sp.I),sp.I*1,sp.I*(1+sp.I)])]
S_orth = gram_schmidt(S)
#print(proj_space(u, S_orth))
#print(inner_prod_complex(u, S[0]))
#print(inner_prod_complex(u, S[1]))
#print(proj_space(sp.Matrix([2+sp.I,3+sp.I,1-sp.I]), [sp.Matrix([sp.I,0,1-sp.I]), sp.Matrix([4+sp.I,6+2*sp.I,1-sp.I])]))
#print(sp.expand_complex(sp.I*sp.Matrix([2-3*sp.I,3+sp.I])-(1+sp.I)*sp.Matrix([1-sp.I,6*sp.I])))

def is_unitary(A):
	A_star = A.H
	return  (A_star * A).applyfunc(sp.simplify) == sp.eye(A.rows)

A = sp.Matrix([
    [1 + 2*sp.I, 3 - sp.I],
    [2*sp.I,     4 + sp.I]
])
A_star = A.H
#print(A_star)
#print(is_unitary(A))

A = sp.Matrix([
    [1 / sp.sqrt(2), -(1+sp.I)/2],
    [1 / sp.sqrt(2),  (1+sp.I)/2]
])

#print(is_unitary(A))

A = sp.Matrix([
    [5, -2*sp.I],
    [2*sp.I, 2]
])

#print(A.eigenvals())

def check_diagonlize(A):
	P, D = A.diagonalize()
	for i in range(P.shape[1]):
		P[:,i] = P[:,i] / P[:,i].norm()
	print(P)
	print(D)
	print((P@D@P.H).applyfunc(sp.simplify))

def is_normal(A):
	AH = A.H
	return (A*AH).applyfunc(sp.simplify) == (AH*A).applyfunc(sp.simplify)

A = sp.Matrix([
    [sp.I, -sp.I],
    [sp.I, sp.I]
])
#print(is_normal(A))
#check_diagonlize(A)

A = sp.Matrix([
    [1+sp.I, -sp.I],
    [sp.I, 1+sp.I]
])

A = sp.Matrix([
    [sp.I, 0, 0],
    [0, 4+sp.I, -1+4*sp.I],
    [0, 1-4*sp.I, 4+sp.I]
])

print(is_normal(A))
check_diagonlize(A)

#print(Q(x,A).subs(x1,2).subs(x2,1), Q(y,D).subs(x1,2).subs(x2,1))


#A = sp.Matrix([[2, 0],[0, 3]])
#for lam in A.eigenvals():
    #M = A - lam * sp.eye(A.rows)
    #eigenvectors = M.nullspace()
    #normalized = [v.normalized() for v in eigenvectors]
    #print(f"Eigenvalue: {lam}")
    #print("Normalized eigenvectors:")
    #for v in normalized:
    #   sp.pprint(v)
