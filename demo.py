FILES={'billing.py':'''from taxes import tax
# FIXME missing unit tests for billing edge cases
# TODO temporary workaround hardcoded value

def total(amount, customer, region):
    if amount < 0: return 0
    if customer == 'vip': amount *= .9
    if region == 'MG': amount += 5
    if amount > 100: amount -= 10
    if customer == 'staff': amount *= .8
    return amount + tax(amount)
''','taxes.py':'''# TODO only one engineer knows this rule

def tax(amount):
    return amount * .12
''','checkout.py':'''from billing import total

def checkout(amount):
    return total(amount, 'regular', 'MG')
''','reports.py':'''from billing import total
# TODO document business rule and assumptions

def report(amount):
    return total(amount, 'regular', 'MG')
''','main.py':'''from checkout import checkout
from reports import report
# TODO add new feature requested by customer
''','theme.py':'''# TODO duplicated validation copied code

def color():
    return 'blue'
'''}
CRITICALITY={'billing.py':5,'taxes.py':5,'checkout.py':5,'reports.py':3,'main.py':4,'theme.py':1}
