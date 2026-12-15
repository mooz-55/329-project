import numpy as np
from bayes_network import model


def test_bayesian_network_is_valid():
    assert model.check_model()


def test_all_conditional_probability_tables_sum_to_one():
    for cpd in model.get_cpds():
        assert np.allclose(cpd.get_values().sum(axis=0), 1.0)