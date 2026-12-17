# Behave hooks of the demo shop. Only the scenarios tagged @accounts_hook get the customer database
# from this hook; in them the step "the customer database is loaded" does again what the hook already did
# (more_kinds.feature). The other scenarios are not changed.
from shop.accounts import Accounts


def before_scenario(context, scenario):
    if "accounts_hook" in scenario.effective_tags:
        context.accounts = Accounts()
