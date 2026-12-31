# Mutation testing. Tool: unittest.

import unittest
from investment_assistant.products import portfolio_risk_sustainability as run


class TestSuitability(unittest.TestCase):

    def test_mutants(self):
        from tdas1.mutations import check_mutants
        from tdas1.test.whitebox.branch_coverage import (
            test_portfolio_risk_sustainability as suite,
        )

        check_mutants(
            self,
            suite,
            [
                ("len(holding) != 2", "len(holding) == 2"),
                ("if amount is None:", "if amount is not None:"),
                ("if total == 0:", "if total != 0:"),
                ("weighted += amount * weights[kind]", "weighted += amount"),
                ("score <= target", "score < target"),
                ("weighted * 100", "weighted * 10"),
                ("if suitable:", "if not suitable:"),
            ],
        )
