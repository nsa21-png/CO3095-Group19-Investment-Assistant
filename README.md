# Financial Investment Assistant

CO3095 Software Measurement and Quality Assurance, Group 19.

A text-based Python program that helps an investor plan and compare investments. It gives estimates for learning purposes, not financial advice.

- **Repository:** https://github.com/nsa21-png/CO3095-Group19-Investment-Assistant
- **Scrum board:** https://github.com/users/nsa21-png/projects/1

## What you need

- Python 3 (developed with Python 3.13)
- PyCharm
- `coverage`, only for the test coverage reports

The program itself uses only Python's standard library.

## Open the project in PyCharm

1. Right-click the zip file in File Explorer, choose **Extract All**, then **Extract**.
2. Open PyCharm and choose **File > Open**.
3. Select the extracted folder that contains `main.py`, then click **OK**. If asked, choose **Trust Project**.
4. If PyCharm shows no interpreter at the bottom right, click there, choose **Add New Interpreter > Add Local Interpreter**, pick Python 3 and click **OK**.

## Run the program

Python does not need a separate compile step. Either:

- right-click `main.py` in the Project window and choose **Run 'main'**, or
- open the **Terminal** at the bottom left and run `python main.py`.

Type the number of an option and press Enter. Type `0` to go back or exit.

### PIN login

There is no PIN at first. To set one, choose **Investor profile**, then **Set or change my PIN**. The program then asks for it each time it starts, and three wrong PINs lock it for five minutes.

If you forget your PIN, delete `pin.json` from the project folder and set a new one.

### Check risk over time

Choose **Price alerts** (4), then **Risk measures for a product or portfolio** (5).
Enter at least two prices or portfolio totals in pounds, oldest first, at equal
intervals. For portfolios, choose a period without deposits or withdrawals.
For example, `100 90 99` gives returns of −10% and +10%. The population
standard deviation of those returns is 10% per period. The largest drop
from a previous peak is 10%. With only two values there is one return,
so its measured spread is always zero.

### Check portfolio diversification

Create or load a portfolio in **Portfolios** (6). In the same menu,
choose **Diversification score** (12) and enter its name. The calculation uses
the same values as the performance screen. It lists symbols valued at cost
when a current price is missing.

Each weight is a symbol's share of total value, including cash. We combine
repeated symbols and ignore zero values. The score is
`100 × (1 − sum of squared weights)`. One symbol scores 0, two equal symbols
score 50 and four equal symbols score 75. A warning appears when one symbol
holds more than half the value before rounding. This classroom measure
cannot detect overlapping funds or assets that move together.

## Run the tests

Run these in the PyCharm Terminal, from the folder that contains `main.py`. Each member's tests are in a package named after their student ID.

| Member | Package |
| --- | --- |
| Ned | `nsa21` |
| Piercy | `pk359` |
| Rhema | `rcoo1` |
| David | `tdas1` |

All of one member's tests:

```
python -m unittest discover -s nsa21/test -t .
```

One technique at a time:

```
python -m unittest discover -s nsa21/test/blackbox/equivalence_partitioning -t .
```

Change the last folder to run another technique:

| Folder | Techniques |
| --- | --- |
| `nsa21/test/blackbox` | `equivalence_partitioning`, `boundary_value_analysis`, `category_partition`, `random_testing` |
| `nsa21/test/whitebox` | `statement_coverage`, `branch_coverage`, `condition_testing`, `loop_testing`, `mutation_testing`, `symbolic_execution`, `concolic_testing` |

A successful run ends with `OK`.

## Measure test coverage

```
pip install coverage
coverage run --branch -m unittest discover -s nsa21/test -t .
coverage report -m --include="main.py,investment_assistant/*"
```

To measure one technique, use its folder in the second command.

## Project structure

| Path | Contents |
| --- | --- |
| `main.py` | Starts the program and lists the menu sections |
| `investment_assistant/menu.py` | Menu and number input shared by every section |
| `investment_assistant/calculators.py` | Investment calculators |
| `investment_assistant/calculator_menu.py` | Text menu for the calculators |
| `investment_assistant/profile_menu.py` | Text menu for the investor profile and risk |
| `investment_assistant/portfolio.py` | PIERCY-01 to PIERCY-08: portfolios, holdings and saved files |
| `investment_assistant/portfolio_menu.py` | Text menu for portfolios |
| `investment_assistant/profiles.py` | RHEMA-01: create a profile |
| `investment_assistant/risk_tolerance.py` | RHEMA-02: risk questionnaire |
| `investment_assistant/loss_capacity.py` | RHEMA-03: capacity for loss |
| `investment_assistant/risk_profile.py` | RHEMA-04: final risk profile |
| `investment_assistant/pin_login.py` | RHEMA-05: PIN checks, login and the saved PIN file |
| `investment_assistant/pin_menu.py` | Prompts for setting a PIN and logging in |
| `investment_assistant/profile_updates.py` | RHEMA-06: update a profile |
| `investment_assistant/goals.py` | RHEMA-07: financial goals |
| `investment_assistant/goal_feasibility.py` | RHEMA-08: financial goal feasibility |
| `investment_assistant/readiness.py` | RHEMA-09: investment readiness check |
| `investment_assistant/validation.py` | Number checks shared by these files |

To add a section, write a function that opens it, then add its title and function to `SECTIONS` in `main.py`.


## DAVID-09 - Portfolio Text Report

The portfolio text report allows investors to display and
export a readable record of their portfolio.

### Usage

1. Open the Portfolios menu.
2. Select **Portfolio text report** (13).
3. Choose an existing portfolio.
4. Enter a .txt file path to save the report, or press
   Enter to skip exporting.

### Features

- Portfolio name, account type and currency.
- Individual holding valuations.
- Total cost and current portfolio value.
- Unrealised gains, losses and percentage returns.
- Asset allocation percentages.
- Warnings for holdings without current prices.
- Protection against overwriting existing report files.

### Testing

- All 11 testing techniques implemented.
- 43 bounded symbolic and concolic execution witnesses.
- Statement coverage: 100%.
- Branch coverage: 100%.
- Defensive error handling tested using mocking.
- Menu integration and file export tests included.

Run the feature tests with:

```bash
python -m unittest discover -s tdas1/test -p test_portfolio_text_report.py
```
