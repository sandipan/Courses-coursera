from numpy import *

def sph_to_cart(epsilon, alpha, r):
  """
  Transform sensor readings to Cartesian coordinates in the sensor
  frame. The values of epsilon and alpha are given in radians, while 
  r is in metres. Epsilon is the elevation angle and alpha is the
  azimuth angle (i.e., in the x,y plane).
  """
  p = zeros(3)  # Position vector 
  
  # Your code here
  p[0] = r*cos(alpha)*cos(epsilon)
  p[1] = r*sin(alpha)*cos(epsilon)
  p[2] = r*sin(epsilon)
  
  return p
  
def estimate_params(P):
  """
  Estimate parameters from sensor readings in the Cartesian frame.
  Each row in the P matrix contains a single 3D point measurement;
  the matrix P has size n x 3 (for n points). The format is:
  
  P = [[x1, y1, z1],
       [x2, x2, z2], ...]
       
  where all coordinate values are in metres. Three parameters are
  required to fit the plane, a, b, and c, according to the equation
  
  z = a + bx + cy
  
  The function should return the parameters as a NumPy array of size
  three, in the order [a, b, c].
  """
  param_est = zeros(3)
  
  # Your code here
  A, b = hstack((ones((len(P),1)), P[:,:-1])), P[:,-1]
  print(A.shape, b.shape)
  param_est = linalg.inv(A.T@A)@(A.T@b)
  param_est = param_est.ravel()
  return param_est
  
#print(sph_to_cart(pi/36, pi/18, 4))
#print(estimate_params(array([[0,0,1.05],[1,0,2.95],[0,1,4.05],[1,1,5.95]])))

import sympy as sp

xl, yl, xk, yk, thetak, d, r1 = sp.symbols('xl yl xk yk thetak d r1')
r1 = sp.sqrt((xl - xk - d*sp.cos(thetak))**2 + (yl - yk - d*sp.sin(thetak))**2)
#print(sp.diff(r1, xk).simplify())
#print(sp.diff(r1, yk).simplify()) 
#print(sp.diff(r1, thetak).simplify())
r2 = sp.atan2(yl - yk - d*sp.sin(thetak), xl - xk - d*sp.cos(thetak)) - thetak
print(sp.diff(r2, xk).simplify())
print(sp.diff(r2, yk).simplify()) 
print(sp.diff(r2, thetak).simplify())