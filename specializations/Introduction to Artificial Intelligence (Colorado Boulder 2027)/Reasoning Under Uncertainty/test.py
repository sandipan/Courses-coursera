import warnings
warnings.filterwarnings('ignore')

def compute_joint_chain_rule(X, probs): # P(X1X2..Xn) = P(X1)P(X2|X1)P(X3|X1X2)..P(Xn|X1X2..Xn-1)
	n = len(X)
	var = f'{X[0]}'
	p = probs[var]
	#print(var)
	for i in range(1,n):
		cond = ''
		for j in range(i-1,-1,-1):
			cond += f'{X[j]}'
		var = f'{X[i]}|{cond}'
		p *= probs[var]
		#print(var)
	return round(p,3)

import string
#print(compute_joint_chain_rule(string.ascii_uppercase[:3], {'A':0.7, 'B|A':0.5, 'C|BA':0.4}))

def compute_total_prob(priors, likelihoods):
	return round(sum([priors[i]*likelihoods[i] for i in range(len(priors))]), 3)

def compute_posterior_Bayes(priors, likelihoods, index):
	return round(priors[index]*likelihoods[index] / compute_total_prob(priors, likelihoods), 3)

#print(compute_total_prob([0.4,0.6], [0.7,0.1]))
#print(compute_posterior_Bayes([0.3,0.7], [0.6,0.2], 0))
#print(compute_posterior_Bayes([0.01,0.99], [0.9,0.1], 0))
#print(compute_posterior_Bayes([0.2,0.8], [0.7,0.3], 0))
#print(compute_posterior_Bayes([0.02,0.98], [0.8,0.05], 0))
#print(compute_posterior_Bayes([0.04,0.96], [0.85,0.10], 0))
#print(compute_posterior_Bayes([0.2,0.8], [0.9,0.3], 0))


# P(A|D,F)P(D|F)=P(A|F,D)P(D) 	 # 0.99*0.05			F indep D
# P(A|~D,F)P(~D|F)=P(A|F,~D)P(~D) # 0.95*0.95
# P(A|F) = P(A|F,D)P(D) + P(A|F,~D)P(~D) # 0.99*0.05 + 0.95*0.95

# P(A|D,~F)P(D|~F)=P(A|~F,D)P(D) # 0.90*0.05			F indep D
# P(A|~D,~F)P(~D|~F)=P(A|~F,~D)P(~D) # 0.02*0.95
# P(A|~F) = P(A|~F,D)P(D) + P(A|~F,~D)P(~D) # 0.90*0.05 + 0.02*0.95

#print(compute_posterior_Bayes([0.01,0.99], [0.99*0.05 + 0.95*0.95, 0.90*0.05 + 0.02*0.95], 0))

from pgmpy.models import DiscreteBayesianNetwork
from pgmpy.factors.discrete import TabularCPD
from pgmpy.inference import VariableElimination

def cloudy_rain_sprinkler_bayesnet():

	# Define the network structure
	model = DiscreteBayesianNetwork([
	    ('Cloudy', 'Rain'),
	    ('Cloudy', 'Sprinkler'),
	    ('Rain', 'WetGrass'),
	    ('Sprinkler', 'WetGrass')
	])

	cpd_cloudy = TabularCPD(
	    variable='Cloudy',
	    variable_card=2,
	    values=[[0.5], [0.5]]
	)

	cpd_rain = TabularCPD(
	    variable='Rain',
	    variable_card=2,
	    values=[
	        [0.8, 0.2],
	        [0.2, 0.8]
	    ],
	    evidence=['Cloudy'],
	    evidence_card=[2]
	)

	cpd_sprinkler = TabularCPD(
	    variable='Sprinkler',
	    variable_card=2,
	    values=[
	        [0.6, 0.9],
	        [0.4, 0.1]
	    ],
	    evidence=['Cloudy'],
	    evidence_card=[2]
	)

	cpd_wetgrass = TabularCPD(
	    variable='WetGrass',
	    variable_card=2,
	    values=[
	        [0.99, 0.20, 0.10, 0.01],
	        [0.01, 0.80, 0.90, 0.99]
	    ],
	    evidence=['Rain', 'Sprinkler'],
	    evidence_card=[2, 2]
	)

	model.add_cpds(
	    cpd_cloudy,
	    cpd_rain,
	    cpd_sprinkler,
	    cpd_wetgrass
	)

	# Validate the network
	print(model.check_model())

	inference = VariableElimination(model)

	result = inference.query(
	    variables=['WetGrass'],
	    evidence={'Rain': 1}
	)

	print(result)
	# Probability of rain
	inference.query(
	    variables=['Rain']
	)

	# Probability of sprinkler being on
	inference.query(
	    variables=['Sprinkler']
	)

	# Probability of rain given cloudy weather
	inference.query(
	    variables=['Rain'],
	    evidence={'Cloudy': 1}
	)

	# Probability of wet grass given rain and sprinkler
	inference.query(
	    variables=['WetGrass'],
	    evidence={
	        'Rain': 1,
	        'Sprinkler': 1
	    }
	)


def cancer_bayesnet():

	# Define the network structure
	model = DiscreteBayesianNetwork([
	    ('Pollution', 'Cancer'),
	    ('Smoker', 'Cancer'),
	    ('Cancer', 'XRay'),
	    ('Cancer', 'Breath')
	])

	cpd_pollution = TabularCPD(
	    variable='Pollution',
	    variable_card=2,
	    values=[[0.9], [0.1]]
	)

	cpd_smoker = TabularCPD(
	    variable='Smoker',
	    variable_card=2,
	    values=[[0.7], [0.3]]
	)

	cpd_cancer = TabularCPD(
	    variable='Cancer',
	    variable_card=2,
	    values=[
	        [0.999, 0.97, 0.98, 0.95],
	        [0.001, 0.03, 0.02, 0.05]
	    ],
	    evidence=['Pollution', 'Smoker'],
	    evidence_card=[2, 2]
	)

	cpd_xray = TabularCPD(
	    variable='XRay',
	    variable_card=2,
	    values=[
	        [0.8, 0.1],
	        [0.2, 0.9]
	    ],
	    evidence=['Cancer'],
	    evidence_card=[2]
	)

	cpd_breath = TabularCPD(
	    variable='Breath',
	    variable_card=2,
	    values=[
	        [0.7, 0.35],
	        [0.3, 0.65]
	    ],
	    evidence=['Cancer'],
	    evidence_card=[2]
	)

	model.add_cpds(
	    cpd_pollution,
	    cpd_smoker,
	    cpd_cancer,
	    cpd_xray,
	    cpd_breath
	)

	# Validate the network
	print(model.check_model())

	inference = VariableElimination(model)

	#print(inference.query(variables=['Cancer'],evidence={'Smoker': 1}))
	#print(inference.query( variables=['Cancer'],  evidence={'Breath': 1})
	#print(inference.query(variables=['Pollution'], evidence={'Cancer': 1, 'Smoker': 1})	
	#print(inference.query(variables=['Cancer']))
	#print(inference.query(variables=['Breath']))
	#print(inference.query(variables=['XRay']))
	#print(inference.query(variables=['Breath'])*inference.query(variables=['XRay']))
	# P(B=T,X=T) = P(B=T|C=T)P(X=T|C=T)P(C=T)+P(B=T|C=F)P(X=T|C=F)P(C=F)
	#print(0.65*0.9*0.01163+0.3*0.2*(1-0.01163))
	#print(inference.query(variables=['Breath', 'XRay']))
	#print(inference.query(variables=['Cancer'], evidence={'Breath':1}))
	#print(inference.query(variables=['Pollution'], evidence={'XRay':1, 'Breath':1}))
	#print(inference.query(variables=['Cancer'], evidence={'XRay':1, 'Breath':0}))
	#print(inference.query(variables=['Pollution', 'Smoker']))
	#print(inference.query(variables=['XRay', 'Breath'], evidence={'Cancer':0}))
	#print(inference.query(variables=['Smoker'], evidence={'Cancer':1}))
	#print(inference.query(variables=['Breath'], evidence={'Cancer':0}))
	#print(inference.query(variables=['XRay', 'Breath'], evidence={'Cancer':1}))
	#print(inference.query(variables=['Smoker'], evidence={'XRay':1, 'Breath':1}))
	#print(inference.query(variables=['Cancer'], evidence={'XRay':0, 'Breath':1}))
	# P(S=T|P,C)=P(C|S=T,P)
	#print(inference.query(variables=['Smoker'], evidence={'Pollution':1, 'Cancer':1, 'XRay':1, 'Breath':1}))
	#print(inference.query(variables=['Smoker'], evidence={'Pollution':1, 'Cancer':1}))
	
	
cancer_bayesnet()

def battery_hmm():

	model = DiscreteBayesianNetwork([
	    ('B1', 'B2'),
	    ('B2', 'B3'),
	    ('B1', 'S1'),
	    ('B2', 'S2'),
	    ('B3', 'S3')
	])

	cpd_B1 = TabularCPD(  # H=1, L=0
	    variable='B1',
	    variable_card=2,
	    values=[[0.4], [0.6]] # L H
	)

	cpd_B2 = TabularCPD(
	    variable='B2',
	    variable_card=2,
	    values=[
	        [0.7, 0.2],
	        [0.3, 0.8]
	    ],
	    evidence=['B1'],
	    evidence_card=[2]
	)

	cpd_B3 = TabularCPD(
	    variable='B3',
	    variable_card=2,
	    values=[
	        [0.7, 0.2], # L|L L|H
	        [0.3, 0.8]
	    ],
	    evidence=['B2'],
	    evidence_card=[2]
	)

	cpd_S1 = TabularCPD( # N=1, D=0
	    variable='S1',
	    variable_card=2,
	    values=[
	        [0.7, 0.1],
	        [0.3, 0.9]
	    ],
	    evidence=['B1'],
	    evidence_card=[2]
	)

	cpd_S2 = TabularCPD( # N=1, D=0
	    variable='S2',
	    variable_card=2,
	    values=[
	        [0.7, 0.1], # D|L D|H
	        [0.3, 0.9]
	    ],
	    evidence=['B2'],
	    evidence_card=[2]
	)

	cpd_S3 = TabularCPD( # N=1, D=0
	    variable='S3',
	    variable_card=2,
	    values=[
	        [0.7, 0.1],
	        [0.3, 0.9]
	    ],
	    evidence=['B3'],
	    evidence_card=[2]
	)

	model.add_cpds(
	    cpd_B1,
	    cpd_B2,
	    cpd_B3,
	    cpd_S1,
	    cpd_S2,
	    cpd_S3
	)

	# Validate the network
	#print(model.check_model())
	inference = VariableElimination(model)

	#print(inference.query(variables=['B2'],evidence={'B1': 1}))
	#print(inference.query(variables=['S1'],evidence={'B1': 1}))
	#print(inference.query(variables=['B3'],evidence={'S1': 1}))
	#print(inference.query(variables=['B1'],evidence={'S1': 1}))
	#print(inference.query(variables=['B1'],evidence={'S1': 1, 'S2':1}))
	print(inference.query(variables=['B2'],evidence={'S1': 1}))
	

battery_hmm()


import numpy as np

# Hidden states
states = ['H', 'L']       # High battery, Low battery

# Observations
observations = ['N', 'D'] # Normal speed, Degraded speed

# Initial state probabilities
initial = {
    'H': 0.6,
    'L': 0.4
}

# Transition probabilities: P(B_t | B_{t-1})
transition = {
    'H': {'H': 0.8, 'L': 0.2},
    'L': {'H': 0.3, 'L': 0.7}
}

# Observation probabilities: P(S_t | B_t)
emission = {
    'H': {'N': 0.9, 'D': 0.1},
    'L': {'N': 0.3, 'D': 0.7}
}

def viterbi(obs_seq):
    delta = {}
    psi = {}

    # Initialization
    delta[0] = {}
    psi[0] = {}

    for state in states:
        delta[0][state] = (
            initial[state] * emission[state][obs_seq[0]]
        )
        psi[0][state] = None

    # Recursion
    for t in range(1, len(obs_seq)):
        delta[t] = {}
        psi[t] = {}

        for curr_state in states:

            candidates = {
                prev_state:
                    delta[t-1][prev_state]
                    * transition[prev_state][curr_state]
                for prev_state in states
            }

            best_prev = max(candidates, key=candidates.get)

            delta[t][curr_state] = (
                candidates[best_prev]* emission[curr_state][obs_seq[t]]
            )

            psi[t][curr_state] = best_prev

    # Termination
    last_t = len(obs_seq) - 1

    final_state = max(delta[last_t], key=delta[last_t].get)
    best_probability = delta[last_t][final_state]

    # Backtracking
    best_path = [final_state]

    for t in range(last_t, 0, -1):
        best_path.append(psi[t][best_path[-1]])

    best_path.reverse()

    return best_path, best_probability, delta, psi


obs_seq = ['N', 'N', 'D', 'D', 'N']
best_path, best_probability, delta, psi = viterbi(obs_seq)
#print("Most likely hidden state sequence:", best_path)
#print("Best joint probability:", best_probability)
#print("\nViterbi probabilities:")
#for t, values in delta.items():
#    print(f"t={t+1}: {values}, normalized: {values['H']/(values['H']+values['L'])}, {values['L']/(values['H']+values['L'])}")

#print(compute_posterior_Bayes([0.6,0.4],[0.9,0.3],0))
