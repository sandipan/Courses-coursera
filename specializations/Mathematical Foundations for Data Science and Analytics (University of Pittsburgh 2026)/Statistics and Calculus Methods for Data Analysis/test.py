import numpy as np
import sympy as sp
import scipy as scp
import matplotlib.pyplot as plt

def plot_gaussian():

    x, alpha = sp.symbols('x alpha', real=True, positive=True)

    # Gaussian PDF
    p = sp.exp(-x**2 / (2*alpha)) / sp.sqrt(2*sp.pi*alpha)

    # Differentiate
    dp = sp.diff(p, x)
    d2p = sp.diff(p, x, 2)

    # Maximum occurs at x = 0
    x_max = sp.S.Zero

    # Compute peak value
    p_max = sp.simplify(p.subs(x, x_max))

    # Verify second derivative
    d2p_max = sp.simplify(d2p.subs(x, x_max))

    print("First derivative:")
    sp.pprint(dp)

    print("\nLocation of maximum:", x_max)

    print("\nPeak density:")
    sp.pprint(p_max)

    print("\nSecond derivative at maximum:")
    sp.pprint(d2p_max)

    # Numerical evaluation
    alphas = [0.1, 0.25, 0.5, 1, 2, 4, 10]

    print("\nVariance       Peak value")

    for a in alphas:
        peak = float(p_max.subs(alpha, a))
        print(f"{a:8.2f}       {peak:.6f}")

    # Different variance values (alpha)
    alphas = [0.1, 0.25, 0.5, 1, 2, 4, 10]

    # Generate x values
    x = np.linspace(-8, 8, 1000)

    # Gaussian PDF with zero mean and variance alpha
    def gaussian_pdf(x, alpha):
        return (1 / np.sqrt(2 * np.pi * alpha)) * \
               np.exp(-x**2 / (2 * alpha))

    # Plot
    plt.figure(figsize=(10, 6))

    for alpha in alphas:
        y = gaussian_pdf(x, alpha)
        plt.plot(x, y, linewidth=2,
                 label=fr'$\alpha = {alpha}$')

    plt.xlabel('x', fontsize=13)
    plt.ylabel('Probability Density', fontsize=13)
    plt.title('Zero-Mean Gaussian Density for Different Variances',
              fontsize=14)

    plt.grid(True, linestyle='--', alpha=0.5)
    plt.legend(fontsize=11)
    plt.xlim(-8, 8)
    plt.tight_layout()
    plt.show()

#plot_gaussian()

#print(scp.stats.norm.cdf(1)-scp.stats.norm.cdf(-1))
x = sp.symbols('x')
#print(sp.integrate(3*x, (x, 0, 2)))
#print(scp.stats.norm.cdf(5))
#print(scp.stats.norm.cdf(45, 50, 5), scp.stats.norm.cdf((45-50)/5))

def moments_normal():

    # Symbolic variables
    x = sp.symbols('x', real=True)
    mu = sp.symbols('mu', real=True)
    sigma = sp.symbols('sigma', positive=True)

    # General normal distribution N(mu, sigma^2)
    pdf = sp.exp(-(x-mu)**2 / (2*sigma**2)) / (
        sigma * sp.sqrt(2*sp.pi)
    )

    # Compute raw moments E[X^n]
    def moment(n):
        return sp.simplify(
            sp.integrate(
                x**n * pdf,
                (x, -sp.oo, sp.oo)
            )
        )

    # Mean and variance
    mean = moment(1)
    variance = sp.simplify(moment(2) - mean**2)

    # Standard deviation
    std = sp.sqrt(variance)

    # Third and fourth central moments
    mu3 = sp.simplify(
        sp.integrate(
            (x-mean)**3 * pdf,
            (x, -sp.oo, sp.oo)
        )
    )

    mu4 = sp.simplify(
        sp.integrate(
            (x-mean)**4 * pdf,
            (x, -sp.oo, sp.oo)
        )
    )

    # Skewness and kurtosis
    skewness = sp.simplify(mu3 / std**3)
    kurtosis = sp.simplify(mu4 / std**4)

    # Excess kurtosis
    excess_kurtosis = sp.simplify(kurtosis - 3)

    print("GENERAL NORMAL DISTRIBUTION")
    print("--------------------------------")
    print("Mean:", mean)
    print("Variance:", variance)
    print("Standard deviation:", std)
    print("Third central moment:", mu3)
    print("Fourth central moment:", mu4)
    print("Skewness:", skewness)
    print("Kurtosis:", kurtosis)
    print("Excess kurtosis:", excess_kurtosis)

    # --------------------------------
    # Standard normal: mu = 0, sigma = 1
    # --------------------------------

    subs = {mu: 0, sigma: 1}

    print("\nSTANDARD NORMAL DISTRIBUTION")
    print("--------------------------------")

    print("Mean:", mean.subs(subs))
    print("Variance:", variance.subs(subs))
    print("Standard deviation:", std.subs(subs))
    print("Third central moment:", mu3.subs(subs))
    print("Fourth central moment:", mu4.subs(subs))
    print("Skewness:", skewness.subs(subs))
    print("Kurtosis:", kurtosis.subs(subs))
    print("Excess kurtosis:", excess_kurtosis.subs(subs))

#moments_normal()

#print(sp.solve(2*x**2-4*x+1, x))
#print(sp.integrate(2*x**3-x, (x,0,1)))
#print(sp.integrate(3*x**2+2*x, (x,0,1)))

print(sp.integrate(x*sp.exp(x**2), x))
print(sp.integrate(sp.sin(x), (x, 0, sp.pi)))
print(sp.integrate(x**3, (x,0,2)))
print(sp.diff(4*x**3-5*x**2+6*x-7).subs(x,2))
print(scp.stats.norm.cdf(1)-scp.stats.norm.cdf(-1), 2*scp.stats.norm.cdf(1)-1)
print(sp.integrate(3*x, (x,0,2)))
print(sp.integrate(2*x+3, x).subs(x,2))


'''
import matplotlib.pylab as plt
x = np.linspace(0,4,100)
y = x**3 - 6*x**2 + 9*x
plt.plot(x,y,'b.-')
plt.grid()
plt.show()
'''