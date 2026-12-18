import sympy as sp

A = sp.Matrix([[1,2,-2],[4,1,2],[-3,1,1],[-3,1,1]])
AT=A.T
#print(AT*A)
#print(A*AT)

A = sp.Matrix([[5,2,1],[-2,0,5],[5,-2,1]])
AT=A.T
#print(AT*A)
#print(A*AT)
#print(A.det())

a = sp.symbols('a')
u, v, w = sp.Matrix([2,a,1]), sp.Matrix([-1,0,2]), sp.Matrix([4,1,0])
#print(sp.solve(u.dot(v),a))
#print(sp.solve(u.dot(w),a))

u, v, w = sp.Matrix([3,-1,5]), sp.Matrix([-4,3,3]), sp.Matrix([a,-29,5])
#print(sp.solve(u.dot(w),a))
#print(sp.solve(v.dot(w),a))

u, v = sp.Matrix([1,-1,a]), sp.Matrix([2,a,3])
#print(u.dot(v))
#print(sp.solve(u.dot(v), a))

def proj_val(u, v):
	return ((v.dot(u)) / (v.norm())**2)

def proj(u, v):
	return proj_val(u, v)*v

def proj_space(u, S):
	p = sp.zeros(u.shape[0],1)
	for v in S:
		p = p + proj(u, v)
	return p

def gram_schmidt(S):
	oS = [S[0]]
	for w in S[1:]:
		u = w 
		for v in oS:
			u = u - proj(w, v)
		oS.append(u)
	return oS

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


#print(proj(sp.Matrix([7,14,4]),sp.Matrix([-2,5,1])))
#print(proj_space(sp.Matrix([18,-20,10]),[sp.Matrix([4,-1,-5]),sp.Matrix([3,2,2])]))
#print(gram_schmidt([sp.Matrix([1,0,1,1]), sp.Matrix([0,2,0,3]),sp.Matrix([-3,-1,1,5])]))

#S = orthonormal_basis([sp.Matrix([1,2,-2]), sp.Matrix([1,0,-4]),sp.Matrix([5,2,0])])
##print(S)
#u = sp.Matrix([1,1,-1])
#for v in S:
#	print(proj_val(u, v), v)

#A = sp.Matrix([[1,0,-3],[0,2,-1],[1,0,1],[1,3,5]])
#Q, R = QR(A)
#print(Q)
#print(R)

#P = sp.Matrix([[2/3,1/3,-2/3],[1/3,2/3,2/3],[2/3,-2/3,1/3]])
#print(P.T@P)
#print(P@P.T)

import numpy as np

def numerical_rank(svals, epsilon):
	n = len(svals)
	ind = np.array(svals) < svals[0]*epsilon*n
	return (np.where(ind == True))[0][0]

#print(numerical_rank([3,1,1e-8,1e-19], 1e-10))
#print(numerical_rank([8,5,1,1e-10,1e-12], 1e-11))
#print(numerical_rank([20,10,1e-6,1e-8], 1e-9))

#A, y = sp.Matrix([[1,4],[-3,3],[5,1]]), sp.Matrix([-16,28,6])
#yhat = proj_space(y, [A.col(i) for i in range(A.cols)]) # closest points to col(A) is proj_col(A) y
#print(yhat)
#w = A.LUsolve(yhat) # OLS
#print(w)

A, y = sp.Matrix([[1,1],[1,2],[1,4]]), sp.Matrix([2,4,10])
#print((A.T*A).LUsolve(A.T*y))

A, y = sp.Matrix([[1,1,1],[1,2,1],[1,0,1],[1,1,2]]), sp.Matrix([1,2,1,0])
#print((A.T*A).LUsolve(A.T*y))

def get_coord_vec(v, B):
	return B.LUsolve(v)

v = sp.Matrix([1,-6,2])
H = sp.Matrix([[1,2,-4],[0,1,1],[1,-1,0]]).T
#print(get_coord_vec(v, H))

def flatten(M):
	return sp.Matrix(list(M)).T

v = flatten(sp.Matrix([[3,2],[5,7]])).T
G = sp.Matrix([flatten(sp.Matrix([[1,0],[0,0]])),flatten(sp.Matrix([[0,1],[0,0]])),flatten(sp.Matrix([[0,0],[1,0]])),flatten(sp.Matrix([[0,0],[0,1]]))]).T
#print(v)
#print(G)
#print(get_coord_vec(v, G))

a,b,c = sp.symbols('a b c')

def T(a, b, c):
	return [2*a+c-3*b, c+4*b+3*a]

def get_T_matrix():
	#return sp.Matrix([T(1,0,0), T(0,1,0), T(0,0,1)]).T 
	return sp.Matrix([[2,1],[5,3]]).T.inv()*sp.Matrix([T(1,0,-2), T(0,2,-1), T(1,4,-1)]).T #

#A = get_T_matrix()
#print(A)
#p = sp.Matrix([[1,0,-2],[0,2,-1],[1,4,-1]]).T.inv()*sp.Matrix([2,-4,1])
#print(p)
#print(A*p)

#print(sp.Matrix([[-1,2],[-1,1]]).T.inv()*sp.Matrix([[5,2],[3,1]]).T)

a, b, c, d = sp.symbols('a b c d')
	
def get_similarity_transform(A, B):
	S = sp.Matrix([[a,b],[c,d]])
	P, Q = flatten(S*A), flatten(B*S)
	#print(P)
	#print(Q)
	R = list(P - Q)
	print(R)
	return sp.linsolve(R, (a,b,c,d))

#A, B = sp.Matrix([[-2,-9],[2,7]]), sp.Matrix([[3,-1],[-2,2]])
#print(get_similarity_transform(A, B))

import numpy as np
A, B = np.array([[1,2],[3,4]]), np.array([[4,3],[2,1]])
#print(np.linalg.eig(A))
#print(np.linalg.eig(B))

A, B = sp.Matrix([[1,2],[3,4]]), sp.Matrix([[4,3],[2,1]])
S = get_similarity_transform(A, B)
#print(S)
S = S.subs(a,1).subs(b,1).subs(c,1).subs(d,1)
#print(S, A.det(), B.det())
S = sp.Matrix(list(S)).reshape(2,2)
#print(S)
#print(S.inv()*B*S)

A, B = np.array([[2,1],[1,2]]), np.array([[2,-1],[1,1]])
#print(np.linalg.eig(A))
#print(np.linalg.eig(B))

#A, B = sp.Matrix([[1,-1],[1,2]]), sp.Matrix([[3,3],[-1,0]])
A, B = sp.Matrix([[1,2,0],[0,1,2],[0,0,1]]), sp.Matrix([[1,4,0],[0,1,4],[0,0,1]])
print(A.eigenvals())
print(B.eigenvals())