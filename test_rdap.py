from pprint import pprint

from domainhunter.rdap import RDAPClient

client = RDAPClient()

for domain in [
    "google.com",
    "asdfghjklqwerty123456789.com",
]:
    print()
    print(domain)
    pprint(client.check(domain))
