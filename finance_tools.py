def calculate_savings(income, expenses):
    return income - expenses

def calculate_investment_growth(principal, rate, years):
    return principal * ((1 + rate / 100) ** years)

def calculate_tax(income, tax_rate):
    return income * (tax_rate / 100)
