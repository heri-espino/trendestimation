"""Exact symbolic checks for the two algebraic examples. Requires SymPy."""
import sympy as sp
x = sp.symbols('x')
D = sp.Matrix([[-1,1,0,0],[0,-1,1,0],[0,0,-1,1]])
Q = D.T*D
A = sp.eye(4)+x*Q
y = sp.Matrix([0,-3,0,2])
adj = A.adjugate()
q = [sp.cancel((adj*Q*y)[i]/(adj*Q)[i,i]) for i in range(4)]
expected = [(x*x+9*x+3)/((x+1)*(3*x+1)), -(11*x*x+20*x+6)/(3*x*x+6*x+2), (x*x+1)/(3*x*x+6*x+2), (9*x+2)/(3*x+1)]
assert all(sp.cancel(a-b)==0 for a,b in zip(q,expected))
C = sp.cancel(sum(v*v for v in q)/4)
S = sp.cancel(x*sp.diff(A.det(),x)/(3*A.det()))
assert sp.series(C,x,0,3).removeO() == sp.Rational(89,16)-3*x/8+3*x*x/8
assert sp.series(S,x,0,3).removeO() == 2*x-16*x*x/3
curvature = sp.cancel((sp.diff(C,x,2)*sp.diff(S,x)-sp.diff(C,x)*sp.diff(S,x,2))/sp.diff(S,x)**3).subs(x,0)
assert curvature == -sp.Rational(5,16)
N = 2052*x**10+10314*x**9+17361*x**8+4896*x**7-19657*x**6-27618*x**5-16900*x**4-5652*x**3-1074*x**2-114*x-6
assert sp.cancel(sp.diff(C,x)-N/(2*(x+1)**3*(3*x+1)**3*(3*x*x+6*x+2)**3)) == 0
seq = sp.sturm(N,x)
signs0 = [sp.sign(a.subs(x,0)) for a in seq]
signsinf = [sp.sign(sp.Poly(a,x).LC()) for a in seq]
assert signs0 == [-1,-1,1,1,-1,1,1,1,1,-1,-1]
assert signsinf == [1,1,1,1,-1,-1,-1,1,1,-1,-1]
assert N.subs(x,sp.Rational('1.23420283'))<0<N.subs(x,sp.Rational('1.23420285'))
print('Four-point example: deletion ratios, series, curvature, stationary polynomial, Sturm signs and root bracket verified.')
D = sp.Matrix([[-1,3,-3,1,0,0],[0,-1,3,-3,1,0],[0,0,-1,3,-3,1]])
G = D*D.T
assert G == sp.Matrix([[20,-15,6],[-15,20,-15],[6,-15,20]])
assert G.eigenvals() == {14:1,23-3*sp.sqrt(51):1,23+3*sp.sqrt(51):1}
H = sp.Matrix([[171,47,-8,-18,-8,11],[47,84,59,19,-6,-8],[-8,59,84,59,19,-18],[-18,19,59,84,59,-8],[-8,-6,19,59,84,47],[11,-8,-18,-8,47,171]])/195
assert H*(sp.eye(6)+D.T*D)==sp.eye(6)
assert (6-sp.trace(H))/3==sp.Rational(164,195)
y = sp.Matrix([0,2,0,1,3,2]); rhs = y+D.T*sp.ones(3,1)
assert rhs == sp.Matrix([-1,4,-1,2,1,3])
assert H*rhs==sp.Matrix([14,238,243,238,308,519])/195
print('Six-point example: Gram spectrum, exact inverse, normalized smoothness, and nonzero-reference fit verified.')
