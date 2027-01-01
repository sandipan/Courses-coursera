#combn(10,2)
#10*4^5
#choose(52,5)

0.5*0.3/0.2 # Bayes: P(A|B) = P(B|A)P(A)/P(B)

compute_total_prob <- function(priors, likelihoods) {
  return(round(sum(priors * likelihoods), 3))
}

compute_posterior_Bayes <- function(priors, likelihoods, index) {
  return(c(priors[index] * likelihoods[index], compute_total_prob(priors, likelihoods))) # numerator, denominator
}

# 3 R 2 B 
# P(R) = 3/5 P(B) = 2/5
# D1 = B
# 3 R 1 B
# p(D2 = R | D1 = B) = 3/4


compute_posterior_Bayes(c(.6,.4), c(.01, .02), 1) # A, B
compute_posterior_Bayes(c(.7,.3), c(.03, .05), 1) # A, B

pnorm(55, 50, 5) - pnorm(45, 50, 5)
pnorm(1) - pnorm(-1)
2*pnorm(1) - 1 # pnorm(1) - (1- pnorm(1))

#install.packages("rSymPy")
library(rSymPy)
x <- Var("x")
sympy("integrate(exp(-x/4)/4, x)")
sympy("integrate(exp(-t/4)/4, (t, 0, x))")
#integrate(1/4*exp(-x/4), 0, 1)